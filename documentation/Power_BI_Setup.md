# Power BI Desktop handoff and acceptance checklist

The native editable source is `dashboards/PowerBI/RideSharing.pbip`, accompanied by its `.Report` and `.SemanticModel` folders. Keep those together. The semantic model uses TMSL (`model.bim`); the report uses enhanced PBIR JSON and Microsoft's built-in visual types. It is the latest user-saved Desktop revision, preserved byte-for-byte in the final release (machine-local .pbi files excluded). Earlier PBIX drafts are omitted from this release and remain in the prior uploaded archives. Desktop saved the source; independent native DAX and interaction certification still requires the checks below.

## Setup
1. Extract the archive into a short local Windows path (for example `C:\Projects\RideSharing`).
2. Use the current version of Power BI Desktop. If necessary enable Power BI Project / enhanced report format in File > Options and settings > Options > Preview features, then restart. Open `dashboards/PowerBI/RideSharing.pbip` (or its `RideSharing.Report/definition.pbir`).
3. Choose **Refresh** after opening if prompted. The model has the five cleaned CSVs embedded as compressed snapshots so the default empty SourceFolder parameter does not require local paths. Transform data shows the five typed Power Query loads plus UserKeys and Calendar. If you want to use updated files, set the SourceFolder text parameter to the absolute path of `data/processed` (e.g. `C:\Projects\RideSharing\data\processed`), then close/apply and refresh. No credentials are embedded.
4. If Desktop prompts for a local data source or privacy level, inspect and select an appropriate level for your own CSV files. If Desktop rejects a JSON or DAX expression, send the precise error to the maintainer. Do not call it a working PBIX until the following checks pass.
5. Open Model view. Verify six active, single-direction relationships and correct endpoints below. Verify no direct ambiguous Users-to-Rides join.
6. Verify the eight report pages, especially the scatter tooltip, top-five drivers, route detail, and support ticket interactions. Do not use any unsupported visual as evidence until it renders.
7. File > Save As > Power BI Desktop file (.pbix), if available; save `RideSharing_Final.pbix` locally alongside the source project. Save/export screenshots after you personally verify the report pages. The repository includes a clearly labeled HTML dashboard screenshot and a model relationship diagram, not a native Power BI screenshot.

## Model and relationship design

```text
Calendar (Date)  1 ─── * Rides (RideDate)
Drivers (DriverID) 1 ─ * Rides (DriverID)
UserKeys (UserID) 1 ── * Rides (UserID)
UserKeys (UserID) 1 ── * Users (UserID)
Rides (RideID) 1 ───── * Payments (RideID)
Rides (RideID) 1 ───── * SupportTickets (RideID)
```

Rides is the ride-level fact table; Drivers is a valid driver dimension. Users is a raw profile-row table, not a valid one-row-per-person dimension: the extra UserKeys dimension is a unique union of recorded IDs with master-row counts and identity quality (unmatched, ambiguous, unique master row). No arbitrary master record is selected. Payments and tickets are semi-facts at their distinct grains. Filters travel from dimensions to Rides, then to payment/ticket children. Ticket UserID is not separately related because 239 linked users disagree; the report shows both IDs for investigation. Calendar filters by ride dates, not payment dates or ticket open dates. Payment method on the overview is the ride's recorded method; payment failure is based on transaction method. No reverse filter or multi-table join multiplies rides.

## Acceptance check

Compare all measures against `reports/powerbi_validation_targets.csv`; these are independently calculated expected values, **not a DAX engine execution log**. Useful checks:

| Item | Expected (unfiltered) |
|---|---:|
| Recorded rides | 5,200 |
| Completed rides | 4,690 |
| Completion | 90.19% |
| Completed base fare | 92,152,074 |
| Total Revenue (completed fare + tip) | 92,383,506.85 |
| Average ride fare | 19,678.06 |
| Mean ride fare/km | 22.7456 |
| Mean ride tip/fare | 2.9731% |
| Payment failures | 91 / 2,200 = 4.1364% |
| Successful promotional transactions | 625 |
| Support tickets | 240 |
| Unresolved tickets | 57 |
| Mean valid resolved ticket days | 91.3169 |
| Active sample drivers in trailing 30 days | 248 |
| Repeat recorded IDs (sample year, ≥5 completed) | 564 |
| Current-year repeat IDs / today's active recent drivers | 0 as of 23 Dec 2026 (data ends Jul 2025) |

- Select Delhi on Executive overview: 860 rides; 769 completed; completed base fare 24,126,092. Check the same KPI with vehicle and payment filters, then clear filters.
- On Customer and support, selecting an issue bar should filter the detail table (TicketID, issue/status, ticket UserID, linked RideID, linked ride UserID). If not, use Format > Edit interactions and select Filter on the table.
- Compare payment failure by transaction method with `reports/payment.csv`, support issue resolution with `reports/powerbi_support_validation.csv`, and vehicle efficiency with `reports/powerbi_vehicle_validation.csv`.
- Promo cohort YES = any successful promo payment on that ride; NO = at least one successful payment but no successful promotional one. Expect 585 YES rides and 1,162 NO rides; average tips 50.90 and 50.01. Third group is excluded from mean-comparison measures; no causal or loyalty claims.
- The top-five rating chart dynamically ranks selected drivers by all-status ride mean rating; tie-break is the driver label (ID first), and its tooltip gives ride count and completed fare plus tip. Cross-check `reports/powerbi_top_driver_validation.csv`.
- Fare/km exception uses a fixed IQR upper threshold from the institute snapshot (429 flags). If you replace the source, rerun `scripts/build_powerbi.py` to create a separate draft containing the regenerated threshold/snapshot; do not overwrite the canonical Desktop project without reviewing it. Use scatter detail and filter to inspect, not accuse anyone.
- Demand is recorded ride count by month/weekday, not unmet demand or supply. No hourly granularity exists. January is partial.
- Repeat IDs (not verified unique people) are sample-year or current-year counts; city bars need not sum to platform-wide count because IDs can occur across cities.
- Take screenshots only after all pages render and Desktop values agree. Use the Desktop-saved PBIP revision for acceptance.

## Source and implementation

`scripts/build_powerbi.py` generates an optional, separate ignored PowerBI_Generated draft from the five typed CSVs and never overwrites the authoritative Desktop file. scripts/validate_powerbi.py independently checks the saved source fields, 62 visual positions, relationships and snapshot equality. `scripts/validate_project.py` checks source rows, Excel cache, SQLite totals, model embedded snapshots and calculates expected results.

Microsoft's documentation: https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-dataset and https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-report. Power BI Desktop opens PBIP/PBIR project formats and the Desktop engine is the final authority on refresh and visual compatibility.

Use the optional [MySQL pathway](../sql/mysql/README.md) if the institute specifically requires Workbench-to-Power BI. This was not connected to an actual MySQL server during the audit.

For faster testing, open the DAX Query view and paste `dashboards/PowerBI/Validate_Measures.dax`. Compare the two returned tables with the targets. This query file has not been run in Desktop here.
