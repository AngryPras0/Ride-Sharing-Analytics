# Final release verification

**Date:** 23 December 2026  
**Release status:** reproducible portable analysis and checked native Power BI source; independent Windows Desktop runtime and live MySQL verification are distinct remaining limitations.

## Inputs and preservation

- Uploaded institute source workbook matches the release raw workbook byte-for-byte.
- The native Excel workbook is byte-for-byte unchanged from the user's latest archive; native pivots and formatting are retained.
- All 83 non-machine-local Power BI source files are byte-for-byte identical to the latest Desktop-saved project in the user's archive. This includes the report JSON, semantic model, resources, project linkage and diagram layout. `.pbi` machine-local files were intentionally removed.
- The original uploaded ZIPs were not modified. The three superseded PBIX drafts are omitted, not presented as final work.

## Executed checks

| Check | Result | Evidence |
|---|---|---|
| Raw source vs typed CSV, all populated columns | PASS; 5 tables, 9,160 rows | Validation_Run.txt |
| Preparation, dictionary generation, descriptive analysis and business questions | PASS; executed with original workbook | scripts/ |
| SQLite integrity and row counts | PASS | Validation_Run.txt |
| SQL query execution | PASS; 21/21 queries, 21/21 output CSV SHA-256 fingerprints unchanged on rerun | sql/results/ |
| Corrected Q05 | PASS; 57 unresolved tickets (42 Pending, 15 Escalated) | sql/results/q05.csv |
| Excel cache | PASS; 9 summary KPIs reconcile, 4 native pivot XML parts, 59,216 cached formula cells and zero cached formula errors | Validation_Run.txt |
| Power BI project linkage and model | PASS (static); 7 tables, 6 active single-direction relationships, 36 measures and 12 calculated columns | reports/powerbi_structure_validation.json |
| Power BI report definitions | PASS (static); 8 pages, 62 visuals, 144 field references valid; no visual overlap or out-of-canvas rectangles | reports/powerbi_structure_validation.json |
| Embedded Power Query data | PASS; all 5 compressed CSV snapshots decoded byte-for-byte to processed data | reports/powerbi_structure_validation.json |
| Source and workbook archive integrity | PASS; raw XLSX, Excel XLSX and institute DOCX ZIP tests | source files |
| Offline HTML dashboard, optional separate Power BI generator and PDF generation | PASS; regenerated, separate draft did not mutate authoritative Desktop source | scripts/ |
| GitHub cleanup | PASS; no superseded PBIX, .pbi cache or local settings, Python caches, or obvious credential fields in BI JSON; repository uses relative links | .gitignore |
| Native Desktop DAX execution and visual behavior | NOT independently run here; latest supplied source was saved in Desktop | Power_BI_Setup.md, reports/powerbi_validation_targets.csv |
| MySQL server execution | NOT executed; tested engine is SQLite | sql/mysql/README.md |
| GitHub automated workflow | Included; remote run not executed | .github/workflows/validate.yml |

The exact Excel Q12 month-name and Q19 all-status payment summaries are provided as supplemental CSVs to preserve the native pivot workbook. Duplicate UserIDs cannot identify unique actual customers. Business questions unsupported by data are explicitly bounded rather than answered with fabricated metrics.

## Known source-data constraints

- 349 duplicate recorded UserIDs, 1,295 unmatched ride user references, and 2,228 rides pointing to duplicated IDs.
- 1,122 payments date before their linked ride, and 239 tickets have a different linked ride user.
- Synthetic, historical records do not support causal claims, profit estimates, hourly supply/demand or real customer retention.

## Recheck locally

Execute the reproducibility steps in README. Open `dashboards/PowerBI/RideSharing.pbip` and run the supplied `Validate_Measures.dax` in the DAX Query view, then compare the independent target CSVs. Ensure slicers and visual interactions work before claiming native execution. Power BI Git source does not require a binary PBIX in the repository.

This release is arranged for GitHub import; no remote publication was performed. Confirm redistribution permission for institute-owned source materials and derivative records before making a repository public. See DATA_NOTICE.md.
