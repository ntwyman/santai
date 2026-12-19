# RD-006-R9 · Exact witnesses and frozen cumulative selector

Reproduce from the repository root, Python 3 with assertions enabled.

```sh
clang++ -O3 -std=c++17 solvers/experiments/math/r7/levels.cpp -o /tmp/r9-control
python3 -m solvers.experiments.exact.r9.generate
python3 -m solvers.experiments.exact.r9.fixed
```

Seed 906 constructs 14 clustered synthetic instances with 8–40 heavy items
and either zero or twelve twos. [Cases](cases.json) retain the 11 gapped
H=4 controls. All weights belong to the canonical alphabet. No claim of
matching the empirical distribution is intended. Each case has its own
original order and score. The last two items are 35 each. Descending,
pair successive heavy items, putting all twos into that last pair's group.
It weighs at most 94. Every group takes at most two heavy items since
3 × 35 exceeds 100. Thus the construction attains ceil(heavy suffix count / 2)
at every suffix simultaneously. This proves both the true optimum and
the optimum under clipping alone, since clipping the count at volume plus
four is monotone. All constructed partitions passed the validator.
The exact construction takes linear time and space.

[Traces](paths.json) store groups, exact descending [index, excess] and
the exact clipped objective. Each control and selected relaxed trace uses
[index, charged excess, credit, cumulative five-pound reservation count,
shadow waste, action] as in [Round 7](../r7/README.md). [Results](results.txt)
give ID, n, K, optimum, clipped optimum, control, fixed selector and counts
of pools, aggregate entries, exits and merges on one control minimizer.
All exact clipped scores equal the corresponding true optima. Control
paths 5 and 7 use aggregate entry and exit without pooling or merging, even
though the exact witnesses never reach excess four. Case 9 also merges.
The other eight use pooling without aggregation. In cases 0 and 8 the
selected control history has up to five more pounds of reservation waste
than its stored shadow. Ties may change these histories.

The [experiment](../../../solvers/experiments/exact/r9/fixed.py) freezes
the inclusive control cuts by index and level as in [Round 8](../r8/README.md).
For each discarded credit class, test every proposed anchor m and pooled
remainder R in five-pound units. Compute reachable subset sums of the 35–45
pound items in the upcoming twelve reverse steps, total D. Select anchor
pooling for that credit if any bucket has D ≤ m+R and no subset sum in
[D−R,m]. This exactly tests two-slot assignment of those items alone.
Twos are ignored only in this selector. Both reservation choices and all
permitted aggregate exits remain available. The unchanged embedding proof
applies irrespective of the selector. Time O(n M (n + log M)) and space
O(n M) for peak width M including trace copies. Frozen cuts need not cap M.

Case 8 improved 398 to 400 against 437. Ten ties. The 40 seed-9006 tiny
subset checks and C++ control comparisons passed, as did the repository
tests and temporary-output baseline harness. Frozen replay took 2.75 CPU
seconds, 3.64 wall seconds. Total specialist work under 30 CPU seconds.
No full-data gain inferred.
