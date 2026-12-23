"""Generate a separate experimental Power BI draft (PBIP/PBIR/TMSL).
Run from any location with Python 3.10+; no Power BI or third-party package needed.
Power BI Desktop is required to load, refresh and save as PBIX. The authoritative Desktop-saved project in dashboards/PowerBI is not changed.
"""
from pathlib import Path
import csv, json, zlib, base64, uuid, statistics, shutil, zipfile
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data/processed'
OUT=ROOT/'dashboards/PowerBI_Generated'
NAME='RideSharing'
SEM=OUT/(NAME+'.SemanticModel'); REP=OUT/(NAME+'.Report')
def write(p,obj):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n', encoding='utf-8')
def uid(s): return uuid.uuid5(uuid.NAMESPACE_URL,'ridesharing/'+s).hex[:20]
def tag(s): return str(uuid.uuid5(uuid.NAMESPACE_URL,'ridesharing/'+s))
def schema(p,v): return f'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/{p}/{v}/schema.json'
def rows(t): 
    with (DATA/(t+'.csv')).open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))
TYPES={
'Rides':dict(RideID='string',RideDate='dateTime',UserID='string',DriverID='string',Start_Location='string',End_Location='string',Distance_km='double',Duration_min='double',Fare='double',Tip='double',Rating='double',PaymentMethod='string',Status='string'),
'Drivers':dict(DriverID='string',Name='string',JoinDate='dateTime',City='string',VehicleType='string',TotalRides='double',AvgRating='double',IsActive='int64'),
'Users':dict(UserID='string',Name='string',JoinDate='dateTime',City='string',ReferralUsed='string',TotalRides='double'),
'Payments':dict(PaymentID='string',RideID='string',Amount='double',PaymentDate='dateTime',PaymentMethod='string',PromoApplied='string',Status='string'),
'SupportTickets':dict(TicketID='string',UserID='string',RideID='string',IssueType='string',OpenDate='dateTime',CloseDate='dateTime',Status='string'),
'UserKeys':dict(UserID='string',MasterRows='int64',IdentityQuality='string'),
'Calendar':dict(Date='dateTime',Year='int64',Month='string',Weekday='string',WeekdayOrder='int64')}
MTYPES={'string':'type text','dateTime':'type date','int64':'Int64.Type','double':'type number'}
def source(t):
    b=(DATA/(t+'.csv')).read_bytes()
    comp=zlib.compressobj(level=9,wbits=-15)
    encoded=base64.b64encode(comp.compress(b)+comp.flush()).decode()
    pairs=', '.join('{"'+c+'", '+MTYPES[dt]+'}' for c,dt in TYPES[t].items())
    return ['let',f'    Snapshot = Binary.Decompress(Binary.FromText("{encoded}", BinaryEncoding.Base64), Compression.Deflate),',
            f'    Source = if SourceFolder = "" then Snapshot else File.Contents(SourceFolder & "/" & "{t}.csv"),',
            '    CSV = Csv.Document(Source, [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
            '    Headers = Table.PromoteHeaders(CSV, [PromoteAllScalars=true]),',
            f'    Typed = Table.TransformColumnTypes(Headers, {{{pairs}}}, "en-US")',
            'in','    Typed']
USER_M=['let','    Master = Table.Group(Users, {"UserID"}, {{"MasterRows", each Table.RowCount(_), Int64.Type}}),',
        '    Keys = Table.Distinct(Table.Combine({Table.SelectColumns(Users, {"UserID"}), Table.SelectColumns(Rides, {"UserID"}), Table.SelectColumns(SupportTickets, {"UserID"})})),',
        '    Joined = Table.NestedJoin(Keys, {"UserID"}, Master, {"UserID"}, "Master", JoinKind.LeftOuter),',
        '    Expanded = Table.ExpandTableColumn(Joined, "Master", {"MasterRows"}),',
        '    Counts = Table.ReplaceValue(Expanded, null, 0, Replacer.ReplaceValue, {"MasterRows"}),',
        '    Typed = Table.TransformColumnTypes(Counts, {{"MasterRows", Int64.Type}, {"UserID", type text}}),',
        '    Quality = Table.AddColumn(Typed, "IdentityQuality", each if [MasterRows] = 0 then "Unmatched" else if [MasterRows] = 1 then "Unique master row" else "Ambiguous", type text)',
        'in','    Quality']
CAL_M=['let','    First = Date.StartOfYear(List.Min(Rides[RideDate])),',
       '    Last = Date.EndOfYear(List.Max(Rides[RideDate])),',
       '    Source = Table.FromList(List.Dates(First, Duration.Days(Last-First)+1, #duration(1,0,0,0)), Splitter.SplitByNothing(), {"Date"}),',
       '    Typed = Table.TransformColumnTypes(Source, {{"Date", type date}}),',
       '    Year = Table.AddColumn(Typed, "Year", each Date.Year([Date]), Int64.Type),',
       '    Month = Table.AddColumn(Year, "Month", each Date.ToText([Date], "yyyy-MM", "en-US"), type text),',
       '    Weekday = Table.AddColumn(Month, "Weekday", each Date.DayOfWeekName([Date], "en-US"), type text),',
       '    WeekdayOrder = Table.AddColumn(Weekday, "WeekdayOrder", each Date.DayOfWeek([Date], Day.Monday)+1, Int64.Type)',
       'in','    WeekdayOrder']
FMT={'dateTime':'yyyy-MM-dd','double':'#,0.00','int64':'#,0'}
KEYS={'Rides':'RideID','Drivers':'DriverID','Payments':'PaymentID','SupportTickets':'TicketID','UserKeys':'UserID','Calendar':'Date'}
def col(t,c,dt,expr=None,fmt=None):
    o={'name':c,'dataType':dt,'isHidden':False,'summarizeBy':'none','lineageTag':tag(t+'/'+c)}
    if expr: o.update(type='calculated',expression=expr)
    else: o['sourceColumn']=c
    if fmt or dt in FMT: o['formatString']=fmt or FMT[dt]
    if KEYS.get(t)==c: o['isKey']=True
    if t=='Calendar' and c=='Weekday': o['sortByColumn']='WeekdayOrder'
    return o
# Exact DAX exercise definitions; no aggressive cleaning or inference of missing identity.
ratio=sorted(float(x['Fare'])/float(x['Distance_km']) for x in rows('Rides') if float(x['Distance_km'])>0)
q1,_,q3=statistics.quantiles(ratio,n=4,method='inclusive'); fence=q3+1.5*(q3-q1)
CALCS={
'Rides':[
('Fare per km','double','DIVIDE(Rides[Fare], Rides[Distance_km])','#,0.00'),
('Ride Value','string','SWITCH(TRUE(), Rides[Fare] > 500, "High Value", Rides[Fare] >= 200, "Medium", "Low Value")',None),
('Long Ride','string','IF(Rides[Duration_min] > 60, "Over 60 min", "60 min or less")',None),
('Route','string','Rides[Start_Location] & " → " & Rides[End_Location]',None),
('Driver Name','string','RELATED(Drivers[Name])',None),
('Identity Quality','string','RELATED(UserKeys[IdentityQuality])',None),
('Fare/km Exception','string',f'IF(Rides[Fare per km] > {fence:.10f}, "Above upper IQR fence", "Within screen")',None),
('Promo Group','string','VAR Successful = COUNTROWS(FILTER(RELATEDTABLE(Payments), Payments[Status] = "Success")) VAR Promo = COUNTROWS(FILTER(RELATEDTABLE(Payments), Payments[Status] = "Success" && Payments[PromoApplied] = "YES")) RETURN IF(Successful = 0 || ISBLANK(Successful), "No successful linked payment", IF(Promo > 0, "YES", "NO"))',None)],
'Drivers':[('Driver Label','string','Drivers[DriverID] & " • " & Drivers[Name] & " | " & Drivers[City] & " | " & Drivers[VehicleType]',None)],
'SupportTickets':[('Resolution Days','int64','IF(SupportTickets[Status] = "Resolved" && NOT ISBLANK(SupportTickets[OpenDate]) && NOT ISBLANK(SupportTickets[CloseDate]) && SupportTickets[CloseDate] >= SupportTickets[OpenDate], DATEDIFF(SupportTickets[OpenDate], SupportTickets[CloseDate], DAY), BLANK())','#,0'),('Linked Ride User','string','RELATED(Rides[UserID])',None),('Ticket User Check','string','IF(SupportTickets[UserID] = SupportTickets[Linked Ride User], "Match", "Mismatch")',None)]
}
N='#,0'; D='#,0.00'; P='0.00%'
MEAS={
'Rides':[
('Ride Count','COUNTROWS(Rides)',N),
('Completed Rides','CALCULATE([Ride Count], KEEPFILTERS(Rides[Status] = "Completed"))',N),
('Cancelled Rides','CALCULATE([Ride Count], KEEPFILTERS(Rides[Status] = "Cancelled"))',N),
('Completion Rate','DIVIDE([Completed Rides], [Ride Count])',P),
('Cancellation Rate','DIVIDE([Cancelled Rides], [Ride Count])',P),
('Completed Fare','CALCULATE(SUM(Rides[Fare]), KEEPFILTERS(Rides[Status] = "Completed"))',D),
('Total Revenue','CALCULATE(SUMX(Rides, Rides[Fare] + Rides[Tip]), KEEPFILTERS(Rides[Status] = "Completed"))',D),
('Average Fare','AVERAGE(Rides[Fare])',D),
('Average Distance','AVERAGE(Rides[Distance_km])',D),
('Promo Cohort Average Fare','CALCULATE([Average Fare], KEEPFILTERS(Rides[Promo Group] IN {"YES", "NO"}))',D),
('Promo Cohort Average Tip','CALCULATE([Average Tip], KEEPFILTERS(Rides[Promo Group] IN {"YES", "NO"}))',D),
('Average Tip','AVERAGE(Rides[Tip])',D),
('Average Rating','AVERAGE(Rides[Rating])','0.00'),
('Average Fare per km','AVERAGE(Rides[Fare per km])',D),
('Average Tip Percentage','AVERAGEX(FILTER(Rides, Rides[Fare] > 0), DIVIDE(Rides[Tip], Rides[Fare]))',P),
('Long Rides','CALCULATE([Ride Count], KEEPFILTERS(Rides[Long Ride] = "Over 60 min"))',N),
('Active Drivers Last 30 Days (Today)','VAR EndDate = TODAY() RETURN COALESCE(CALCULATE(DISTINCTCOUNT(Rides[DriverID]), REMOVEFILTERS(\'Calendar\'), Rides[RideDate] > EndDate - 30, Rides[RideDate] <= EndDate, KEEPFILTERS(Rides[Status] = "Completed"), KEEPFILTERS(Drivers[IsActive] = 1)), 0)',N),
('Active Drivers Last 30 Days (Sample)','VAR EndDate = CALCULATE(MAX(Rides[RideDate]), REMOVEFILTERS()) RETURN COALESCE(CALCULATE(DISTINCTCOUNT(Rides[DriverID]), REMOVEFILTERS(\'Calendar\'), Rides[RideDate] > EndDate - 30, Rides[RideDate] <= EndDate, KEEPFILTERS(Rides[Status] = "Completed"), KEEPFILTERS(Drivers[IsActive] = 1)), 0)',N),
('Repeat IDs Current Year','VAR Y = YEAR(TODAY()) RETURN COALESCE(COUNTROWS(FILTER(VALUES(UserKeys[UserID]), CALCULATE([Completed Rides], FILTER(ALL(\'Calendar\'), \'Calendar\'[Year] = Y)) >= 5)), 0)',N),
('Repeat IDs Sample Year','VAR Y = YEAR(CALCULATE(MAX(Rides[RideDate]), REMOVEFILTERS())) RETURN COALESCE(COUNTROWS(FILTER(VALUES(UserKeys[UserID]), CALCULATE([Completed Rides], FILTER(ALL(\'Calendar\'), \'Calendar\'[Year] = Y)) >= 5)), 0)',N),
('Top 5 Driver Rating','VAR Candidates = FILTER(ALLSELECTED(Drivers[Driver Label]), NOT ISBLANK([Average Rating])) VAR TopDrivers = TOPN(5, Candidates, [Average Rating], DESC, Drivers[Driver Label], ASC) VAR ThisDriver = SELECTEDVALUE(Drivers[Driver Label]) RETURN IF(CONTAINS(TopDrivers, Drivers[Driver Label], ThisDriver), [Average Rating], BLANK())','0.00'),
('Top 5 Driver Ride Count','IF(NOT ISBLANK([Top 5 Driver Rating]), [Ride Count], BLANK())',N),
('Unique-Master Ride Count','CALCULATE([Ride Count], KEEPFILTERS(Rides[Identity Quality] = "Unique master row"))',N),
('Fare/km Flags','CALCULATE([Ride Count], KEEPFILTERS(Rides[Fare/km Exception] = "Above upper IQR fence"))',N)
],
'Payments':[
('Payment Transactions','COUNTROWS(Payments)',N),
('Failed Payments','CALCULATE([Payment Transactions], KEEPFILTERS(Payments[Status] = "Failed"))',N),
('Payment Failure Rate','DIVIDE([Failed Payments], [Payment Transactions])',P),
('Successful Payments','CALCULATE([Payment Transactions], KEEPFILTERS(Payments[Status] = "Success"))',N),
('Successful Promo Payments','CALCULATE([Successful Payments], KEEPFILTERS(Payments[PromoApplied] = "YES"))',N),
('Successful Payment Amount','CALCULATE(SUM(Payments[Amount]), KEEPFILTERS(Payments[Status] = "Success"))',D)],
'SupportTickets':[
('Support Tickets','COUNTROWS(SupportTickets)',N),
('Resolved Tickets','CALCULATE([Support Tickets], KEEPFILTERS(SupportTickets[Status] = "Resolved"))',N),
('Unresolved Tickets','CALCULATE([Support Tickets], KEEPFILTERS(SupportTickets[Status] <> "Resolved"))',N),
('Unresolved Rate','DIVIDE([Unresolved Tickets], [Support Tickets])',P),
('Average Resolution Days','AVERAGE(SupportTickets[Resolution Days])',D),
('Mismatched Ticket Users','CALCULATE([Support Tickets], KEEPFILTERS(SupportTickets[Ticket User Check] = "Mismatch"))',N)]
}
def table(t):
    e=USER_M if t=='UserKeys' else CAL_M if t=='Calendar' else source(t)
    o={'name':t,'lineageTag':tag(t),'columns':[col(t,c,dt) for c,dt in TYPES[t].items()]+[col(t,c,dt,expr,fmt) for c,dt,expr,fmt in CALCS.get(t,[])],
       'partitions':[{'name':t,'mode':'import','source':{'type':'m','expression':e}}]}
    if t in MEAS: o['measures']=[{'name':n,'expression':x,'formatString':f,'lineageTag':tag(t+'/measure/'+n)} for n,x,f in MEAS[t]]
    return o
def rel(a,c,b,d):
    return {'name':tag(a+c+b+d),'fromTable':a,'fromColumn':c,'toTable':b,'toColumn':d,'fromCardinality':'many','toCardinality':'one','crossFilteringBehavior':'oneDirection','isActive':True}
relationships=[rel('Rides','DriverID','Drivers','DriverID'),rel('Rides','UserID','UserKeys','UserID'),rel('Users','UserID','UserKeys','UserID'),rel('Payments','RideID','Rides','RideID'),rel('SupportTickets','RideID','Rides','RideID'),rel('Rides','RideDate','Calendar','Date')]
db={'name':NAME,'compatibilityLevel':1601,'model':{'culture':'en-US','defaultPowerBIDataSourceVersion':'powerBI_V3','sourceQueryCulture':'en-US','discourageImplicitMeasures':False,'tables':[table(t) for t in TYPES],
      'relationships':relationships,'expressions':[{'name':'SourceFolder','kind':'m','expression':'"" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=false]','lineageTag':tag('SourceFolder')}],
      'annotations':[{'name':'PBI_QueryOrder','value':json.dumps(list(TYPES)+['SourceFolder'])},{'name':'__PBI_TimeIntelligenceEnabled','value':'0'}]}}
write(SEM/'model.bim',db)
write(SEM/'definition.pbism',{'version':'1.0','settings':{}})
write(OUT/(NAME+'.pbip'),{'version':'1.0','artifacts':[{'report':{'path':NAME+'.Report'}}],'settings':{'enableAutoRecovery':True}})
write(REP/'definition.pbir',{'$schema':'https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/2.0.0/schema.json','version':'4.0','datasetReference':{'byPath':{'path':'../'+NAME+'.SemanticModel'}}})
# Reuse the saved project resources; the authoritative Desktop-saved PBIP is never overwritten.
authoritative=ROOT/'dashboards/PowerBI/RideSharing.Report'
for relative in ('definition/report.json','definition/version.json'):
    dest=REP/relative; dest.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(authoritative/relative,dest)
shutil.copytree(authoritative/'StaticResources',REP/'StaticResources',dirs_exist_ok=True)
pages=[]
def lit(x):
    return {'expr':{'Literal':{'Value':x}}}
def projection(t,c,m=False):
    return {'field':{('Measure' if m else 'Column'):{'Expression':{'SourceRef':{'Entity':t}},'Property':c}},'queryRef':t+'.'+c,'nativeQueryRef':c,**({} if m else {'active':True})}
def C(t,c): return projection(t,c)
def M(t,c): return projection(t,c,True)
def newpage(title,subtitle):
    p=uid('page/'+title); pages.append(p)
    write(REP/'definition/pages'/p/'page.json',{'$schema':schema('page','2.2.0'),'name':p,'displayName':title,'displayOption':'FitToPage','height':1080,'width':1920,'objects':{'background':[{'properties':{'color':{'solid':{'color':lit("'#EAF3F2'")}}}}]}})
    textbox(p,'Heading',title,(36,15,1848,65),28,True)
    textbox(p,'Context',subtitle,(36,80,1848,54),16)
    return p
def add(p,title,typ,pos,roles=None,sort=None,objects=None,extra=None):
    n=uid(p+'/'+title); x,y,w,h=pos
    assert x>=0 and y>=0 and x+w<=1920 and y+h<=1080,(title,pos)
    folder=REP/'definition/pages'/p/'visuals'
    i=len(list(folder.glob('*/visual.json')))
    v={'visualType':typ,'drillFilterOtherVisuals':True}
    if roles:
        v['query']={'queryState':{k:{'projections':vv} for k,vv in roles.items()}}
        if sort: v['query']['sortDefinition']={'sort':[{'field':sort[0]['field'],'direction':sort[1]}],'isDefaultSort':True}
    if objects: v['objects']=objects
    if typ!='textbox': v['visualContainerObjects']={'title':[{'properties':{'show':lit('true'),'text':lit("'"+title.replace("'","''")+"'"),'fontSize':lit('16D')}}]}
    obj={'$schema':schema('visualContainer','2.16.0'),'name':n,'position':{'x':x,'y':y,'width':w,'height':h,'z':i,'tabOrder':i},'visual':v}
    if extra: obj.update(extra)
    write(folder/n/'visual.json',obj)
def textbox(p,title,value,pos,size,bold=False): 
    add(p,title,'textbox',pos,objects={'general':[{'properties':{'paragraphs':[{'textRuns':[{'value':value,'textStyle':{'fontSize':str(size)+'pt','color':'#0F4C4A',**({'fontWeight':'bold'} if bold else {})}}]}]}}]})
def card(p,title,measures,pos): 
    add(p,title,'cardVisual',pos,{'Data':measures},objects={'value':[{'properties':{'labelDisplayUnits':lit('1D')},'selector':{'metadata':m['queryRef']}} for m in measures]+[{'properties':{'fontSize':lit('25D')},'selector':{'id':'default'}}]})
def chart(p,title,cat,vals,pos,typ='clusteredBarChart',asc=False,tooltips=None):
    roles={'Category':[cat],'Y':vals}
    if tooltips: roles['Tooltips']=tooltips
    add(p,title,typ,pos,roles,(cat,'Ascending') if asc else (vals[0],'Descending'),objects={'labels':[{'properties':{'show':lit('true'),'fontSize':lit('12D')}}]})
def slicer(p,title,c,pos): add(p,title,'slicer',pos,{'Values':[c]},objects={'data':[{'properties':{'mode':lit("'Dropdown'")}}]})
def tablev(p,title,vs,pos): add(p,title,'tableEx',pos,{'Values':vs})
def rm(c): return M('Rides',c)
def pm(c): return M('Payments',c)
def tm(c): return M('SupportTickets',c)
def rc(c): return C('Rides',c)
def dc(c): return C('Drivers',c)
def pc(c): return C('Payments',c)
def tc(c): return C('SupportTickets',c)
def cc(c): return C('Calendar',c)
# Four to six focused visuals per page. No report-level filter hides the baseline.
p=newpage('Executive overview','Synthetic practice data | January–July 2025 | completed revenue = recorded fare + tip; not cash, net revenue or profit.')
card(p,'Core ride KPIs',[rm('Ride Count'),rm('Completed Rides'),rm('Completion Rate'),rm('Total Revenue'),rm('Average Fare')],(36,140,1848,175))
slicer(p,'Pickup city',rc('Start_Location'),(36,330,390,95)); slicer(p,'Vehicle type',dc('VehicleType'),(440,330,390,95)); slicer(p,'Ride payment method',rc('PaymentMethod'),(844,330,390,95)); slicer(p,'Ride month',cc('Month'),(1248,330,636,95))
chart(p,'Completed base fare by pickup city',rc('Start_Location'),[rm('Completed Fare')],(36,442,910,485))
chart(p,'Ride outcomes',rc('Status'),[rm('Ride Count')],(960,442,924,485))
textbox(p,'Readout','Check: 5,200 rides; 4,690 completed; recorded completed base fare 92,152,074. Filters change the same ride-grain measures.',(36,949,1848,100),16)
p=newpage('Ride operations','City = ride pickup location; long ride = duration >60 minutes. The historical sample contains extreme synthetic trips.')
card(p,'Efficiency and quality',[rm('Average Fare per km'),rm('Average Tip Percentage'),rm('Long Rides'),rm('Cancellation Rate')],(36,140,1848,160))
chart(p,'Mean ride fare per km by vehicle',dc('VehicleType'),[rm('Average Fare per km')],(36,315,600,335))
chart(p,'Cancellation rate by pickup city',rc('Start_Location'),[rm('Cancellation Rate')],(650,315,650,335))
chart(p,'Ride value classification',rc('Ride Value'),[rm('Ride Count')],(1314,315,570,335))
chart(p,'Long versus standard duration',rc('Long Ride'),[rm('Ride Count')],(36,665,600,325))
tablev(p,'Route counts • start to end',[rc('Start_Location'),rc('End_Location'),rm('Ride Count')],(650,665,650,325))
chart(p,'Mean tip percentage by vehicle',dc('VehicleType'),[rm('Average Tip Percentage')],(1314,665,570,325))
p=newpage('Demand and drivers','Ride dates contain no time of day or true requests/supply. January is partial; current-date KPIs differ from historical sample KPIs.')
card(p,'Historical vs current active drivers',[rm('Active Drivers Last 30 Days (Sample)'),rm('Active Drivers Last 30 Days (Today)')],(36,140,900,155))
slicer(p,'Driver home city',dc('City'),(960,140,450,155)); slicer(p,'Vehicle type',dc('VehicleType'),(1424,140,460,155))
chart(p,'Monthly ride activity',cc('Month'),[rm('Ride Count'),rm('Completed Rides')],(36,310,950,335),'lineChart',True)
chart(p,'Ride records by weekday',cc('Weekday'),[rm('Ride Count')],(1000,310,884,335),'clusteredColumnChart',True)
chart(p,'Top 5 drivers by observed mean ride rating',dc('Driver Label'),[rm('Top 5 Driver Rating')],(36,660,1140,360),tooltips=[rm('Top 5 Driver Ride Count'),rm('Total Revenue')])
chart(p,'Completed fare + tip by vehicle',dc('VehicleType'),[rm('Total Revenue')],(1190,660,694,360))
p=newpage('Driver revenue and activity','Driver city is the profile home city. Sample ride volume is not the profile lifetime count. Recorded completed fare + tip is not profit.')
slicer(p,'Driver home city',dc('City'),(36,140,600,100)); slicer(p,'Vehicle type',dc('VehicleType'),(650,140,600,100)); slicer(p,'Pickup city',rc('Start_Location'),(1264,140,620,100))
card(p,'Driver outcomes',[rm('Completed Rides'),rm('Total Revenue'),rm('Average Rating'),rm('Cancellation Rate')],(36,255,1848,155))
tablev(p,'Driver-level recorded revenue and ride activity',[dc('DriverID'),dc('Name'),dc('City'),dc('VehicleType'),rm('Ride Count'),rm('Completed Rides'),rm('Average Rating'),rm('Total Revenue'),rm('Cancellation Rate')],(36,425,1140,570))
chart(p,'Top five observed ratings (hover for rides and fare)',dc('Driver Label'),[rm('Top 5 Driver Rating')],(1190,425,694,570),tooltips=[rm('Top 5 Driver Ride Count'),rm('Total Revenue')])
p=newpage('Payments and promotions','Payment failure uses transaction grain. Promo ride cohorts use any successful linked promotional payment; they are non-causal and exclude unlinked/failed-only rides.')
card(p,'Payment reliability',[pm('Payment Transactions'),pm('Successful Payments'),pm('Failed Payments'),pm('Payment Failure Rate'),pm('Successful Promo Payments')],(36,140,1848,160))
chart(p,'Transaction failure rate by method',pc('PaymentMethod'),[pm('Payment Failure Rate')],(36,315,900,335))
chart(p,'Successful payment amount by promo',pc('PromoApplied'),[pm('Successful Payment Amount')],(950,315,934,335))
chart(p,'Mean fare by successful promo cohort',rc('Promo Group'),[rm('Promo Cohort Average Fare')],(36,665,900,335))
chart(p,'Mean tip by successful promo cohort',rc('Promo Group'),[rm('Promo Cohort Average Tip')],(950,665,934,335))
p=newpage('Customer and support','UserID is not a verified identity. Tickets are linked using RideID; 239 of 240 ticket user IDs disagree with their linked ride user.')
card(p,'Support and customer coverage',[tm('Support Tickets'),tm('Unresolved Tickets'),tm('Unresolved Rate'),tm('Average Resolution Days'),rm('Repeat IDs Sample Year'),rm('Repeat IDs Current Year')],(36,140,1848,160))
chart(p,'Ticket volume by issue',tc('IssueType'),[tm('Support Tickets'),tm('Unresolved Tickets')],(36,315,600,325))
chart(p,'Mean resolved ticket days by issue',tc('IssueType'),[tm('Average Resolution Days')],(650,315,600,325))
chart(p,'Repeat recorded IDs by pickup city (sample year)',rc('Start_Location'),[rm('Repeat IDs Sample Year')],(1264,315,620,325))
tablev(p,'Select an issue above to inspect associated rides and IDs',[tc('TicketID'),tc('IssueType'),tc('Status'),tc('UserID'),tc('RideID'),tc('Linked Ride User'),tc('Ticket User Check'),tc('Resolution Days')],(36,655,1848,370))
p=newpage('Fare and distance','Fare/km exception is a fixed exploratory upper IQR screen from the supplied snapshot; it is not evidence of fraud. Hover rides for context.')
card(p,'Screening KPIs',[rm('Ride Count'),rm('Average Fare per km'),rm('Fare/km Flags')],(36,140,1848,150))
add(p,'Fare vs distance • individual rides','scatterChart',(36,305,1120,675),{'Category':[rc('RideID')],'X':[rm('Average Distance')],'Y':[rm('Average Fare')],'Series':[rc('Fare/km Exception')],'Tooltips':[rc('Driver Name'),rc('Start_Location'),rm('Average Fare per km')]})
slicer(p,'Screen exceptions',rc('Fare/km Exception'),(1170,305,714,110))
tablev(p,'Ride details',[rc('RideID'),rc('Driver Name'),rc('Start_Location'),rc('Distance_km'),rc('Fare'),rc('Fare per km')],(1170,430,714,550))
p=newpage('Data quality','This page makes the identity and linkage defects visible rather than hiding them. The raw data is preserved.')
card(p,'Quality indicators',[rm('Ride Count'),rm('Unique-Master Ride Count'),tm('Mismatched Ticket Users')],(36,140,1848,150))
chart(p,'Ride references by user key quality',rc('Identity Quality'),[rm('Ride Count')],(36,305,900,370))
chart(p,'Ticket identity comparison',tc('Ticket User Check'),[tm('Support Tickets')],(950,305,934,370))
textbox(p,'Decision','Before customer retention, referral, payment lifecycle or fraud analyses: establish authoritative UserIDs, reconcile link chronology, validate event units and collect request/supply exposure. Do not join directly to duplicate Users rows.',(36,705,1848,200),23)
write(REP/'definition/pages/pages.json',{'$schema':schema('pagesMetadata','1.1.0'),'pageOrder':pages,'activePageName':pages[0]})
# Audit all visual references and overlaps; check model key candidates.
fields={t:set(TYPES[t])|{x[0] for x in CALCS.get(t,[])}|{x[0] for x in MEAS.get(t,[])} for t in TYPES}
seen=0
for p in pages:
    rects=[]
    for f in (REP/'definition/pages'/p/'visuals').glob('*/visual.json'):
        obj=json.loads(f.read_text()); pos=obj['position']; x,y,w,h=[pos[k] for k in ['x','y','width','height']]
        for a,b,c,d,n in rects: assert not (x<a+c and a<x+w and y<b+d and b<y+h), (f,n)
        rects.append((x,y,w,h,f.name))
        for group in obj['visual'].get('query',{}).get('queryState',{}).values():
            for proj in group['projections']:
                node=next(iter(proj['field'].values())); assert node['Property'] in fields[node['Expression']['SourceRef']['Entity']]
        seen+=1
for t in ('Rides','Drivers','Payments','SupportTickets'):
    ids=[x[KEYS[t]] for x in rows(t)]; assert len(ids)==len(set(ids)) and all(ids)
print(f'Generated {len(TYPES)} model tables, {len(relationships)} relationships, {sum(map(len,MEAS.values()))} measures, {sum(map(len,CALCS.values()))} calculated columns, {len(pages)} pages, {seen} visuals. Visual binding and overlap checks passed.')
