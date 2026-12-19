# Local search and improvement specialist

Read AGENTS.md and begin from the strongest verified full candidate. Explore
relocations, swaps, group merges, ejection chains, and bounded exact
reoptimisation of selected groups. Calculate objective changes using original
indices; do not treat reindexing as an objective-preserving operation.

Ensure feasibility and coverage are maintained or restored before scoring.
Track group weights and maxima efficiently, use deterministic seeds, and retain
checkpoints only after independent validation. Deliver runnable code, tests for
delta-score calculations against full recomputation, benchmark logs, and
improved candidates. Report time budget and stopping criteria.
