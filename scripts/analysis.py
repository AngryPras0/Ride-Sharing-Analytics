from pathlib import Path
import json
import pandas as pd
root=Path(__file__).resolve().parents[1]; data=root / 'data/processed'; reports=root / 'reports'
r=pd.read_csv(data / 'Rides.csv'); p=pd.read_csv(data / 'Payments.csv'); d=pd.read_csv(data / 'Drivers.csv'); t=pd.read_csv(data / 'SupportTickets.csv')
r['Month']=r.RideDate.str[:7]; r['Completed']=r.Status.eq('Completed'); r['Cancelled']=r.Status.eq('Cancelled')
c=r[r.Completed].copy()
monthly=r.groupby('Month').agg(rides=('RideID','size'),completed=('Completed','sum'),cancelled=('Cancelled','sum')).join(c.groupby('Month').Fare.sum().rename('completed_fare')).fillna(0)
city=r.groupby('Start_Location').agg(rides=('RideID','size'),completed=('Completed','sum'),cancelled=('Cancelled','sum'),avg_rating=('Rating','mean')).join(c.groupby('Start_Location').Fare.sum().rename('completed_fare')).fillna(0)
city['completion_pct']=100*city.completed/city.rides; city['cancel_pct']=100*city.cancelled/city.rides
payment=p.groupby(['PaymentMethod','Status','PromoApplied']).agg(transactions=('PaymentID','size'),amount=('Amount','sum')).reset_index()
vehicle=r.merge(d[['DriverID','VehicleType']],on='DriverID',validate='many_to_one').groupby('VehicleType').agg(rides=('RideID','size'),avg_fare=('Fare','mean'))
for name,frame in [('monthly',monthly),('city',city),('payment',payment),('vehicle',vehicle)]: frame.to_csv(reports / (name+'.csv'))
r[['Distance_km','Duration_min','Fare','Tip','Rating']].describe().to_csv(reports / 'descriptive_statistics.csv')
r[['Distance_km','Duration_min','Fare','Tip','Rating']].corr().to_csv(reports / 'correlations.csv')
r.Status.value_counts().to_csv(reports / 'ride_status.csv')
t.IssueType.value_counts().to_csv(reports / 'ticket_issues.csv')
q17=pd.read_csv(root / 'sql/results/q17.csv'); expected=city.sort_values(['completed_fare','rides'],ascending=False).head(3)
assert set(q17.city)==set(expected.index)
for _,row in q17.iterrows(): assert abs(row.fare-city.loc[row.city,'completed_fare']) < .01
q06=pd.read_csv(root / 'sql/results/q06.csv').set_index('VehicleType')
assert all(abs(q06.loc[k,'avg_fare']-v)<.00001 for k,v in vehicle.avg_fare.items())
assert int(city.completed.sum())==len(c)
metrics={'rows':len(r),'completed':len(c),'cancelled':int(r.Cancelled.sum()),'no_show':int(r.Status.eq('No-show').sum()),'completion_pct':100*len(c)/len(r),'completed_fare':float(c.Fare.sum()),'completed_gross_fare_plus_tip':float((c.Fare+c.Tip).sum()),'avg_rating_all':float(r.Rating.mean()),'payment_transactions':len(p),'successful_payments':int(p.Status.eq('Success').sum()),'success_promo':int((p.Status.eq('Success') & p.PromoApplied.eq('YES')).sum()),'ticket_count':len(t),'resolved_tickets':int(t.Status.eq('Resolved').sum()),'date_min':r.RideDate.min(),'date_max':r.RideDate.max()}
(reports / 'metrics.json').write_text(json.dumps(metrics,indent=2),encoding='utf8')
top=city.sort_values('completed_fare',ascending=False).iloc[0]; topname=city.completed_fare.idxmax()
lines=['# Key business insights','', 'All measures describe a synthetic practice sample, not verified platform performance. Fare is a recorded ride value, not profit or cash collected.', '', '## Verified sample findings', '- {} of {} rides completed ({:.2f}%); {} cancelled and {} were no-shows.'.format(len(c),len(r),metrics['completion_pct'],metrics['cancelled'],metrics['no_show']), '- Completed fares total {:.2f}; adding tips yields {:.2f}. These are separate from payment amounts.'.format(metrics['completed_fare'],metrics['completed_gross_fare_plus_tip']), '- {} has the largest completed fare total ({:.2f}) across {} completed rides. Pickup city is the grouping key.'.format(topname,top.completed_fare,int(top.completed)), '- {} of {} payment transactions are marked successful; {} are both successful and promotional. Transaction counts are not ride counts.'.format(metrics['successful_payments'],len(p),metrics['success_promo']), '- Mean ride rating across all statuses is {:.2f}/5. Ratings on non-completed rides and extreme fares deserve validation before operational use.'.format(metrics['avg_rating_all']), '', '## Prioritized actions and hypotheses', '1. Resolve UserID collisions and unmatched references before using customer cohorts or loyalty metrics. Establish authoritative IDs and quarantine conflicts, then measure match rate.', '2. Reconcile payment and ticket chronology/identity against ride records. Investigate upstream generation or linkage as hypotheses, not proven causes. Track mismatch rates by load.', '3. Once reliable data is available, investigate cancellation and low-rating variation by city and vehicle with comparable exposure and time windows. Monitor completion, rating and incident rates; test interventions before claiming effects.', '', '## Validation and limits', 'SQL and pandas reconcile completed count, completed fare, top-three cities and average fare by vehicle. Different grains and status filters cause legitimate differences. The sample lacks costs, choice exposure, acquisition spend and reliable identities; profit, utilization, causal promotion lift and retention cannot be established. No financial impact is projected.']
(reports / 'Key_Business_Insights.md').write_text(chr(10).join(lines),encoding='utf8')
print(json.dumps(metrics,indent=2)); print(city); print(monthly); print('Cross-tool checks passed')
