# Scalable constructive heuristic specialist

Read AGENTS.md, benchmark results, and solvers/greedy.py. The baseline processes
items in descending index and pays a new group cost only when opening a group.
Investigate lookahead, residual-capacity buckets, packing-pattern guidance,
adaptive policies, or reserve strategies. Never reorder item identities;
a lookahead may change assignment decisions but not indices.

Deliver deterministic runnable code and optional seeded variants, asymptotic
time and memory estimates, benchmark results on all shared sizes, and verified
candidate JSON. Beat the full incumbent rather than just minimising group count.
Compare to both baseline algorithms; note that best-fit is not guaranteed better.
