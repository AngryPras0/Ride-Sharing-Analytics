# Interview preparation

## 60-second explanation

This portfolio examines a synthetic multi-city ride-sharing workbook to build a reliable operational view. I profiled five tables, preserved the raw workbook, produced typed CSVs and a SQLite database, and used SQL, pandas and Excel to analyze it. An offline dashboard and PDF communicate the results. The central constraint was data integrity: UserID was not unique, 1,295 ride references were unmatched and 2,228 pointed to duplicated IDs. I reconciled completed counts and base fare across Excel, SQLite and pandas, then prioritized identity and event reconciliation before customer-level conclusions.

## Questions and answers

**Business problem?** Operations, finance and support need comparable completion, fare, service and payment views. First determine whether the data supports them.

**Hardest technical issue?** A direct join to non-unique Users multiplies ride rows and sums. I measured duplicates and unmatched references, kept source rows and used ID-grain aggregation instead of selecting an arbitrary person.

**How was fare defined?** SUM(Fare) on completed rides, excluding tips: 92,152,074 recorded units. Fare plus tip is 92,383,506.85. Neither is verified cash, net revenue or profit; payments have a separate transaction grain.

**How did you validate?** The completed count and base fare matched in Excel, SQLite and pandas. SQL and pandas also reconciled top-three city fares and vehicle mean fares. With Delhi selected, the dashboard showed 860 rides, 769 completed and 24,126,092 base fare, matching the city table.

**What quality issues matter?** 349 duplicated IDs affect 947 user rows; 1,122 matched payments predate rides; 239 of 240 ticket users disagree with the linked ride user. I did not silently repair them or call them real-world rates.

**Why retain extreme trips?** IQR fences screen distributions but do not establish plausibility. Without an authoritative correction, retain the records and disclose the ranges and limitations.

**What next?** Obtain authoritative keys and time-stamped lifecycle events, add uniqueness and referential checks, validate units and coverage, then compare complete periods and test interventions with defined outcomes.

**Did promotions cause higher tips or loyalty?** No. Promo comparisons are observational; payment chronology is suspect and user identity unreliable. A randomized or carefully designed comparison is needed.

**Tool limitations?** SQLite replaced MySQL; the latest Desktop-saved Power BI project has a seven-table model and eight pages; independent live DAX/visual validation remains pending. Excel covers a subset of the requested exercises. The dashboard is local HTML and the sample is synthetic.

Be prepared to explain join fanout, ratio of sums versus mean of ratios, distinct denominators, partial-month comparability and why a flag is not proof of fraud or personal performance.

## Additional project-specific questions

**10. Why use a unique UserKeys table?** It lets rides and user rows connect through a unique recorded-ID dimension even though the master profile table duplicates keys. It does not establish who a real person is.

**11. What is fact grain?** One row represents one ride; payment and ticket tables have their own separate grains, while Drivers has one row per driver.

**12. Why use one-direction filters?** Filters flow from dimensions to rides and child facts, limiting ambiguous paths and accidental fanout.

**13. Why no ticket-to-user direct relationship?** 239 of 240 ticket users mismatch linked ride users. Show both IDs and validate upstream.

**14. How do you calculate payment failure?** 91 failed payment transactions / 2,200 transactions (4.14%). A ride can have multiple payments.

**15. What is the difference between average fare/km and aggregate fare/km?** Average of per-ride ratios weights each trip equally; aggregate fare / distance weights longer trips more.

**16. What threshold defines ride value?** High >500; Medium 200–500 inclusive; Low <200. This is defined by the institute, not learned from data.

**17. How do you measure average tip percent?** Average of Tip/Fare per positive-fare ride; approximately 2.97% unfiltered.

**18. Why two active-driver measures?** The dataset ends July 2025; using TODAY gives zero in December 2026, so historical sample-end trailing 30 days provides 248 alongside the literal current-date KPI.

**19. How is repeat activity defined?** At least five completed ride rows in the relevant year for a recorded ID. 564 sample-year IDs, not verified people.

**20. How were Q05 results corrected?** The previous query filtered Resolved; the institute requests not Resolved, so the corrected predicate returns 57 (42 Pending, 15 Escalated).

**21. How does Q11 rank drivers?** RANK partitions counts by driver home city and sorts completed ride counts descending, preserving ties.

**22. Why a tie-breaker in cumulative fare?** Ride dates have no unique time ordering. RideID provides deterministic ordering for same-day rows without pretending it is true chronology.

**23. What does Q16 do?** Aggregate monthly rating per driver; use LAG to compare three consecutive months. It finds 44 but does not establish genuine sustained performance improvement.

**24. Why are promos summarized at ride grain?** 585 YES, 1,162 NO successful-payment rides; collapsing attempts avoids double-counting rides. Different payment success and promo definitions can produce different counts.

**25. How do you define valid resolution time?** Marked Resolved, valid open and close dates, nonnegative duration. Average is about 91.32 days; not a production SLA.

**26. Is low recorded activity evidence of underutilization?** No; no availability or request exposure data is present. Historical ride sample activity is not utilization.

**27. What is the dashboard validation method?** Compare the unfiltered and Delhi slice to independent source-derived targets, then verify filter interactions, model endpoints, and DAX formulas in Desktop.

**28. What tools were actually executed?** Python/pandas, SQLite and the HTML generator during the audit; Excel cached results inspected. Power BI native project source was saved in Desktop and still needs independent local KPI acceptance; the MySQL port is not executed.

**29. What are reproducibility requirements?** Source CSV derivation, relative scripts, pinned dependencies, model source, independent validation CSVs and exact instructions. Do not commit credentials or unauthorized data.

## 30-second introduction

This synthetic ride-sharing project turns five operational datasets into cleaned, validated tables, Excel pivots, SQL answers and a reporting layer. The most important learning was discovering a serious customer-key ambiguity that would inflate revenue in a naive join. I used separate grains and independent cross-tool checks to establish reliable descriptive KPIs and data quality priorities.

## Two-minute explanation

Start with the operational questions, profile the five tables, explain preserved duplicate IDs and extreme values, then describe the Excel validation and the SQLite joins/CTEs/windows. Walk through completion rate, gross versus base fare, payment failures and ticket mismatch. Explain the UserKeys bridge and single-direction Power BI design; clearly state which components you personally tested. End with three recommendations: authoritative IDs, reconcile events, and investigate comparable-period variation.

## Five-minute technical walkthrough

1. Show raw and processed files and explain typing/blank-row handling.
2. Open data quality report and demonstrate key-cardinality checks.
3. Open Excel Summary and pivot analysis; reconcile 4,690 rides and 92,152,074 completed base fare.
4. Run corrected Q05 and explain Q11/Q12 window functions.
5. Review the model and DAX measures; if Desktop acceptance has passed, demonstrate slicers, driver ranking and ticket detail.
6. Explain why no causal, profit, true hourly demand or verified retention claims are made.
