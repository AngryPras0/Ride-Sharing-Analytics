"""Reproducible preparation; retain ambiguous IDs and extreme values."""
from pathlib import Path
import sqlite3
import pandas as pd
import profile
root = Path(__file__).resolve().parents[1]
out = root / "data" / "processed"
dates = {"Rides":["RideDate"], "Drivers":["JoinDate"], "Users":["JoinDate"], "Payments":["PaymentDate"], "SupportTickets":["OpenDate","CloseDate"]}
nums = {"Rides":["Distance_km","Duration_min","Fare","Tip","Rating"], "Drivers":["TotalRides","AvgRating","IsActive"], "Users":["TotalRides"], "Payments":["Amount"], "SupportTickets":[]}
keys = {"Rides":"RideID", "Drivers":"DriverID", "Users":"UserID", "Payments":"PaymentID", "SupportTickets":"TicketID"}
clean = {}
notes = ['# Data quality assessment', '', 'Synthetic source; all populated records retained. Only fully empty worksheet rows excluded. Dates converted from Excel serials to ISO dates; numeric fields parsed; text trimmed. No imputation, populated-row deduplication or outlier removal.', '']
db = sqlite3.connect(out / 'rides.sqlite')
for name, raw in profile.tables.items():
    df = raw.dropna(how='all').copy()
    before = df.isna().sum()
    notes.append('## {}: {} physical rows, {} populated, {} empty excluded'.format(name,len(raw),len(df),len(raw)-len(df)))
    notes.append('Exact duplicate populated rows: {}; duplicate key rows: {}; null keys: {}'.format(df.duplicated().sum(),df[keys[name]].duplicated().sum(),df[keys[name]].isna().sum()))
    for c in df.columns:
        df[c] = df[c].map(lambda x: x.strip() if isinstance(x,str) else x)
    for c in dates[name]:
        df[c] = pd.to_datetime(pd.to_numeric(df[c],errors='coerce'),unit='D',origin='1899-12-30',errors='coerce').dt.strftime(chr(37)+'Y-'+chr(37)+'m-'+chr(37)+'d')
    for c in nums[name]:
        df[c] = pd.to_numeric(df[c],errors='coerce')
    notes.append('Nulls before/after: ' + '; '.join('{} {}/{}'.format(c,before[c],df[c].isna().sum()) for c in df.columns))
    df.to_csv(out / (name + '.csv'),index=False)
    df.to_sql(name,db,if_exists='replace',index=False)
    clean[name] = df
notes.append('## Relationships and validity')
for child,col,parent,pk in [('Rides','UserID','Users','UserID'),('Rides','DriverID','Drivers','DriverID'),('Payments','RideID','Rides','RideID'),('SupportTickets','RideID','Rides','RideID'),('SupportTickets','UserID','Users','UserID')]:
    s = clean[child][col]
    notes.append('{} {} -> {} {}: {} of {} non-null references unmatched'.format(child,col,parent,pk,((~s.isin(clean[parent][pk])) & s.notna()).sum(),s.notna().sum()))
r,d,u,p,t = (clean[n] for n in ['Rides','Drivers','Users','Payments','SupportTickets'])
notes.append('Distinct duplicated UserIDs: {}; affected user rows: {}'.format(u.loc[u.UserID.duplicated(False),'UserID'].nunique(),u.UserID.duplicated(False).sum()))
notes.append('Rides whose UserID is ambiguous: {}'.format(r.UserID.isin(u.loc[u.UserID.duplicated(False),'UserID']).sum()))
pm = p.merge(r[['RideID','RideDate']],on='RideID',how='inner',validate='many_to_one')
notes.append('Payments before linked ride date: {} of {} matched payments'.format((pm.PaymentDate < pm.RideDate).sum(),len(pm)))
tm = t.merge(r[['RideID','UserID']],on='RideID',how='inner',suffixes=('_ticket','_ride'),validate='many_to_one')
notes.append('Tickets with user different from linked ride: {} of {}'.format((tm.UserID_ticket != tm.UserID_ride).sum(),len(tm)))
notes.append('Non-resolved tickets with a close date: {}'.format(((t.Status != 'Resolved') & t.CloseDate.notna()).sum()))
notes.append('Ticket closes preceding opens: {}'.format((t.CloseDate < t.OpenDate).sum()))
for c in ['Distance_km','Duration_min','Fare','Tip','Rating']:
    s=r[c]; q1,q3=s.quantile([.25,.75]); lo=q1-1.5*(q3-q1); hi=q3+1.5*(q3-q1)
    notes.append('{}: min {:.2f}, max {:.2f}, IQR fences {:.2f} to {:.2f}, flagged {} (retained)'.format(c,s.min(),s.max(),lo,hi,((s<lo)|(s>hi)).sum()))
notes.append('Ride date range: {} to {}'.format(r.RideDate.min(),r.RideDate.max()))
feat=r.copy(); day=pd.to_datetime(feat.RideDate); feat['RideMonth']=day.dt.to_period('M').astype(str); feat['Weekday']=day.dt.day_name(); feat['FarePerKm']=feat.Fare/feat.Distance_km.where(feat.Distance_km>0); feat['FarePerMinute']=feat.Fare/feat.Duration_min.where(feat.Duration_min>0)
feat.to_csv(out / 'RideFeatures.csv',index=False)
count, fare = db.execute('SELECT COUNT(*), SUM(Fare) FROM Rides WHERE Status = ?',('Completed',)).fetchone()
assert count == int((r.Status == 'Completed').sum()) and abs(fare-r.loc[r.Status == 'Completed','Fare'].sum()) < 0.01
notes.append('SQLite versus pandas: completed ride count {} and completed fare sum {:.2f} reconciled within 0.01.'.format(count,fare))
(root / 'documentation' / 'Data_Quality_Report.md').write_text(chr(10).join(notes),encoding='utf8')
db.close()
