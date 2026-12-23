from pathlib import Path
import json
import pandas as pd
root=Path(__file__).resolve().parents[1]
r=pd.read_csv(root / 'data/processed/Rides.csv')
cols=['RideDate','Start_Location','Status','Fare','Rating','PaymentMethod']
records=r[cols].to_dict(orient='records')
template=(root / 'dashboards/template.html').read_text(encoding='utf8')
assert len(records)==5200 and template.count('__DATA__')==1
(root / 'dashboards/Ride_Overview.html').write_text(template.replace('__DATA__',json.dumps(records,separators=(',',':'))),encoding='utf8')
print('Built dashboard with',len(records),'rides')
