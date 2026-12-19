# Exact residual multiset search

Run from the repository root with Python 3.15.3, without -O.

```
python3 -m solvers.experiments.exact.dp | tee research/exact/results.txt
python3 -m validation.validate data/sample_data.json solutions/experiments/exact/sample_data-100.json
```

The log records canonical file hashes using the benchmark helper, prefix length, optimum, retained exact states (all layers including root, excluding beam), elapsed solver seconds including beam, and suffix bound. The script reloads and validates saved arrays. It checks against exact_small on 5,460 exhaustive inputs over {0,2,3,5} with W=5 up to length six, 100 seed-42 random ten-item instances with varying L, and prefixes through 16. Zero and full weights are included.

The sample optimum is **941** vs both greedy scores of 946. The proof search used 186,600 states in 1.10 seconds. This is a computational proof for this sample alone. The main file's first 100 items exceeded the one-million cumulative state guard, so that prefix remains unresolved here. The earlier unpruned version needed 2,069,401 states on the sample's first 24 items and was interrupted at 28. Full scale would require another approach.

## Proof

Read indices in reverse. Any partition opens a bin exactly when encountering its maximum. Other items join an already open bin with sufficient residual. Conversely every such path is feasible. The sorted tuple of residuals including zeros determines every possible next decision and group count. Equal residual choices are interchangeable. The code records the chosen slot and replays it with sorted bins to recover original identities.

Use B and N from ../lower_bounds.md. Charge (N_i - B_i) times (1 + L if i=0, else 1) at step i. These nonnegative integer increments sum to the objective minus the suffix lower bound. Thus for an identical state at the same layer only the lowest accumulated loss is needed.

A width-128 beam supplies a validated upper bound U. The second pass exhaustively searches costs through U-1. For each residual r after step i compute its minimum unavoidable waste as r minus the largest subset sum at most r among indices strictly below i. A bitset initialized with bit zero and updated by OR with itself shifted left by each weight records exactly these sums by inclusion/exclusion. Even allowing each bin independent access to all remaining items leaves at least the sum D of these wastes. All these bins count at every subsequent k < i. Thus W N_k >= S_k + D, so replacing B_k with max(1,ceil((S_k+D)/W)) bounds the additional future loss. Only paths whose accumulated plus forced loss exceeds U-1 minus the original bound are pruned. Exhaustion certifies U, otherwise the minimum surviving final loss gives the optimum. A state-limit exception yields no certificate.

At depth t the number of possible multisets is at most binomial(t+W+1,W+1) by stars and bars allowing up to t bins. For M cumulative states including beam, tuples and backpointers use O(nM+nW) words. A loose time bound for fixed W is O(M n² log(n+1) + n³ W), allowing n+1 actions, sorting and hashing tuples, and computing cached penalties for O(nW) waste values per layer. The guard checks after constructing each layer and is not a hard memory cap.

## Full-instance relaxation with a fixed number of bundles

```
clang++ -std=c++17 -O3 solvers/experiments/exact/bundle.cpp -o /tmp/santai-bundle
python3 -u -m solvers.experiments.exact.bundle | tee research/exact/bundle.txt
```

The Python driver checks 120 seed-243 variable-capacity cases against validated exact solutions. The log gives n, mode, state cap, excess depth, bound, improvement over volume and elapsed wall seconds including subprocess startup. Run via the driver, since the C++ code assumes its parameter guards and valid repository input.

Adapt the [math excess relaxation](../math/proof.md) with depth D, tracking excess levels 0 through D−1 and one scalar for excess at least D. Each tracked state represents a partition of actual remaining capacities into at most three bundles (seven in mode 4). A bundle's recorded capacity is the **sum** in that part. Pad with zeros and sort. For each actual placement its containing bundle is large enough, so a corresponding transition exists. Opening appends the new residual. If there are too many bundles, merging any two preserves the partition invariant. Modes 0 through 3 merge the smallest pair, largest pair, extremes or middle pair respectively. Mode 4 merges the smallest pair. A zero item can subtract zero even from padding. Base-512 packing is lossless because each level has total slack at most D W < 512 and seven digits fit in 63 bits.

The excess at the next step is e plus the opening indicator less the volume-bound rise. Far can only be entered from D−1 by opening without a rise, and only exited to D−1 on a rise. Allow the latter with all residuals merged. Allow far to persist unconditionally. Charge destination excess, or D in far, with the usual endpoint weight. At overflow beyond K states per level, keep costs strictly below the Kth cheapest and represent all others with a single full pool at the Kth cost, retaining any cheaper existing pool. Thus every real path has a simulated path of no greater cost, including after merging and minimum-cost deduplication. At fixed bundle count expected time O(n D K), working memory O(D K) plus input, assuming average hashing and linear selection.

Merging the largest pair lost most fragmentation information, gaining only 199 on the 10k prefix against 686 for the smallest pair. Seven bundles gained 851 there with K=128 and D=2. Allowing all 2-pound items to move freely was rejected before coding since this could accumulate a growing reservoir of transferable capacity.

On the 300k file, seven bundles gave **10,245,601,620** at K=128 and D=2 in 9.41 seconds. The 10k prefix suggested increasing both parameters, so a follow-up at K=256 and D=3 gave **10,245,607,148** (+31,302 over suffix volume) in 40.106 seconds. The driver includes this last run. Only the maximum of valid full bounds can be used directly, since their improvements overlap.

## Packed seven-bundle refinement

```
clang++ -O3 -std=c++17 solvers/experiments/exact/adaptive.cpp -o /tmp/santai-adaptive
python3 -u -m solvers.experiments.exact.adaptive | tee research/exact/adaptive.txt
```

The driver again checks 120 seed-243 cases against the validated exact oracle, cycles through the six modes and uses the same log columns as bundle.py. Mode 0 implements the seven-bundle relaxation of bundle.cpp mode 4. It uses a flat hash table and packed insertion to make larger caps affordable. The key has the largest residual in its least significant nine bits. When an eighth positive residual arrives, its value is compared with the second smallest old residual. If no larger, add it to the smallest old residual. Otherwise merge the two smallest old residuals and insert the new residual. Thus the two smallest values are always merged. On fitting an item, remove one digit and reinsert the remainder. Zero digits are padding. No width-based pruning without pooling occurs.

In modes 1 and 2, at overflow retain the largest residual separately and pool the rest at the minimum cost per pair. Mode 1 groups by largest before sorting the pair and mode 2 groups by the smaller of the two pooled parts. Either suffices for the same bundle invariant. At most 512 pooled entries per level result since total slack is below 512. Modes 3, 4 and 5 use mode 0 with level-dependent limits, respectively K divided by 2^e, K divided by 2^(D−1−e), and K divided by four only for e≥2, rounded down and clamped to at least one. Each predecessor has at most seven fit actions plus an opening. The flat table with at least 64(K+512) slots has space for every destination even with one extra transition from far. The table indexes become stale at trimming but are cleared before reuse. Complexity is as above for fixed W and D, with expected constant-time hashing.

On 10k, retaining the largest separately gave +1101 instead of +1105 at K=512, D=3. Allocating more states to low excess gave +1110 at K=1024 vs +1078 for the reverse policy and +1147 for uniform K=1024. Depth four gained just seven over depth three at K=1024 while nearly doubling time. Uniform K=2048 and D=3 gained 1191, so this configuration advanced to the full file. The sample confirms that higher K does not guarantee a stronger bound, since changing the cap changes the pooling times.

Full mode 0, K=2048, D=3 gave **10,245,611,269** (+35,423) in 59.358 seconds. This is 12,303 below the supplied 10,245,623,572 incumbent.
