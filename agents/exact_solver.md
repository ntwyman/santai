# Exact optimisation specialist

Read AGENTS.md and inspect solvers/exact_small.py. Explore exact state compression
by residual-capacity counts, subset DP, packing patterns, integer/constraint
programming, or decomposition with rigorous bounds. Do not formulate a dense
300,000-by-300,000 model. The order of items may not be discarded.

Deliver a formulation with proof of equivalence, reproducible implementation,
complexity and memory estimates, and optimal solutions for tractable cases.
Cross-check against the independent tiny oracle; quantify scalability using
increasing prefixes. A time-limited solve must distinguish incumbent, certified
bound and termination status. If proposing block decomposition, explain its
loss of cross-block assignments and its impact on exactness.
