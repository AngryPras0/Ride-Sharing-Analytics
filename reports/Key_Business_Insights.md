# Key business insights

All measures describe a synthetic practice sample, not verified platform performance. Fare is a recorded ride value, not profit or cash collected.

## Verified sample findings
- 4690 of 5200 rides completed (90.19%); 354 cancelled and 156 were no-shows.
- Completed fares total 92152074.00; adding tips yields 92383506.85. These are separate from payment amounts.
- Delhi has the largest completed fare total (24126092.00) across 769 completed rides. Pickup city is the grouping key.
- 2109 of 2200 payment transactions are marked successful; 625 are both successful and promotional. Transaction counts are not ride counts.
- Mean ride rating across all statuses is 3.01/5. Ratings on non-completed rides and extreme fares deserve validation before operational use.

## Prioritized actions and hypotheses
1. Resolve UserID collisions and unmatched references before using customer cohorts or loyalty metrics. Establish authoritative IDs and quarantine conflicts, then measure match rate.
2. Reconcile payment and ticket chronology/identity against ride records. Investigate upstream generation or linkage as hypotheses, not proven causes. Track mismatch rates by load.
3. Once reliable data is available, investigate cancellation and low-rating variation by city and vehicle with comparable exposure and time windows. Monitor completion, rating and incident rates; test interventions before claiming effects.

## Validation and limits
SQL and pandas reconcile completed count, completed fare, top-three cities and average fare by vehicle. Different grains and status filters cause legitimate differences. The sample lacks costs, choice exposure, acquisition spend and reliable identities; profit, utilization, causal promotion lift and retention cannot be established. No financial impact is projected.