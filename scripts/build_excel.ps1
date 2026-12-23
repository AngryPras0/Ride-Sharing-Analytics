$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$excel = New-Object -ComObject Excel.Application
$excel.Visible = $false; $excel.DisplayAlerts = $false; $excel.ScreenUpdating = $false
$book = $null
try {
    $book = $excel.Workbooks.Add(-4167)
    $names = @('Rides','Drivers','Users','Payments','SupportTickets')
    $numeric = @('Distance_km','Duration_min','Fare','Tip','Rating','TotalRides','AvgRating','IsActive','Amount')
    $dates = @('RideDate','JoinDate','PaymentDate','OpenDate','CloseDate')
    foreach ($name in $names) {
        if ($name -eq 'Rides') { $w = $book.Worksheets.Item(1) } else { $w = $book.Worksheets.Add([Type]::Missing,$book.Worksheets.Item($book.Worksheets.Count)) }
        $w.Name = $name
        $rows = @(Import-Csv -LiteralPath (Join-Path $root ('data/processed/' + $name + '.csv')))
        $cols = @($rows[0].PSObject.Properties.Name)
        $arr = [object[,]]::new($rows.Count+1,$cols.Count)
        for ($j=0; $j -lt $cols.Count; $j++) { $arr[0,$j] = $cols[$j] }
        for ($i=0; $i -lt $rows.Count; $i++) {
            for ($j=0; $j -lt $cols.Count; $j++) {
                $col=$cols[$j]; $v=$rows[$i].$col
                if ($dates -contains $col -and $v) { $arr[($i+1),$j]=[datetime]::ParseExact($v,'yyyy-MM-dd',[cultureinfo]::InvariantCulture).ToOADate() }
                elseif ($numeric -contains $col -and $v) { $arr[($i+1),$j]=[double]::Parse($v,[cultureinfo]::InvariantCulture) }
                else { $arr[($i+1),$j]=$v }
            }
        }
        $range=$w.Range($w.Cells.Item(1,1),$w.Cells.Item($rows.Count+1,$cols.Count)); $range.Value2=$arr
        foreach ($j in 0..($cols.Count-1)) { if ($dates -contains $cols[$j]) { $w.Columns.Item($j+1).NumberFormat='yyyy-mm-dd' } }
        $w.Rows.Item(1).Font.Bold=$true; $w.Rows.Item(1).Interior.Color=15128749
        $null=$range.AutoFilter(); $null=$range.EntireColumn.AutoFit()
        Write-Output ('Loaded ' + $name + ': ' + $rows.Count)
    }
    $r=$book.Worksheets.Item('Rides'); $u=$book.Worksheets.Item('Users')
    $q=[char]34
    $heads=@('GrossFareTip','FarePerKm','RatingClass','RatingValid','DriverName','RideMonth','RecencyDays','TipFareRatio','VehicleType','RatingBucket')
    for ($j=0; $j -lt $heads.Count; $j++) { $r.Cells.Item(1,14+$j).Value2=$heads[$j] }
    $r.Range('N2:N5201').FormulaR1C1='=RC[-5]+RC[-4]'
    $r.Range('O2:O5201').FormulaR1C1='=IFERROR(RC[-6]/RC[-8],0)'
    $r.Range('P2:P5201').FormulaR1C1=('=IF(RC[-5]<3,{0}Low{0},{0}Other{0})' -f $q)
    $r.Range('Q2:Q5201').FormulaR1C1=('=IF(AND(ISNUMBER(RC[-6]),RC[-6]>=1,RC[-6]<=5),{0}Valid{0},{0}Review{0})' -f $q)
    $r.Range('R2:R5201').FormulaR1C1=('=IFERROR(VLOOKUP(RC[-14],Drivers!R2C1:R321C2,2,FALSE),{0}Unmatched{0})' -f $q)
    $r.Range('S2:S5201').FormulaR1C1=('=TEXT(RC[-17],{0}yyyy-mm{0})' -f $q)
    $r.Range('T2:T5201').FormulaR1C1='=TODAY()-RC[-18]'
    $r.Range('U2:U5201').FormulaR1C1='=IFERROR(RC[-11]/RC[-12],0)'
    $r.Range('V2:V5201').FormulaR1C1=('=IFERROR(VLOOKUP(RC[-18],Drivers!R2C1:R321C5,5,FALSE),{0}Unmatched{0})' -f $q)
    $r.Range('W2:W5201').FormulaR1C1=('=IF(RC[-12]<2,{0}1-2{0},IF(RC[-12]<3,{0}2-3{0},IF(RC[-12]<4,{0}3-4{0},{0}4-5{0})))' -f $q)
    $r.Range('U2:U5201').NumberFormat='0.0' + [char]37
    $uh=@('DuplicateID','FirstName','LastName','CustomerTag','DummyEmail','TenureDays')
    for ($j=0; $j -lt $uh.Count; $j++) { $u.Cells.Item(1,7+$j).Value2=$uh[$j] }
    $u.Range('G2:G1201').FormulaR1C1='=COUNTIF(R2C1:R1201C1,RC[-6])>1'
    $u.Range('H2:H1201').FormulaR1C1=('=LEFT(RC[-6],FIND({0} {0},RC[-6]&{0} {0})-1)' -f $q)
    $u.Range('I2:I1201').FormulaR1C1=('=IFERROR(TRIM(MID(RC[-7],FIND({0} {0},RC[-7])+1,99)),{0}{0})' -f $q)
    $u.Range('J2:J1201').FormulaR1C1='=UPPER(LEFT(RC[-2],3)&MID(RC[-9],2,99))'
    $u.Range('K2:K1201').FormulaR1C1=('=LOWER(RC[-3]&RC[-2]&{0}@riderapp.com{0})' -f $q)
    $u.Range('L2:L1201').FormulaR1C1='=TODAY()-RC[-9]'
    $r.Rows.Item(1).Font.Bold=$true; $u.Rows.Item(1).Font.Bold=$true
    $null=$r.Range('N:W').EntireColumn.AutoFit(); $null=$u.Range('G:L').EntireColumn.AutoFit()
    $s=$book.Worksheets.Add([Type]::Missing,$book.Worksheets.Item($book.Worksheets.Count)); $s.Name='Summary'
    $s.Range('A1').Value2='Ride-sharing analytics | synthetic sample'
    $s.Range('A2').Value2='Ride fare is not cash collected or profit. Recency and tenure use TODAY(). Low rating means below 3 by assumption.'
    $labels=@('Rides','Completed rides','Completion rate','Completed fare','Completed fare + tip','Mean rating all rides','Successful payments','Successful promo payments','Resolved tickets','Duplicated user rows')
    for ($j=0; $j -lt $labels.Count; $j++) { $s.Cells.Item(4+$j,1).Value2=$labels[$j] }
    $s.Range('B4').Formula='=COUNTA(Rides!A2:A5201)'
    $s.Range('B5').Formula=('=COUNTIF(Rides!M2:M5201,{0}Completed{0})' -f $q)
    $s.Range('B6').Formula='=B5/B4'; $s.Range('B6').NumberFormat='0.0' + [char]37
    $s.Range('B7').Formula=('=SUMIF(Rides!M2:M5201,{0}Completed{0},Rides!I2:I5201)' -f $q)
    $s.Range('B8').Formula=('=SUMIF(Rides!M2:M5201,{0}Completed{0},Rides!N2:N5201)' -f $q)
    $s.Range('B9').Formula='=AVERAGE(Rides!K2:K5201)'
    $s.Range('B10').Formula=('=COUNTIF(Payments!G2:G2201,{0}Success{0})' -f $q)
    $s.Range('B11').Formula=('=COUNTIFS(Payments!G2:G2201,{0}Success{0},Payments!F2:F2201,{0}YES{0})' -f $q)
    $s.Range('B12').Formula=('=COUNTIF(SupportTickets!G2:G241,{0}Resolved{0})' -f $q)
    $s.Range('B13').Formula='=COUNTIF(Users!G2:G1201,TRUE)'
    $s.Range('A1:B1').Font.Bold=$true; $s.Range('A1').Font.Size=18; $s.Columns.Item(1).ColumnWidth=44; $s.Columns.Item(2).ColumnWidth=22
    $s.Range('A2').WrapText=$true; $s.Rows.Item(2).RowHeight=40
    $s.Range('D4').Value2='Fare by ride payment method (all statuses)'
    $methods=@('UPI','Credit Card','Cash','Wallet')
    for ($j=0; $j -lt $methods.Count; $j++) { $s.Cells.Item(5+$j,4).Value2=$methods[$j] }
    $s.Range('E5:E8').FormulaR1C1='=SUMIF(Rides!R2C12:R5201C12,RC[-1],Rides!R2C9:R5201C9)'
    $s.Range('D11').Value2='Successful payment amount by promo flag'
    $s.Range('D12').Value2='YES'; $s.Range('D13').Value2='NO'
    $s.Range('E12:E13').FormulaR1C1=('=SUMIFS(Payments!R2C3:R2201C3,Payments!R2C6:R2201C6,RC[-1],Payments!R2C7:R2201C7,{0}Success{0})' -f $q)
    $s.Columns.Item(4).ColumnWidth=38; $s.Columns.Item(5).ColumnWidth=20
    $excel.CalculateFull()
    $fc=$r.Range('K2:K5201').FormatConditions.Add(1,6,3); $fc.Interior.Color=13421823
    $fc=$r.Range('U2:U5201').FormatConditions.Add(1,5,0.2); $fc.Interior.Color=10092543
    $null=$r.Range('I2:I5201').FormatConditions.AddColorScale(3)
    $null=$r.Range('H2:H5201').FormatConditions.AddIconSetCondition()
    $fc=$u.Range('A2:A1201').FormatConditions.Add(2,[Type]::Missing,'=COUNTIF($A$2:$A$1201,A2)>1'); $fc.Interior.Color=13421823
    try {
        $pv=$book.Worksheets.Add([Type]::Missing,$book.Worksheets.Item($book.Worksheets.Count)); $pv.Name='Pivot_Analysis'
        $cache=$book.PivotCaches().Create(1,'Rides!R1C1:R5201C23')
        $p1=$cache.CreatePivotTable($pv.Range('A3'),'VehicleFare'); $p1.PivotFields('VehicleType').Orientation=1; $null=$p1.AddDataField($p1.PivotFields('Fare'),'Sum fare',-4157)
        $p2=$cache.CreatePivotTable($pv.Range('G3'),'CityVehicleTip'); $p2.PivotFields('Start_Location').Orientation=1; $p2.PivotFields('VehicleType').Orientation=1; $null=$p2.AddDataField($p2.PivotFields('Tip'),'Average tip',-4106)
        $p3=$cache.CreatePivotTable($pv.Range('O3'),'DriverCompleted'); $p3.PivotFields('DriverID').Orientation=1; $p3.PivotFields('Status').Orientation=3; $p3.PivotFields('Status').CurrentPage='Completed'; $null=$p3.AddDataField($p3.PivotFields('RideID'),'Completed count',-4112)
        $p4=$cache.CreatePivotTable($pv.Range('A20'),'RatingDistribution'); $p4.PivotFields('RatingBucket').Orientation=1; $null=$p4.AddDataField($p4.PivotFields('RideID'),'Ride count',-4112)
        $pv.Columns.AutoFit() | Out-Null
        Write-Output 'Pivot tables created'
    } catch { Write-Warning ('Pivot creation incomplete: ' + $_.Exception.Message) }
    $excel.CalculateFull()
    if ($s.Range('B4').Value2 -ne 5200 -or $s.Range('B5').Value2 -ne 4690 -or [math]::Abs($s.Range('B7').Value2-92152074) -gt 0.01 -or $s.Range('B11').Value2 -ne 625) { throw 'Excel KPI reconciliation failed' }
    $null=$s.Activate(); $book.SaveAs((Join-Path $root 'reports/Excel_Analysis.xlsx'),51)
    Write-Output 'Saved and reconciled Excel workbook'
} finally {
    if ($book) { $book.Close($false) }; $excel.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($excel)
}
