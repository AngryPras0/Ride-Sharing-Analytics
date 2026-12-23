# Resumption and final release audit — 23 December 2026

## What the uploaded project already contained
- Raw workbook byte-for-byte identical to the independently supplied workbook.
- All five populated tables, cleaned CSVs, data dictionary, SQLite database, scripts, 21 query outputs, Excel workbook with four native pivot tables and conditional formatting; HTML dashboard, screenshot, PDF reports, 15 business-question analysis and CV documentation.
- Three PBIX files. The latest **Ride_Analytics_Model.pbix** contains six diagram nodes (RideFeatures, Drivers, Payments, SupportTickets, Users, UserKeys), a three-page report, and overlapping duplicate Operations visuals. Its relationships, DAX internals and refresh were not verified in Desktop. Existing README described an earlier single-table prototype.

## Changes and checks performed
- Corrected SQLite Q05: institute asks for status not Resolved; earlier SQL selected Resolved. The new query returns 57 instead of 183. No source data changed.
- Executed the preparation, dictionary, all 21 SQLite queries, analysis, business-question analysis and HTML generator on this environment (Python 3.12). Pinned tested dependency versions. Reconciled all source rows and typed columns against the workbook, nine cached Excel KPIs, and the SQLite main totals. No populated source rows lost.
- Verified workbook ZIP integrity and four pivot XML parts, 59,216 cached formula cells and zero cached formula errors. This is a static audit, not a new Excel Desktop recalculation.
- Added supplemental Q12 month-name results and Q19 all-status versus successful-payment comparison as CSVs; original Excel uses year-month and successful-only amounts. The workbook retains the original native pivots. Q10 tags follow the requested example but cannot be unique identities with repeated IDs and names.
- Generated a separate native PBIP/PBIR/TMSL Power BI project (subsequently saved by the user in Desktop) with seven tables, six directional relationships, 36 DAX measures, 12 calculated columns and eight report pages / 62 visual definitions. Inspected references and canvas boundaries/overlap; confirmed five embedded CSV snapshots are byte-identical to the regenerated processed datasets. Added independently computed validation targets (not executed DAX results).
- Added a MySQL 8-compatible schema/query port and instructions. SQLite is the executed relational workflow; MySQL was not executed.
- Organized handoff/learning material and updated repository documentation. Original PBIX files were preserved in earlier archives, not edited; superseded drafts are omitted from the final release. Institute brief copied for the private submission only.

## Scope remaining
1. **Power BI Desktop:** The latest Desktop-saved PBIP was merged byte-for-byte (excluding machine-local files). Source structure and embedded data passed. Independently verifying native DAX and interactions still requires Windows Desktop. Save As PBIX is optional; PBIP is the repository source.
2. **MySQL Workbench:** Run the optional port and real connection if institute explicitly requires it.
3. **Excel:** Original workbook has the 24 locations, but Q12/Q19 use alternate granularity/filter and supplemental CSVs provide the exact requested comparisons. Q10 user identity cannot be guaranteed; a row-suffix would not establish a unique customer. Do not claim every cell independently recalculated here.
4. **Business scenarios:** Hourly demand vs driver supply, true profitability, reliable customer loyalty and referral effects cannot be measured from the synthetic fields. Do not manufacture them.
5. **GitHub:** Confirm dataset/brief redistribution rights before publishing. Independently inspect the new PBIP in Desktop before adding it to a CV. No remote repository was created or published.

The source data is synthetic. All recommendations are data quality actions or descriptive hypotheses, not proven operational improvements.

## Final release merge

The latest Desktop-saved model and report supersede the previous drafts. The incoming archive had reintroduced the incorrect Q05 and stale documentation. The corrected workflow was restored and all 21 queries rerun. The native source was checked for references, relationships, 62 in-bounds/non-overlapping visuals and exact embedded CSV equality. Machine-local .pbi files, Python caches and prior PBIX drafts were excluded. README, PDF report, data notice and verification log were updated. See [final verification](FINAL_VERIFICATION.md) for evidence.
