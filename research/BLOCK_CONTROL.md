# Exploratory control · calendar blocks and nodal drift

This analysis was added after the eight restart schedules, the order counts and the source audit. The advantage of 358 over a frozen 405-month template was already known. This plan was written before calculating the block controls. It does not change the original decision rule.

**Question.** If the budget stays at 55 warnings per 405-month block, how much of the loss arises from reusing the same station list? This is a modern mathematical counterfactual. Recomputing the station list changes the model. There is no claim of a historical algorithm or of prior novelty.

Assume perfect mean nodal alignment at each of the same four base lunations. For each positive elapsed month m, compute distance to the nearest passage as the smaller of the two remainders of ±m × 29.53059 days modulo P. Take P = 173.30906 days from the 2025 paper and P = 173.31000 days from Comper's comparison. Use integer units of 0.00001 day, earlier month first in ties. These constants are fixed before scoring. Use no catalog positions or fitted offsets to choose months.

- In each successive non-overlapping block of 405 months, choose the 55 months with the smallest distances. Compare repeating the first selected list with regenerating the list from cumulative elapsed months, always using the original epoch.
- Run both rules with a free endpoint and with month 405 of each block required among the 55. The latter mimics the structural requirement of a terminal station. A forced month can displace the 55th choice.
- Score the identical regional target sets, primary S5, NASA and the 50% area subset in 1151–1500 plus the 1501–1900 NASA stress test. Clip complete blocks to the evaluation window only after ranking. Count all misses and warning costs. Preserve exclusive hits against fixed Dresden 405, fixed 358, fixed 223 and all mixed schedules under retained overlap, with the same 55-station mask.
- Normalize paired results to the smaller of the two distinct warning budgets. A general claim that the regenerated schedules exceed 358 in the main period requires strictly higher raw and budget-adjusted hits for both constants, both endpoint rules, both preferred bases and both primary Earth-rotation curves. Report failures and disagreements even if totals are equal. Do not search for a better period or initial phase.

