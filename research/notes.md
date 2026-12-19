# Research starting points

- Descending-index processing makes each group's maximum fixed at opening.
  Adding a lower index changes only capacity, not objective.
- There are ten distinct item weights in the supplied data; residual capacity
  has just 101 integer levels. This motivates compressed search and patterns,
  but the complete residual-count state may still be large.
- First-fit and best-fit are greedy feasible constructions, not exact algorithms.
  Choosing the tightest residual may worsen future opening times.
- Minimising the number of groups alone is not the stated objective.
- Subset DP is an exact reference on very small instances, not a full solver.
  Full objective values exceed 32-bit signed integer range.
- Research priorities: strengthen suffix bounds, study pattern/residual
  compression, improve the incumbent with bounded neighbourhood optimisation,
  then attempt a certificate when the upper and lower bounds are close.

Log hypotheses, evidence, counterexamples, commands and results here or in
agent-owned subdirectories. The provided repository is a starting point, not
a record of an already-executed multi-agent research campaign.
