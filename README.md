# Capacitated minimum-sum-of-maxima optimisation research

A self-contained, standard-library Python starter repository for agent-based
research on the supplied ordered capacity partitioning problem.

## Current verified result

The [300,000-item incumbent](solutions/santa_v14.json) costs
10,245,623,476 minutes. The proved lower bound of 10,245,617,457 leaves
a certified gap of at most 0.000058748%. Full optimality remains open.
The [100-item sample](solutions/sample_data_exact.json) has proved optimum 941.
See the [v14 handoff](research/lead/santa_v14/README.md) and [research report](research/lead/round7.md) for methods, failures and
reproduction. The certificate verifier requires a C++17 compiler supporting unsigned 128-bit integers.
Follow the build and verification commands in the report. The benchmarks below describe the original baselines.

## Quick start

Python 3.10+ (no external dependencies). Run from this directory:

```sh
python -m unittest discover -v
python -m benchmarks.run_benchmarks
python -m validation.lower_bound data/santas_list_capacities.json
python -m validation.validate data/santas_list_capacities.json solutions/santas_list_capacities_first_fit.json
```

To run a single solver and validate its result:
```sh
python -m solvers.greedy best_fit data/sample_data.json /tmp/candidate.json
python -m validation.validate data/sample_data.json /tmp/candidate.json
```

The benchmark writes results to benchmarks/results.json and saves complete
candidates for both supplied datasets to solutions/. It also tests the first
1,000 and 10,000 entries of the full dataset by default. Re-run in a separate
output directory if you want to preserve the included benchmark snapshot:

```sh
python -m benchmarks.run_benchmarks --output benchmarks/repeat.json --solutions solutions/repeat
```

## The canonical model

Input: C = [c_0,...,c_(n-1)], W=100, L=3. Partition indices 0,...,n-1 into
nonempty disjoint groups covering every index exactly once. Sum of sizes
within each group must not exceed W. Minimise

    F(P) = sum(L + 1 + max(P_j) for P_j in P).

For the supplied instances, this is exactly sum(4+max(P_j)).
Physical distance d_i=10(i+1) miles and round-trip time d_i/10 minutes
produce the index-based term. Do not accidentally add 3 minutes to unscaled
distance or minimise group count instead. Scores are integer minutes.
Members of a group need not be consecutive. The JSON partition is a bare
array of arrays, and the validator also accepts a {"groups": [...]} wrapper.
If reporting group_details or total_cost_minutes, they must be accurate.
The original problem_specification.md is preserved byte-for-byte; its dummy
output example is illustrative, not a valid solution. This README and AGENTS.md
clarify how to use it.

## Repository map

- AGENTS.md: shared instructions and collaboration contract.
- agents/: lead and five specialist prompts, ready to hand to coding agents.
- problem_specification.md: supplied source specification (unchanged).
- data/: original normalised JSON files (sample renamed from sample_data(1).json).
- problem.py: input parser and instance model.
- solvers/greedy.py: deterministic first-fit and best-fit.
- solvers/exact_small.py: exact subset DP (max 16 items).
- validation/: independent feasibility/score checker and suffix bound.
- tests/: exact cases, exhaustive/random cross-checks, and malformed output tests.
- benchmarks/: common harness, measured results and readable report.
- solutions/: verified feasible baseline candidates, including full dataset, and incumbent_metadata.json (metadata only).
- research/: bound proof, research notes and suggested work.

## Baselines and complexity

Process indices from n-1 down to 0. Open a group only when no existing group
can fit the item. First-fit chooses the earliest created feasible group;
best-fit chooses the smallest feasible residual, breaking ties by creation ID.
Residual-capacity heaps with lazy stale-entry deletion avoid scanning all groups
for each item. For integer W, the implementation uses O(n W + n log n) time
and O(n+W) auxiliary storage including candidates, treating heap operations
amortised. With fixed W=100 this is practical for the full data. The exact
reference DP enumerates all groups containing the highest remaining index,
using O(3^n) time and O(2^n) space in the worst case, and is intentionally
limited to small inputs.

## Working with a team

Give the lead agent agents/lead.md and each specialist the relevant brief;
all agents should read AGENTS.md. Use a shared local Git repository or separate
worktrees, agree on a resource budget, and log reproducibility details. This
ZIP does not initialise Git or launch agents. No cloud solver is required.
See benchmarks/REPORT.md for baseline findings. The supplied solutions are
feasible upper bounds, not proven optima.
