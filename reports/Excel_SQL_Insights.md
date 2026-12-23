# Insight checkpoints and cross-tool reconciliation

These are descriptive observations from synthetic data, not operational performance.

## Excel checkpoint (cached workbook values independently compared)

1. 4,690 of 5,200 rides completed (90.19%); 510 did not complete. Inspect recorded outcome mix before any intervention.
2. Completed base fare is 92,152,074 recorded units; including tips, 92,383,506.85. Payments are a different grain and cannot substitute for this figure.
3. Mean rating is 3.01/5, across all statuses. Rating validity rules flag values outside 1–5; the entire sample has numeric ratings in range.
4. 625 of 2,109 successful payments used promotions (29.63%); usage is not a causal effectiveness measure.
5. 947 Users rows are affected by duplicate identifiers; defer customer retention/loyalty findings until resolving identities.
6. All-status vehicle fare pivot ranks Hatchback first at 22,677,731 (not profit). Compare with SQL Q06 mean fare, where a different denominator can legitimately change ranking.

## SQL checkpoint (executed SQLite)
1. Q05 returns 57 unresolved tickets (42 Pending, 15 Escalated), consistent with 183 resolved of 240 in Excel; earlier query incorrectly returned resolved cases.
2. Q17 ranks Delhi first in completed base fare (24,126,092), followed by the cities in its exported results. Compare same pickup-city and Completed definition in the dashboards.
3. Q03 covers all 320 drivers, including those with zero rides if any; master lifetime rides are not sampled activity.
4. Q04 identifies 5 drivers with no completed sampled ride in the trailing 60-day historical window. Do not infer actual inactivity today.
5. Q16 finds 44 drivers with increasing average ride ratings across May, June, July. Unequal exposure and synthetic observations are not proof of improvement.
6. Q20 gives 20 recorded UserIDs with >5 sample ride rows and no successful linked payment. Duplicate identities and payment chronology prevent treating those as verified customer delinquency.

## Reconciliation

Run `scripts/validate_project.py`. Nine Excel cached KPI values matched independent CSV calculations; SQLite completed count, base fare, gross fare and Q05 also matched. SQL/Python city rankings and vehicle averages match. Power BI independent validation targets are listed in `powerbi_validation_targets.csv`, to be confirmed after native Desktop refresh. No native DAX execution is claimed.
