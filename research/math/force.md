# Exact-fill exchange with relaxed residuals

The new [driver](../../solvers/experiments/math/force.py) and [C++ program](../../solvers/experiments/math/force.cpp) adapt the exact specialist's bundle.py and bundle.cpp (seven bundles only). Commands from repository root:

```sh
clang++ -std=c++17 -O3 solvers/experiments/math/force.cpp -o /tmp/santai-force
python3 -u -m solvers.experiments.math.force
```

The [seven-bundle proof](../exact/README.md) applies with one change. When a positive item exactly matches any residual, take this placement exclusively. This is safe even if that residual is a sum over many bins. To see why, change the inductive invariant as follows.

Start with an optimal real partition. After each step require existence of one retained path plus a feasible *future plan* in which the sum of past charged excess and the future plan's weighted excess is no greater than the original optimum minus the suffix-volume bound. In a tracked state use the recorded bundles as fictitious bins. A plan assigns all unscanned items to these bins within residual capacity or to future new bins of capacity W. Already-open count remains B+e even if its positive capacity is represented by fewer bundles. Merging bundles, replacing costs by minima or relaxing to a full pool preserves a plan, since contents of merged bundles can simply share the new bin. In far keep a witness with actual excess at least depth, its plan and its residuals, even though the code stores only the minimum past charge. Following the plan into, through, or out of far charges at most the true excess as in the seven-bundle proof. On exit all remaining capacities are pooled.

If a bundle has exactly x capacity and the next positive item of size x isn't assigned there, move it there. Move all future items previously planned for that bundle to the item's old bin. Their total size is at most x. This works whether that old bin was already open or was to open now. In the latter case it opens later or vanishes. The number of bins counted at every future suffix (including this step) can only decrease or stay unchanged. Thus this rearrangement preserves the invariant. At the terminal time the remaining plan is empty, proving the lower bound. The invariant requires neither the exact same openings as an optimum nor a correspondence from individual bundles to real bins after an exchange.

The test sequence uses seed 243, 120 variable-capacity instances including zeros with random depth, cap and loading cost, the independent validator and exact subset solver. Expected time O(n K D) with fixed seven slots, average hashing and linear selection. Space O(n + K D). A 32-bit cost is sufficient for tracked excess under the explicit guards and the canonical objective uses signed 64-bit arithmetic.

All 120 tests passed. At cap 512 depth 3, wall time includes subprocess start. SHA-256 matches the benchmark rows. Forced matching improved the full bound by 1,510 compared with the unforced seven-bundle gain of 32,977. Exchange does not guarantee improvement for arbitrary cap settings since overflow relaxation can now occur at different steps.

| length | lower bound | gain over volume | seconds |
|---:|---:|---:|---:|
|100|940|8|0.027|
|1000|115202|111|0.215|
|10000|11271002|1150|2.162|
|300000|10245610333|34487|61.625|
