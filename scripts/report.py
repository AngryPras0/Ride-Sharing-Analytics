from pathlib import Path
import csv,json,textwrap
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor,white
root=Path(__file__).resolve().parents[1]; reports=root / 'reports'
m=json.loads((reports / 'metrics.json').read_text(encoding='utf8'))
with (reports / 'monthly.csv').open(encoding='utf8',newline='') as f: monthly=list(csv.DictReader(f))
with (reports / 'city.csv').open(encoding='utf8',newline='') as f: cities=list(csv.DictReader(f))
W,H=A4; navy=HexColor('#15334a'); teal=HexColor('#168f82'); muted=HexColor('#536d7a'); ink=HexColor('#1a2d3a'); light=HexColor('#eaf2f4')
c=canvas.Canvas(str(reports / 'Final_Analytics_Report.pdf'),pagesize=A4); c.setTitle('Ride-sharing analytics: synthetic practice project')
def header(title,page):
    c.setFillColor(navy); c.rect(0,H-70,W,70,fill=1,stroke=0); c.setFillColor(white); c.setFont('Helvetica-Bold',17); c.drawString(45,H-43,title)
    c.setFillColor(muted); c.setFont('Helvetica',8); c.drawString(45,28,'SYNTHETIC PRACTICE DATA | NOT PRODUCTION PERFORMANCE'); c.drawRightString(W-45,28,str(page))
def para(text,y,indent=0):
    c.setFont('Helvetica',10); c.setFillColor(ink)
    for line in textwrap.wrap(text,width=88-indent,break_long_words=False,break_on_hyphens=False): c.drawString(45+indent,y,line); y-=14
    return y-8
def section(title,text,y):
    c.setFont('Helvetica-Bold',12);c.setFillColor(teal);c.drawString(45,y,title);return para(text,y-19)
def bars(items,y,scale=1):
    maximum=max(v for _,v in items) or 1
    for label,value in items:
        c.setFillColor(ink); c.setFont('Helvetica',9); c.drawString(45,y,label)
        c.setFillColor(light); c.rect(145,y-3,290,10,fill=1,stroke=0)
        c.setFillColor(teal); c.rect(145,y-3,290*value/maximum,10,fill=1,stroke=0)
        c.setFillColor(ink);c.drawRightString(540,y,format(value,',.0f')); y-=23
    return y
c.setFillColor(navy); c.rect(0,H-290,W,290,fill=1,stroke=0);c.setFillColor(HexColor('#83d8c6'));c.setFont('Helvetica-Bold',10);c.drawString(48,H-75,'PORTFOLIO PROJECT / SYNTHETIC DATA')
c.setFillColor(white);c.setFont('Helvetica-Bold',29);c.drawString(48,H-130,'Ride-sharing analytics');c.setFont('Helvetica',14);c.drawString(48,H-158,'From quality assessment to decision support')
c.setFillColor(ink);c.setFont('Helvetica-Bold',14);c.drawString(48,H-335,'Executive and technical report')
y=H-365;y=para('A connected analysis of rides, drivers, customers, payments and support tickets in a synthetic multi-city practice dataset. Created for portfolio demonstration, not operational decisions.',y)
y=para('Observation window: 30 January to 31 July 2025. January is partial. Results are recorded values, not verified real-world performance.',y)
y=para('Methods: Excel, Python and pandas, SQLite, an offline dashboard and the latest Desktop-saved editable Power BI project (independent live KPI checks pending). Original workbook preserved; core analyses are reproducible from repository scripts.',y)
c.setFillColor(teal);c.rect(48,115,500,62,fill=1,stroke=0);c.setFillColor(white);c.setFont('Helvetica-Bold',11);c.drawString(62,151,'Primary decision: repair identity and event integrity first');c.setFont('Helvetica',10);c.drawString(62,134,'Correlations and synthetic results do not establish causal or financial impact.')
c.showPage();header('Contents and executive summary',2);y=H-98
y=para('Contents: 2 Executive summary and objectives | 3 Dataset and quality | 4 Methods and KPIs | 5 Exploratory trends | 6 Business analysis | 7 Power BI model | 8 Offline dashboard | 9 Recommendations, limitations and conclusion',y)
y=section('Executive summary', 'Of 5,200 recorded rides, 4,690 were completed (90.19 percent). Completed base fare totals 92,152,074 recorded units; fare plus tip totals 92,383,506.85. These totals are neither collected cash nor profit.',y)
y=para('Data trust is the limiting finding: 1,295 ride user references are unmatched and 2,228 refer to duplicated user IDs. Of 2,200 matched payments, 1,122 predate their linked ride. 239 of 240 tickets have a user ID different from the linked ride.',y)
y=section('Business problem and objectives','Operations, customer service, finance and marketing need consistent views of ride completion, fares, customer experience and payment behavior. The project evaluates these questions while demonstrating cleaning, relational analysis, validation and communication.',y)
y=section('Top three actions','First establish authoritative user keys. Second reconcile payment chronology and ticket identity. Third investigate city and quality variation only after data repair, using comparable periods and monitored experiments.',y)
c.showPage();header('Dataset and data quality',3);y=H-98
y=section('Dataset overview','Five populated tables: 5,200 Rides, 320 Drivers, 1,200 Users, 2,200 Payments and 240 SupportTickets. RideID, DriverID, PaymentID and TicketID are unique in populated tables; UserID is not.',y)
y=section('Cleaning methodology','Excluded 2,515 fully blank formatted worksheet rows across Drivers, Users and SupportTickets. Kept every populated record, including duplicate IDs and extreme values. Excel serial dates were standardized to ISO dates; numeric fields parsed and text trimmed. No missing populated fields were observed after conversion.',y)
y=section('Relationships and integrity','Rides to Drivers and Payments or Tickets to Rides matched by ID in this sample. Users contains 349 duplicated IDs affecting 947 rows. A direct Users join can fan out ride totals; user-facing queries aggregate names or remain at ID grain. Ticket user mismatch and payment chronology remain unresolved.',y)
y=section('Outlier and validity review','Recorded distance ranges 2.5 to 2,266 km, duration 11 to 2,883 minutes and fare 111 to 50,000. IQR fences flagged none for these measures in this distribution, which does not prove plausibility. Extreme synthetic records are retained and displayed with caveats.',y)
y=para('The data quality report provides before-and-after null, duplicate, blank-row, relationship and IQR statistics. No alteration was made simply to improve realism.',y)
c.showPage();header('Methods and KPI definitions',4);y=H-98
y=section('Tools and analytical methodology','Excel contains typed data, derived formulas, conditional formatting and pivot tables. SQLite runs 21 question-led queries, including joins, CTEs and windows. Pandas computes descriptive, trend, city and correlation tables. The HTML dashboard filters the ride grain offline. SQLite was executed; MySQL port supplied but untested. The latest Desktop-saved Power BI source has eight pages, seven tables, six relationships, 36 measures and 12 calculated columns. Independent live DAX verification is pending.',y)
y=section('KPI definitions and interpretation','Ride count = number of RideIDs. Completed count = rides with Status Completed. Completion rate = completed / all selected rides: 90.19 percent. Completed fare = sum of Fare for completed rides: 92,152,074; excludes tips. Gross fare plus tip = sum of Fare + Tip for completed rides: 92,383,506.85.',y)
y=para('Mean rating = average Rating across all ride statuses: 3.01 / 5. Payment success = successful transactions / all payment transactions: 2,109 / 2,200 (95.86 percent). Successful promotional transactions = 625. Resolved tickets = 183 / 240 (76.25 percent). Denominators and statuses differ, so these metrics must not be combined by an unaggregated join.',y)
y=section('Validation','Completed count and fare reconcile in Excel, SQLite and pandas. SQL and pandas also reconcile top three pickup cities by completed fare and mean fare by vehicle. Counts and sums are checked with explicit grain, status and definition rather than comparing incompatible amounts.',y)
c.showPage();header('Exploratory analysis',5);y=H-98
y=section('Ride volume by recorded month','All ride statuses; January contains only two days and is not comparable with complete months.',y)
y=bars([(r['Month'],int(r['rides'])) for r in monthly],y)
y=para('February through July lie between 809 and 898 recorded rides per month. June has the most (898); July has 863, down 35 rides or 3.9 percent from June. This is descriptive, not a forecast or evidence of demand.',y)
y=section('Distribution and relationships','The descriptive and correlation CSVs retain the whole ride population. They support examination of fare, distance, duration, rating and tip, but unusual ranges and synthetic generation limit operational interpretation. A correlation describes association, not a causal mechanism.',y)
y=para('Check segmented distributions and denominators before making pricing or service decisions. The data lacks cancelled-request reasons and a verified exposure base.',y)
c.showPage();header('Business analysis',6);y=H-98
y=section('Completed base fare by pickup city','This ranking sums Fare for Completed rides only; it is not recognized revenue or margin.',y)
y=bars([(r['Start_Location'],float(r['completed_fare'])) for r in sorted(cities,key=lambda r:float(r['completed_fare']),reverse=True)],y)
y=para('Delhi leads with 24,126,092 from 769 completed rides, although Bangalore has more completed rides (824). Fare mix or unusually long trips may contribute; neither is proven as the cause. Investigate distributions and route mix before allocating resources.',y)
y=section('Service and payments','Across all rides, 354 were cancelled and 156 were no-shows. Mean rating is 3.01 out of 5. Successful payments are 2,109 of 2,200 transactions; 625 successful transactions carry a promo flag. This does not measure promo incrementality or cash reconciliation.',y)
y=para('183 of 240 tickets are marked resolved; 57 are unresolved (23.75 percent). Corrected SQL Q05 returns those 57. The frequent ticket-to-ride user disagreement prevents reliable attribution of tickets to customers. Payment chronology likewise blocks lifecycle interpretation until repaired.',y)
c.showPage();header('Power BI semantic model',7);y=H-98
y=para('The latest Desktop-saved Power BI project uses single-direction relationships at distinct analytical grains. Seven tables, six relationships, 36 measures, 12 calculated columns and eight pages were confirmed in the source. The figure is a reconstructed model diagram, not a native Desktop screenshot.',y)
from reportlab.lib.utils import ImageReader
c.drawImage(ImageReader(str(root / 'dashboards/screenshots/powerbi_model.png')),48,235,width=499,height=390,preserveAspectRatio=True,anchor='c')
y=section('Validation boundary','All 62 visual definitions, 144 field references and five embedded CSV snapshots passed static checks. Compare native DAX results with the independent Power BI validation targets before claiming live report acceptance. Earlier PBIX drafts and local caches are excluded.',200)
c.showPage();header('Offline dashboard overview',8);y=H-98
y=para('The offline HTML dashboard filters ride records by pickup city, status and month. Cards, monthly volume, city fares and status bars update together. The screenshot shows the unfiltered view; open the HTML file for interaction.',y)
from reportlab.lib.utils import ImageReader
image=ImageReader(str(root / 'dashboards' / 'screenshots' / 'overview.jpeg')); c.drawImage(image,48,180,width=499,height=471,preserveAspectRatio=True,anchor='c')
y=section('Interpretation and scope','Ride filters do not establish customer, payment or ticket performance. Use the separately grained tables and quality report for those measures. The separate Desktop-saved PBIP models rides, drivers, recorded user keys, users, payments, tickets and calendar. This screenshot is the HTML dashboard only.',150)
c.showPage();header('Recommendations and conclusion',9);y=H-98
y=section('Priority 1 | Establish identity integrity','Resolve duplicated and unmatched UserIDs against an authoritative source; add uniqueness and referential checks to ingestion. Monitor duplicate-key and unmatched-ride rates each refresh. Do not infer retention or lifetime value until identity is reliable.',y)
y=section('Priority 2 | Reconcile lifecycle events','Investigate 1,122 payment dates preceding linked ride dates and 239 ticket-user mismatches. Confirm whether timestamps, test data or linking rules explain them. Track mismatch rates and require documented resolution before finance or service attribution.',y)
y=section('Priority 3 | Diagnose variation','After repair, compare completion and fare distributions by city, route and vehicle over full periods with ride counts and uncertainty. Investigate Delhi fare mix and monitor cancellations and ratings; test any intervention with a defined comparison group.',y)
y=section('Potential impact, limitations and future scope','Better data controls may reduce reporting ambiguity, but no savings, uplift or causal impact can be estimated from this synthetic sample. No costs, supply, exposure, marketing experiment or verified customer keys are available. January is partial; extreme values and inconsistent lifecycle events limit generalization.',y)
y=para('Future work: validate source units and event chronology, establish authoritative customer identity, add geographic route and supply context, measure cohort retention, and independently verify live DAX and report behavior in Desktop and govern reporting after the base data passes integrity checks.',y)
y=section('Conclusion','The portfolio demonstrates a reproducible, grain-aware path from raw workbook to quality assessment, SQL, Excel, dashboard and decision-oriented communication. Findings are practice results and hypotheses, not operational facts.',y)
c.save()
e=canvas.Canvas(str(reports / 'Executive_Summary.pdf'),pagesize=A4);e.setTitle('Ride-sharing executive summary');e.setFillColor(navy);e.rect(0,H-100,W,100,fill=1,stroke=0);e.setFillColor(white);e.setFont('Helvetica-Bold',21);e.drawString(45,H-60,'Ride-sharing | executive summary');e.setFillColor(ink);e.setFont('Helvetica',10)
line_y=H-130
for paragraph in ['Synthetic practice data, 30 January to 31 July 2025. January is partial.','5,200 recorded rides; 4,690 completed (90.19 percent). Completed base fare: 92,152,074 recorded units. Mean ride rating: 3.01 / 5.','Delhi recorded 24,126,092 in completed base fare. Bangalore had the most completed rides at 824. These are descriptive, not profit or causal results.','Data trust dominates: 1,295 unmatched ride UserIDs; 2,228 rides mapped to duplicated user IDs; 1,122 payments dated before linked rides; 239 of 240 tickets disagree with the linked ride user.','Priorities: (1) establish unique authoritative user keys; (2) reconcile payment and ticket linkage; (3) investigate city, route and service variation after repair using comparable periods and controlled tests.','No financial uplift is estimated. See the full report and repository documentation for definitions, validation and limitations.']:
    for line in textwrap.wrap(paragraph,width=88,break_long_words=False): e.drawString(45,line_y,line);line_y-=15
    line_y-=14
e.setFillColor(teal);e.setFont('Helvetica-Bold',9);e.drawString(45,42,'PRACTICE DATA | NOT PRODUCTION PERFORMANCE');e.save()
print('Wrote both PDFs')
