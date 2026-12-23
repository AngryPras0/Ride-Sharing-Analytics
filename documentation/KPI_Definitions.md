# KPI definitions

All values below refer to the unfiltered synthetic sample, 30 January to 31 July 2025. January is partial. Values use recorded units; currency and accounting treatment must be confirmed. Filters in the dashboard operate on ride rows only.

| KPI | Formula and grain | Result | Significance and assumptions |
|---|---|---:|---|
| Recorded rides | Count RideID at ride grain | 5,200 | Workload proxy, not demand exposure. |
| Completed rides | Count rides where Status = Completed | 4,690 | Completed recorded trips; status is as supplied. |
| Completion rate | Completed rides / all rides | 90.19% | Service outcome; both numerator and denominator honor the same ride filters. |
| Cancellation rate | Cancelled rides / all rides | 6.81% | 354 cancellations; reason and request exposure are unavailable. |
| No-show rate | No-show rides / all rides | 3.00% | 156 records; not necessarily attributable to a customer or driver. |
| Completed base fare | Sum Fare where Status = Completed | 92,152,074 | Gross recorded base fare, excluding tips; not cash, net revenue or profit. |
| Completed fare plus tip | Sum Fare + Tip where Status = Completed | 92,383,506.85 | Recorded gross amount including tips; do not substitute for base fare. |
| Mean ride rating | Mean Rating across ride rows and all statuses | 3.01 / 5 | Experience proxy; status mix and synthetic values limit inference. |
| Payment success rate | Count successful payments / all payment records | 2,109 / 2,200 = 95.86% | Transaction-grain outcome; cannot infer ride completion or collected cash. |
| Successful promo transactions | Count payments with Status = Success and PromoApplied = YES | 625 | Usage, not incremental lift; promotion assignment is not an experiment. |
| Ticket resolution rate | Count tickets with Status = Resolved / all tickets | 183 / 240 = 76.25% | Ticket-grain outcome; user identity and close-date inconsistencies limit attribution. |
| City completed base fare | Sum completed Fare grouped by Start_Location | Delhi: 24,126,092 | Pickup-city ranking; compare route mix and counts before acting. |

Never sum ride amounts after an unaggregated join to payment, ticket or a duplicated Users table. For a filtered metric, apply the same scope to numerator and denominator. No rate measures causality or profitability.
