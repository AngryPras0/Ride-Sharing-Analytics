from pathlib import Path
import csv
root=Path(__file__).resolve().parents[1]
spec={
'RideID':('text','Recorded ride identifier','Ride grain and link to payments and tickets'),
'UserID':('text','Recorded customer identifier','Join key is not unique in Users; avoid fanout'),
'DriverID':('text','Recorded driver identifier','Links rides to driver attributes'),
'PaymentID':('text','Recorded payment identifier','Transaction grain'),
'TicketID':('text','Recorded support ticket identifier','Ticket grain'),
'Name':('text','Recorded person name','Descriptive attribute; not a key'),
'JoinDate':('date','Recorded joining date in ISO format','Cohort context; do not infer tenure without validation'),
'City':('text','Recorded person city','Geographic segmentation'),
'VehicleType':('text','Recorded driver vehicle category','Fleet segmentation'),
'TotalRides':('integer','Stored total ride count for person','Source aggregate; not necessarily equal to observed ride count'),
'AvgRating':('number','Stored average driver rating','Driver quality context; distinct from ride rating average'),
'IsActive':('integer','Recorded driver active flag','Fleet status segmentation'),
'ReferralUsed':('text','Recorded referral flag','Customer acquisition segmentation; not causal'),
'RideDate':('date','Recorded ride date in ISO format','Time attribution; no time of day'),
'Start_Location':('text','Recorded pickup city','Pickup city segmentation'),
'End_Location':('text','Recorded destination city','Route segmentation'),
'Distance_km':('number','Recorded distance in kilometres','Trip size; extreme values retained'),
'Duration_min':('number','Recorded duration in minutes','Trip duration; extreme values retained'),
'Fare':('number','Recorded base fare excluding tip','Gross recorded fare, not profit or cash collected'),
'Tip':('number','Recorded tip amount','Additional recorded amount'),
'Rating':('number','Recorded ride rating','Experience proxy, not causal'),
'PaymentMethod':('text','Recorded payment method','Payment mix; ride and transaction records have distinct grains'),
'Status':('text','Recorded status for the table grain','Completion, transaction or ticket outcome depending on table'),
'Amount':('number','Recorded transaction amount','Payment value; do not equate automatically to ride fare'),
'PaymentDate':('date','Recorded payment date in ISO format','Transaction timing; chronology defects remain'),
'PromoApplied':('text','Recorded promotional flag','Promo usage, not incremental impact'),
'IssueType':('text','Recorded support issue category','Support demand segmentation'),
'OpenDate':('date','Recorded ticket open date in ISO format','Ticket timing'),
'CloseDate':('date','Recorded ticket close date in ISO format','Ticket timing; validate against status'),
'RideMonth':('text','Derived YYYY-MM from RideDate','Monthly grouping'),
'Weekday':('text','Derived day of week from RideDate','Weekday segmentation'),
'FarePerKm':('number','Derived Fare divided by Distance_km','Trip-level unit fare; sensitive to trip mix'),
'FarePerMinute':('number','Derived Fare divided by Duration_min','Trip-level unit fare; sensitive to trip mix')}
with (root/'data'/'data_dictionary.csv').open('w',encoding='utf8',newline='') as out:
 w=csv.writer(out);w.writerow(['table','column','logical_type','description','business_significance'])
 for path in sorted((root/'data'/'processed').glob('*.csv')):
  with path.open(encoding='utf-8-sig',newline='') as f: headers=next(csv.reader(f))
  for col in headers:
   assert col in spec,(path,col)
   w.writerow([path.stem,col,*spec[col]])
print('Dictionary created')
