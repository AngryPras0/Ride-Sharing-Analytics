# Methodology and validation

## Decision and analytical unit

The project asks how a fictional ride-sharing operator might monitor completion, fares, service, payments and support. The evidence is a synthetic workbook, not an operational system. A ride, payment and ticket are different grains. Context is observational: neither causes nor future impact are established.

## Pipeline

1. Profile every populated sheet and column with the standard-library XLSX reader in `profile.py`; preserve the source in `data/raw`.
2. `prepare.py` excludes only fully empty physical rows, trims text, parses numeric fields and converts Excel serial dates to ISO dates. It writes five CSV tables and SQLite tables, then derives month, weekday, fare per kilometre and fare per minute in `RideFeatures.csv`. Positive denominators are required for unit measures. No populated duplicate or extreme record is deleted.
3. Profile nulls, duplicate keys, category values, ranges, IQR fences and relationships. The quality report retains before-and-after counts and unresolved anomalies. Empty formatted rows are not business records; the exclusion changes physical row counts but not populated rows.
4. `analysis.py` computes descriptive statistics, correlations, monthly and city aggregates, payment mix, status and ticket breakdowns. SQL in `business_analysis.sql` answers 21 specified questions using SQLite; `run_sql.py` exports separate results. SQL comments specify filters and assumptions.
5. The Excel COM builder imports typed data and creates derived formulas, conditional formats and four pivots. The HTML dashboard embeds ride-grain data and filters it locally. `report.py` assembles a fixed-layout PDF from verified aggregates and a screenshot.

## Join safety

DriverID is unique in Drivers and all ride driver references match. RideID is unique in Rides and payment and ticket RideIDs match. Payments and tickets can have multiple rows per ride: aggregate them first for ride-level measures. UserID is not unique in Users: 349 IDs affect 947 rows; 1,295 ride references are unmatched and 2,228 rides reference a duplicated ID. Do not join Users directly to rides for sums or claim unique customers. SQL uses ID-grain aggregation where needed and flags ambiguity rather than inventing identity. Ticket user disagreements and payment chronology remain unresolved.

## Definitions and validation

The unfiltered baseline uses all 5,200 ride records. Completed count and base fare use Status = Completed; base fare excludes tips. Mean rating uses all ride statuses. Payment success and promo measures use transaction grain; ticket resolution uses ticket grain. See `KPI_Definitions.md` for denominators. January 2025 contains only 30-31 January; compare full months separately.

- Excel formulas, SQLite and pandas reconcile 4,690 completed rides and 92,152,074 completed base fare; 5,200 total rides and 625 successful promo payments were also checked in Excel.
- SQL and pandas reconcile the top three pickup cities by completed base fare and vehicle mean fares within numerical tolerance.
- The dashboard was opened locally and checked with Delhi selected: 860 rides, 769 completed and 24,126,092 completed base fare, matching the city table. All-city state was restored for the screenshot.
- Data-quality checks use uniqueness, anti-joins and chronology comparisons. IQR fences are a screening device, not proof of validity. Synthetic extremes remain in the results.

## Coverage and limitations

SQLite is the executed relational engine; the MySQL 8 adaptation is provided but not executed. Q05 has been corrected to return unresolved tickets. The revised Power BI Project is latest Desktop-saved native source (PBIP/PBIR/TMSL), generated from the cleaned CSVs with eight pages, six single-direction relationships, 36 DAX measures and 12 calculated columns. UserKeys enables grain-safe modeling without pretending duplicated Users are distinct real persons. Static binding/overlap checks and embedded snapshot equality passed. Native Power BI Desktop loading, refresh and DAX/interaction checks are outstanding; expected values are independently verified, not runtime outputs. The superseded PBIX files remain in the prior uploads, not in the release. Excel cached values and four pivot parts were audited; supplemental Q12 and Q19 CSVs clarify alternate workbook approaches, and no Excel recalculation was executed in this environment. No notebooks were created. Data lacks cost, demand exposure, causal experiment and reliable customer identity, so recommendations must remain hypotheses or control actions. See Completion_Audit.md and Power_BI_Setup.md.
