# Project explanation

**Problem:** create a trustworthy view of ride-sharing activity from a synthetic multi-table workbook while identifying where defects prevent decisions.

**Approach:** preserve the source, profile all populated records, standardize types without deleting suspect values, validate keys and chronology, analyze at explicit grains with pandas and SQLite, reconcile core metrics with Excel, then communicate through a local dashboard and PDF.

**Result:** 4,690 of 5,200 recorded rides are completed; completed base fare is 92,152,074 recorded units. The more important constraint is identity and event integrity: duplicate and unmatched UserIDs, mismatched ticket users and payments preceding rides. These block reliable cohort, retention and lifecycle analysis.

**Action:** establish authoritative keys and reconcile events first. Investigate city mix and service variation after repair, using comparable periods and controlled tests. Do not infer causal impact, profit, fraud or employee merit from synthetic data.

**Artifacts:** Excel workbook, cleaned CSVs, SQLite and 21 question-led SQL outputs, quality and analytical reports, offline HTML dashboard, and a native Power BI Project. The main KPIs reconcile across the raw/clean data, Excel cached cells, SQLite and pandas. The latest Power BI project has been saved in Desktop; independently confirm live refresh, DAX and visual interactions against the targets. MySQL is an optional unexecuted dialect port.

## How to explain the model

A ride has one RideID and one driver. Payments can contain multiple attempts for a ride, and tickets can contain multiple issues for a ride. If we join all child rows directly, a ride with two payments and three tickets could become six rows, multiplying the fare. Instead, Power BI uses one-direction relationships to filter child tables and measures each distinct grain. A unique UserKeys table preserves all recorded IDs and labels whether they have zero, one or multiple profile rows. It avoids falsely attributing duplicated profiles to rides.

Calendar filters ride date; drivers filter rides by profile city or vehicle. Rides filter payment and ticket records through RideID, without allowing those child tables to multiply the ride fact. Ticket identity mismatch remains visible rather than silently assigning the wrong person.

## How key calculations work

- Completion rate = 4,690 / 5,200 = 90.19%. The denominator includes all recorded statuses. Report selections change both numerator and denominator.
- Total Revenue (gross recorded fare plus tip) = SUMX on completed rides; base fare alone is 92,152,074 while gross is 92,383,506.85. These are not profit or settled cash.
- Mean fare/km = average of individual Fare/Distance ratios. This differs from total fare divided by total distance; explain which metric is used.
- Payment failures = 91/2,200 (4.14%) using payment transaction status, not Rides status. A ride-payment method is distinct from the payment transaction method.
- Support resolution averages only tickets marked Resolved with valid chronological close/open dates. Unresolved tickets with a close date are not treated as resolved.
- Promo cohort uses any successful promo per ride (585 YES and 1,162 NO); this avoids counting a ride twice when multiple transactions occur. It cannot establish a causal effect or user loyalty.
- DAX active-driver historical window ends on the latest sample date (July 31 2025) and counts 248 active profile drivers with at least one completed ride in the trailing 30 days. Actual current-date measure is 0 on Dec 23 2026 because no later data was supplied.
- Repeat sample-year IDs count 564 with at least five completed rides; IDs are not verified persons, and city segment counts can overlap.

## SQL ideas you should understand

Q05 filters tickets where status is not Resolved, uses LEFT JOIN for ride detail and an aggregated user-name lookup that explicitly flags ambiguous names. Q11 uses RANK OVER(PARTITION BY City ORDER BY completed DESC) to rank drivers in their home city. Q12 uses SUM OVER(PARTITION BY UserID ORDER BY RideDate, RideID ROWS UNBOUNDED PRECEDING) to compute cumulative completed fare. Q16 uses monthly CTEs and LAG to compare three consecutive observed months. Q20 uses NOT EXISTS to identify recorded IDs without successful linked payments.

## What to learn next

Open each report page in Desktop and follow the acceptance checklist. Test a known city (Delhi), a vehicle and a payment method. Explain why the denominator changes. Trace a payment and ticket to one ride without multiplying fares. Run Q05 and a window-function query from scratch. Learn the differences between sample-window and calendar-date KPIs before describing this on a CV.

The priority recommendations are source identity repair, event reconciliation, and only then careful comparable-period investigations. Do not infer fraud, true demand/supply, profit, causal promotion lift or dependable retention from these records. See the complete report and audit for verified outputs and remaining tool limitations.
