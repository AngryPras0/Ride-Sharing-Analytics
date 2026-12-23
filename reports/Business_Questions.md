# Business questions | evidence and boundaries

Synthetic sample only. Results are descriptive, not personnel decisions, fraud findings, causal effects or profit. See definitions and quality report before interpreting.

## 1. Driver cohort

Ranked 320 drivers with rides using equal-weight percentile ranks of completed ride count, mean ride rating and inverse cancellation rate. Top 5% of 320 is 16; the ID-level cohort is in top_driver_cohort.csv. Unequal exposure, trip mix and synthetic records prevent interpreting this score as merit. Review route mix and uncertainty; do not automate personnel decisions.

## 2. Short-distance duration

For distance at most 5 km and at least five rides per ordered city pair, Bangalore to Bangalore has the highest mean recorded duration: 22.9 minutes across 18 records. This screening threshold is not a traffic diagnosis. Validate routes, distance and timestamps before investigating causes.

## 3. Promotions and tipping

Among rides with a successful linked payment, 585 have any successful promo payment and 1162 have none; their mean tips are 50.90 and 50.01, respectively. Multiple payments are reduced to any promo per ride. Broken user keys prevent loyalty attribution, and selection bias prevents a causal claim. Test promotions with randomized assignment after reconciliation.

## 4. Recently joined drivers

32 driver records joined in May-July; 150 sampled rides are dated on or after their join date through July. Rides per available day and comparable exposure were not established. Compare like-for-like cohorts with verified availability before explaining differences.

## 5. Ride frequency decline

291 recorded UserIDs with at least one May ride have fewer July rides. This is an endpoint comparison, not a significant three-month trend or a count of customers: IDs are duplicated or unmatched, and zero July observations may reflect the sample. Resolve identity and compare complete cohorts before analyzing traits or complaints.

## 6. Payment failures

Wallet has the highest recorded transaction failure rate: 27 / 567 = 4.76%. Support issues have a separate grain and linking defects; this does not establish a gateway cause or justify changing partners. Reconcile attempts, errors and refunds by verified transaction first.

## 7. Cancellation anomalies

Among drivers with at least one cancellation, 6 exceed an illustrative 1.5-IQR upper fence of 3.50 cancelled rides. Exposure is not normalized. This is neither fraud evidence nor a basis for individual action; inspect data quality and rates with volumes first. Repeated promo behavior requires reliable identities.

## 8. Demand versus supply

Not measurable: RideDate has no hour and the data has neither request demand nor driver availability. Obtain time-stamped requests, acceptance and supply intervals before proposing incentives or pricing changes.

## 9. City growth opportunities

Delhi leads completed base fare at 24,126,092; SQL Q10 gives ticket counts by linked pickup city. Revenue per customer and complaint attribution are unreliable because UserIDs and ticket linkage are inconsistent. Do not allocate acquisition budgets using this sample alone.

## 10. Frequent riders

In July, 0 of 531 observed UserIDs have more than five ride rows (0.00%). These are IDs, not verified people; segmentation by referral or support would compound identity and linkage errors. Repair keys first.

## 11. Vehicle economics and satisfaction

Bike has the highest mean ride-level Fare / Distance_km among positive-distance rides: 22.87, with mean rating 3.07 over 1000 rides. See vehicle_unit_metrics.csv for all groups. This is not profit; costs, route mix and causal satisfaction drivers are missing.

## 12. Issue resolution

Other has the highest unresolved share: 20 / 64 = 31.25%. See issue_resolution.csv for all categories and counts. Status is not necessarily escalation; unreliable ticket-user links prevent customer-segment attribution. Validate case history before process intervention.

## 13. Driver duration

SQL Q08 reports average distance and duration by driver, but does not control for route, time, traffic or distance. No individual is established as consistently slow. Compare matched routes and reliable timestamps before drawing conclusions.

## 14. Active drivers with low sample activity

272 of 272 active driver records have fewer than ten July ride rows. This is observed sample activity, not total work or availability. Verify coverage, leave and schedule before any support discussion; do not infer a reason or automate removal.

## 15. Referral performance

Referral status is stored on user rows, but duplicated and unmatched keys block reliable customer-level joins. No loyalty, revenue or referral effect is established. Repair identities and compare appropriately exposed cohorts or randomized offers before changing bonuses.
