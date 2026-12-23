"""Independently reconcile the source workbook, CSVs, SQLite, cached Excel and BI targets."""
from pathlib import Path
import json, csv, sqlite3, math, datetime as dt, zipfile, base64, zlib
import pandas as pd
from openpyxl import load_workbook
root=Path(__file__).resolve().parents[1]; data=root/'data/processed'; reports=root/'reports'
source=load_workbook(root/'data/raw/RIDE_SHARING_DATA.xlsx',read_only=True,data_only=True)
frames={}
for t in ['Rides','Drivers','Users','Payments','SupportTickets']:
    raw=iter(source[t].values); headers=next(raw)
    original=pd.DataFrame((x for x in raw if any(v is not None for v in x)),columns=headers)
    clean=pd.read_csv(data/(t+'.csv'))
    assert original.shape==clean.shape,(t,original.shape,clean.shape)
    for c in clean.columns:
        if c.endswith('Date'):
            a=pd.to_datetime(original[c]).dt.strftime('%Y-%m-%d')
            b=clean[c].astype(str)
            # Raw may have numeric Excel serial dates rather than formatted datetimes.
            if pd.api.types.is_numeric_dtype(original[c]): a=pd.to_datetime(original[c],unit='D',origin='1899-12-30').dt.strftime('%Y-%m-%d')
            assert a.tolist()==b.tolist(),(t,c)
        elif pd.api.types.is_numeric_dtype(clean[c]):
            assert all(math.isclose(float(a),float(b),rel_tol=1e-10,abs_tol=1e-7) for a,b in zip(original[c],clean[c])),(t,c)
        else: assert original[c].astype(str).str.strip().tolist()==clean[c].astype(str).tolist(),(t,c)
    frames[t]=clean
    print(t,len(clean),'rows and all columns match original after typing')
r,d,u,p,t=(frames[x] for x in ['Rides','Drivers','Users','Payments','SupportTickets'])
c=r[r.Status.eq('Completed')]; daily=pd.to_datetime(r.RideDate); last=daily.max()
active=set(d.loc[d.IsActive.eq(1),'DriverID'])
valid_res=t[t.Status.eq('Resolved') & (t.CloseDate>=t.OpenDate)]
resolution=(pd.to_datetime(valid_res.CloseDate)-pd.to_datetime(valid_res.OpenDate)).dt.days
master=u.UserID.value_counts(); quality=r.UserID.map(master).fillna(0)
linked=p[p.Status.eq('Success')].groupby('RideID').PromoApplied.apply(lambda s:'YES' if (s=='YES').any() else 'NO')
promo=r.assign(PromoGroup=r.RideID.map(linked)).dropna(subset=['PromoGroup']).groupby('PromoGroup').agg(rides=('RideID','count'),average_fare=('Fare','mean'),average_tip=('Tip','mean'))
ratio=r.Fare/r.Distance_km; fence=ratio.quantile(.75)+1.5*(ratio.quantile(.75)-ratio.quantile(.25))
values={
'Ride Count':len(r),'Completed Rides':len(c),'Completion Rate':len(c)/len(r),'Cancelled Rides':int(r.Status.eq('Cancelled').sum()),'Cancellation Rate':r.Status.eq('Cancelled').mean(),'Completed Fare':c.Fare.sum(),'Total Revenue':(c.Fare+c.Tip).sum(),'Average Fare':r.Fare.mean(),'Average Distance':r.Distance_km.mean(),'Average Rating':r.Rating.mean(),'Average Fare per km':ratio.mean(),'Average Tip':r.Tip.mean(),'Average Tip Percentage':(r.Tip/r.Fare).mean(),'Long Rides':int(r.Duration_min.gt(60).sum()),'Payment Transactions':len(p),'Successful Payments':int(p.Status.eq('Success').sum()),'Failed Payments':int(p.Status.eq('Failed').sum()),'Payment Failure Rate':p.Status.eq('Failed').mean(),'Successful Promo Payments':int((p.Status.eq('Success')&p.PromoApplied.eq('YES')).sum()),'Support Tickets':len(t),'Resolved Tickets':int(t.Status.eq('Resolved').sum()),'Unresolved Tickets':int(t.Status.ne('Resolved').sum()),'Unresolved Rate':t.Status.ne('Resolved').mean(),'Average Resolution Days':resolution.mean(),'Mismatched Ticket Users':int((t.UserID!=t.RideID.map(r.set_index('RideID').UserID)).sum()),'Unique-Master Ride Count':int(quality.eq(1).sum()),'Fare/km Flags':int(ratio.gt(fence).sum()),'Active Drivers Last 30 Days (Sample)':c.loc[(pd.to_datetime(c.RideDate)>last-pd.Timedelta(days=30))&c.DriverID.isin(active),'DriverID'].nunique(),'Repeat IDs Sample Year':int(c.UserID.value_counts().ge(5).sum()),
'Active Drivers Last 30 Days (Today; 2026-12-23)':0,'Repeat IDs Current Year (2026)':0}
values={k:float(v) if isinstance(v,float) or type(v).__name__.startswith('float') else int(v) if hasattr(v,'item') else v for k,v in values.items()}
# Cross-tool cached Excel summary and independently executed SQLite.
w=load_workbook(reports/'Excel_Analysis.xlsx',read_only=True,data_only=True)
summary=w['Summary']; links={'B4':'Ride Count','B5':'Completed Rides','B6':'Completion Rate','B7':'Completed Fare','B8':'Total Revenue','B9':'Average Rating','B10':'Successful Payments','B11':'Successful Promo Payments','B12':'Resolved Tickets'}
for cell,k in links.items(): assert math.isclose(summary[cell].value,values[k],rel_tol=1e-9,abs_tol=1e-7),(cell,k,summary[cell].value,values[k])
with sqlite3.connect(data/'rides.sqlite') as conn:
    assert conn.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
    for table,fr in frames.items(): assert conn.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0]==len(fr)
    cnt,base,gross=conn.execute("SELECT COUNT(*),SUM(Fare),SUM(Fare+Tip) FROM Rides WHERE Status='Completed'").fetchone()
    assert cnt==values['Completed Rides'] and math.isclose(base,values['Completed Fare']) and math.isclose(gross,values['Total Revenue'])
    assert conn.execute("SELECT COUNT(*) FROM SupportTickets WHERE Status<>'Resolved'").fetchone()[0]==len(pd.read_csv(root/'sql/results/q05.csv'))==values['Unresolved Tickets']
    assert len(list((root/'sql/results').glob('q*.csv')))==21
# Inspect the actual workbook archive (no modifications); pivot presence and formula error caches.
with zipfile.ZipFile(reports/'Excel_Analysis.xlsx') as z:
    assert z.testzip() is None
    pivots=[n for n in z.namelist() if n.startswith('xl/pivotTables/pivotTable') and n.endswith('.xml')]
    assert len(pivots)==4
    import xml.etree.ElementTree as ET
    ns={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
    formulas=errors=0
    for n in z.namelist():
        if n.startswith('xl/worksheets/sheet') and n.endswith('.xml'):
            for el in ET.fromstring(z.read(n)).findall('.//m:c',ns):
                if el.find('m:f',ns) is not None:
                    formulas+=1; errors+=el.attrib.get('t')=='e'
    assert errors==0
# Verify embedded Power Query snapshots are byte-identical to the clean tables and model fields exist.
model=json.loads((root/'dashboards/PowerBI/RideSharing.SemanticModel/model.bim').read_text())
for table in model['model']['tables']:
    name=table['name']
    if name in frames:
        line=table['partitions'][0]['source']['expression'][1]
        encoded=line.split('"')[1]
        assert zlib.decompress(base64.b64decode(encoded),wbits=-15)==(data/(name+'.csv')).read_bytes()
assert len(model['model']['relationships'])==6
# Supplement exact Excel exercises without changing the original pivot workbook.
p.groupby('PromoApplied').agg(all_transactions=('PaymentID','size'),all_payment_amount=('Amount','sum')).join(p[p.Status.eq('Success')].groupby('PromoApplied').agg(successful_transactions=('PaymentID','size'),successful_payment_amount=('Amount','sum'))).to_csv(reports/'Excel_Q19_all_statuses.csv')
r.assign(MonthName=daily.dt.month_name()).groupby('MonthName',sort=False).size().reindex(['January','February','March','April','May','June','July']).rename('rides').to_csv(reports/'Excel_Q12_month_names.csv')
promo.to_csv(reports/'powerbi_promo_validation.csv')
vehicle=r.merge(d[['DriverID','VehicleType']],on='DriverID',validate='many_to_one').assign(FarePerKm=lambda x:x.Fare/x.Distance_km).groupby('VehicleType').agg(average_fare_per_km=('FarePerKm','mean'),average_tip=('Tip','mean'),ride_count=('RideID','size'))
vehicle.to_csv(reports/'powerbi_vehicle_validation.csv')
t.assign(ResolutionDays=(pd.to_datetime(t.CloseDate)-pd.to_datetime(t.OpenDate)).dt.days.where(t.Status.eq('Resolved') & (t.CloseDate>=t.OpenDate))).groupby('IssueType').agg(tickets=('TicketID','size'),mean_resolved_days=('ResolutionDays','mean')).to_csv(reports/'powerbi_support_validation.csv')
r.assign(Month=daily.dt.strftime('%Y-%m')).groupby('Month').size().rename('ride_count').to_csv(reports/'powerbi_month_validation.csv')
driver=r.groupby('DriverID').agg(ride_count=('RideID','size'),avg_rating=('Rating','mean')).reset_index().merge(d[['DriverID','Name','City','VehicleType']],on='DriverID').sort_values(['avg_rating','DriverID'],ascending=[False,True]).head(5)
driver.to_csv(reports/'powerbi_top_driver_validation.csv',index=False)
pd.DataFrame([{'measure':k,'expected':v} for k,v in values.items()]).to_csv(reports/'powerbi_validation_targets.csv',index=False)
print('PASS: all 5 source tables, 9 Excel cached KPIs, 4 pivot parts,',formulas,'cached formulas, 21 SQL outputs, corrected Q05, 5 embedded CSV snapshots.')
print(json.dumps(values,indent=2)); print('Promo cohorts:\n',promo)
print('Power BI Desktop / MySQL execution: not available; targets are independent expected values, not DAX runtime output.')
