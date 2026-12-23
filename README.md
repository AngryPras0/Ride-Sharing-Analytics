# Ride-sharing analytics | End-to-end data analytics portfolio

Excel · SQL (SQLite) · Python · Power BI

**New to data analytics? [Read the 2-minute project summary](PROJECT_SUMMARY.md)** — key findings, a dashboard preview and business recommendations in plain English.

A grain-aware analysis of synthetic rides, drivers, users, payment transactions and support tickets. The project investigates how an operations team could measure service outcomes, fares and payments while handling imperfect customer identity and event quality.

[Start here](START_HERE.md) · [Power BI project](dashboards/PowerBI/RideSharing.pbip) · [Final analysis report](reports/Final_Analytics_Report.pdf) · [Validation evidence](documentation/FINAL_VERIFICATION.md)

## Executive findings

| Metric | Validated historical sample |
|---|---:|
| Recorded rides | 5,200 |
| Completed rides | 4,690 (90.19%) |
| Cancelled rides | 354 |
| Completed base fare | 92,152,074 recorded units |
| Completed fare + tips | 92,383,506.85 recorded units |
| Payment success | 2,109 / 2,200 (95.86%) |
| Unresolved support tickets | 57 / 240 (23.75%) |

- **City comparison:** Delhi leads recorded completed base fare (24,126,092 from 769 completed rides), while Bangalore has the highest completed ride count (824). Fare mix may contribute; this is not profit or causal growth.
- **Customer identity:** 1,295 ride references do not match Users and 2,228 rides reference a duplicated UserID. A naive join can inflate totals.
- **Event integrity:** 1,122 linked payments predate their rides; 239 of 240 ticket user IDs disagree with the linked ride. These prevent confident lifecycle and customer-level attribution.
- **Recommendation:** repair authoritative identifiers, reconcile payment/ticket events and then compare periods, city and service variation with controlled measures.

Data is synthetic practice data, not a statement of real operational performance.

## Power BI

The **Desktop-saved project** has eight pages, seven tables, six active relationships, 36 DAX measures, 12 calculated columns and 62 visual definitions. The model uses a unique recorded UserID bridge to avoid duplicated master rows and retains separate ride, payment and ticket grains. No guessed customer identity or destructive source correction is made.

![Power BI semantic model, diagram reconstructed from saved relationships](dashboards/screenshots/powerbi_model.png)

*Relationship diagram reconstructed from the actual saved model, not a Power BI Desktop screenshot. One-direction filter flow is shown.*

| Report page | Main purpose |
|---|---|
| Executive overview | Completion, recorded fare plus tips, outcomes and filters |
| Ride operations | Fare/km, cancellation, tips, duration, routes and value bands |
| Demand and drivers | Historical activity trends, active drivers and driver ratings |
| Driver revenue and activity | Driver-level recorded revenue, ride counts and rankings |
| Payments and promotions | Transaction failure, successful payment value and promo cohorts |
| Customer and support | Recorded repeat IDs, unresolved issues and ticket details |
| Fare and distance | Ride-grain scatter plot and exploratory fare/km flag |
| Data quality | Recorded ID linkage quality and ticket identity comparison |

Open `dashboards/PowerBI/RideSharing.pbip` in Power BI Desktop; keep its Report and SemanticModel folders together. Default Power Query snapshots are embedded and portable. Optional SourceFolder enables updated CSVs. Use [setup and acceptance](documentation/Power_BI_Setup.md) and [independent KPI targets](reports/powerbi_validation_targets.csv).

The source was saved in Desktop in the supplied latest revision, and all 62 visual definitions, 144 field references, model relationships and five embedded data snapshots passed static checks. Native DAX and visual results have not been independently rerun in this environment; the local acceptance checklist remains the way to confirm them. No native dashboard screenshots were provided, so none are misrepresented.

## Explore the work

- [Interactive offline HTML dashboard](dashboards/Ride_Overview.html) — open locally for ride filters without Power BI.
- [Excel analysis](reports/Excel_Analysis.xlsx) — original native pivot workbook, formulas and conditional formatting; [Q12](reports/Excel_Q12_month_names.csv) and [Q19](reports/Excel_Q19_all_statuses.csv) exact supplementary views.
- [21 SQL questions](sql/business_analysis.sql) and [executed outputs](sql/results/) — SQLite, joins, aggregation, CTEs and window functions; [optional MySQL port](sql/mysql/README.md).
- [Full analysis report](reports/Final_Analytics_Report.pdf), [executive summary](reports/Executive_Summary.pdf), [15 business questions](reports/Business_Questions.md) and [career preparation](career/).
- [Data quality](documentation/Data_Quality_Report.md), [data dictionary](data/data_dictionary.csv), [KPI definitions](documentation/KPI_Definitions.md), [methodology](documentation/Methodology.md) and [requirements traceability](documentation/Requirements_Traceability.md).

### Offline browser dashboard preview

![Ride overview in the standalone HTML dashboard](dashboards/screenshots/overview.jpeg)

*This is the independently available offline HTML dashboard, not the Power BI report.*

## Reproduce and verify

Python 3.12 and the pinned `requirements.txt` were used for the automated checks. From the repository root, with authorized source data:

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python scripts/prepare.py
python scripts/dictionary.py
python scripts/run_sql.py
python scripts/analysis.py
python scripts/business_questions.py
python scripts/build_dashboard.py
python scripts/validate_project.py
python scripts/validate_powerbi.py
python scripts/report.py
```

On macOS/Linux, activate with `source .venv/bin/activate`. These commands regenerate derived data and reports, not the raw workbook or definitive saved Power BI project. To generate an experimental Power BI draft from changed CSVs, run `python scripts/build_powerbi.py`; it writes to an ignored separate folder and never overwrites the Desktop-saved project. The optional Excel builder requires Windows, desktop Excel and PowerShell. See `scripts/build_excel.ps1`.

### Repository structure

```text
data/         Preserved source, cleaned CSVs, dictionary and SQLite
scripts/      Preparation, SQL execution, analysis, visualization and checks
sql/          21 queries/results; optional MySQL adaptation
dashboards/   Desktop-saved PBIP, HTML viewer and clearly labeled previews
reports/      Excel, PDF reports, business insights and validation targets
documentation/Methodology, quality, requirements and verification
career/       Resume and interview guidance
```

## Validation and limitations

Five source tables reconcile row-by-row with typed CSVs. Nine cached Excel KPIs, four pivot parts, 59,216 cached formula cells, SQLite integrity, all 21 query outputs and model snapshot equality were checked. Q05 correctly returns 57 unresolved tickets. SQLite is tested; the MySQL 8 port is supplied but not executed. Native Power BI refresh and DAX results require confirmation on Windows. Data covers January 30 to July 31, 2025; January is incomplete. The model does not establish true customer identities, causal promo effects, profitability or supply/demand imbalances.

See the [final verification log](documentation/FINAL_VERIFICATION.md) and [data use notice](DATA_NOTICE.md).

**Publication:** confirm permission to redistribute the institute's synthetic workbook, project brief and derivative row-level records (including embedded BI snapshots) before making a public repository. Do not commit credentials, caches or machine-local settings. No blanket license for the institute materials is inferred.
