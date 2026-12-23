# Institute requirements traceability

See [Completion Audit](Completion_Audit.md) for validation boundaries. The source brief contains 24 Excel, 21 SQL, 22 Power BI and 15 business-analysis problems.

## Excel (existing native workbook, cached values audited)

| Item | Workbook or supplementary evidence |
|---|---|
| 1 Ride fare + tip | Rides N |
| 2 Fare per km | Rides O |
| 3 Rating class | Rides P (low means below 3) |
| 4 Fare by ride payment method | Summary D4:E8, all statuses |
| 5 Rating validation | Rides Q |
| 6 Driver lookup | Rides R |
| 7 Duplicate user IDs | Users G |
| 8 Successful promo count | Summary B11 |
| 9 Name split | Users H:I |
| 10 Customer tag | Users J; example format, may collide due to source duplicates |
| 11 Dummy email | Users K; analysis only |
| 12 Ride month | Rides S (year-month); reports/Excel_Q12_month_names.csv gives month names |
| 13 Ride recency | Rides T; TODAY() |
| 14 Customer tenure | Users L; TODAY() |
| 15 Vehicle fare pivot | Pivot_Analysis A3 |
| 16 City and vehicle tip pivot | Pivot_Analysis G3 |
| 17 Completed rides by driver | Pivot_Analysis O3 |
| 18 Rating distribution | Pivot_Analysis A20 |
| 19 Promo payment amounts | Summary D11:E13 success-only; reports/Excel_Q19_all_statuses.csv contains all and successful amounts |
| 20 Low rating format | Rides K conditional format |
| 21 Fare color scale | Rides I conditional format |
| 22 Duration icons | Rides H conditional format |
| 23 Duplicate ID format | Users A conditional format |
| 24 Tip over 20% format | Rides U conditional format |

Five Excel and five SQL findings: [Excel_SQL_Insights.md](../reports/Excel_SQL_Insights.md). All 21 SQLite query files execute; Q05 corrected to unresolved, 57 output rows. Optional unexecuted MySQL port: `sql/mysql`.

## Power BI (latest Desktop-saved PBIP; independent live KPI checks pending)

All rows below identify implementation verified in the latest Desktop-saved source, **not independently verified live Desktop behavior**.

| # | Requirement | Implemented source |
|---:|---|---|
| 1 | Relationships | 6 one-direction relationships; children many-to-one, unique user-key bridge |
| 2 | Power Query typing | Five typed CSV queries; supplied clean snapshot or SourceFolder override; original integrity issues retained |
| 3 | Data model | Rides fact, valid Drivers dim, UserKeys dim and raw Users, Payments and Tickets semi-facts, Calendar |
| 4 | Fare/km | Calculated column Fare per km |
| 5 | Fare value | Calculated column Ride Value; exact boundaries |
| 6 | Long rides | Calculated column Long Ride; >60 minutes |
| 7 | Average tip percentage | DAX average ride-level Tip/Fare, positive fare; Operations |
| 8 | Completion rate | DAX Completed Rides / Ride Count; Executive |
| 9 | Payment failure rate | DAX Failed Payments / Payment Transactions; Payments |
| 10 | Driver revenue | DAX Total Revenue = completed Fare+Tip; driver-detail table |
| 11 | Interactive slicers | Executive city, vehicle and ride payment method; avg fare, completion, gross revenue |
| 12 | Active 30-day drivers | Today and latest sample date measures; Demand and drivers |
| 13 | Route analysis | Operations table, start and end with Ride Count |
| 14 | Support issues and detail | Customer and support issue chart with ticket/ride/linked IDs detail; verify interaction locally |
| 15 | Top 5 drivers | Dynamic top-five observed ratings, ID/name/city/vehicle in axis, ride count tooltip |
| 16 | Vehicle fare/km | Operations comparison; average of ride-level ratios |
| 17 | Demand patterns | Month and weekday ride counts; no hourly/supply fields |
| 18 | City cancellations | Operations cancellation rate by pickup city |
| 19 | Repeat users | ≥5 completed rides per recorded ID, current-year and sample-year measures; identity warning |
| 20 | Distance vs fare | Ride-grain scatter definition; named driver/city tooltips plus exception screening |
| 21 | Resolution time | Average days on resolved valid tickets by issue |
| 22 | Promo impact | Success-payment ride cohort comparison of mean fare and mean tip; no fanout or causality |

## Final report and business concerns

All 15 business questions have written evidence or explicit unavailable-data explanations in [Business_Questions.md](../reports/Business_Questions.md). Some are bounded rather than fully answerable: demand vs availability lacks supply/time, customer IDs are ambiguous, profitability lacks cost, and fraud is not established. The PDF and executive summary communicate evidence and recommendations. Native Desktop and real MySQL acceptance remain pending.
