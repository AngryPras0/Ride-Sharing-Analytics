# Start here — Ride-sharing analytics

This release merges the corrected SQL/analytics/reporting workflow with the **latest Power BI project saved by the user in Desktop**. It retains the original workbook and the original native Excel pivots. Superseded PBIX drafts, local Power BI caches/settings and Python caches are excluded from the release; the original uploaded archives have not been altered.

## Explore

1. Read [README](README.md) and the [final report](reports/Final_Analytics_Report.pdf).
2. Open [Excel analysis](reports/Excel_Analysis.xlsx) in Excel.
3. Open [the offline HTML dashboard](dashboards/Ride_Overview.html) in Chrome, or open [the native Power BI project](dashboards/PowerBI/RideSharing.pbip) in Power BI Desktop. Keep the accompanying Report and SemanticModel folders together.
4. Read the [data quality report](documentation/Data_Quality_Report.md), [methodology](documentation/Methodology.md), [project explanation](documentation/Project_Explanation.md) and [career materials](career/) before presenting in an interview.

## Verify

- [Final verification](documentation/FINAL_VERIFICATION.md) and [requirement mapping](documentation/Requirements_Traceability.md) identify passed source/SQL/Excel checks and tool limitations.
- [Desktop acceptance](documentation/Power_BI_Setup.md) explains how to refresh and verify live DAX values; the latest model/report is Desktop-saved and its source passed independent static checks. Native DAX output and interactions were not independently executed in the final merge environment. Run the included DAX validation query in Desktop and optionally export your own screenshots.
- [MySQL Workbench alternative](sql/mysql/README.md) is supplied but has not been run against a MySQL instance.

## GitHub

1. Confirm the institute permits redistribution of the brief, workbook and derived/embedded records. See [data use notice](DATA_NOTICE.md). Keep the repository private until permission is established.
2. Extract the ZIP. Initialize or upload the **contents of the Ride-Sharing-Analytics folder** to your repository; do not upload the ZIP as a single file. All repository paths should be relative to this folder.
3. Keep the PBIP source and both Project subfolders, not generated Power BI caches. The included `.gitignore` excludes these and local Python artifacts.
4. README is the landing page. It includes the semantic model diagram and a correctly labeled offline HTML dashboard preview. Add your own live Power BI screenshots after checking the native report.
5. Customize the resume bullets after personally understanding and testing the analysis. Do not claim production data, operational uplift, live DAX acceptance or MySQL execution that you have not done.

No repository was created or published by the merge. A GitHub Actions validation workflow is included for the portable checks; it has not yet run on GitHub.
