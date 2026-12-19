# Exact improvement on fixed-boundary intervals

```
mkdir -p solutions/experiments/exact
clang++ -std=c++17 -O3 -Wall solvers/experiments/exact/interval.cpp -o /tmp/santai-interval
python3 -u -m solvers.experiments.exact.interval 10 40000 12 | tee research/exact/interval.txt
python3 -u -m solvers.experiments.exact.refine | tee research/exact/refine.txt
```

Both use positive sizes and W=100. The first three benchmark cases use reproducible first-fit as a diagnostic starting point. The 300k case uses solutions/santas_list_capacities_round4.json. The driver validates all source partitions, scores from disk and checks the gains and the boundary tuples of regenerated paths. Seed 989 gives 160 tiny random instances including nonmultiples of five. The solver is checked against exhaustive enumeration of all legal interval placements with fixed endpoints, and every global candidate is checked against exact_small. All passed.

## Equivalence

Let time j mean the first j items processed in descending original index, with j=0 before any work. An interval [l,h) covers original indices n−h through n−1−l. Its state consists of sorted positive residual capacities. An action takes some slot r at least the next size x, or opens a bin with r=100, then keeps r−x if positive. A slot with r=100 never occurs except at opening. Actions on equal slots are interchangeable. An actual partition gives exactly such a path and any path can be replayed with concrete group IDs by taking a slot from the indicated bucket. The remaining outside path therefore replays whenever both boundary multisets are preserved. This permits later items to change concrete groups, with no change to later opening indices.

For cumulative weight S and total positive residual R, group count is (S+R)/100. Its excess over the volume bound is floor(R/100). Matching both endpoints fixes the number of openings, so the loading charge is constant even for intervals ending at n. Minimizing accumulated excess thus minimizes the exact full-score change, with no reindexing. Only strictly improving paths are sought, with budget the original interval excess minus one. Keep least cost per residual multiset at each layer. Exceeding the state limit aborts the entire interval and preserves its input. Exhaustion without overflow proves no strict improvement at those fixed endpoints. When a final path exists it is the least-cost improvement.

## Valid reductions

* With at most one outgoing positive residual, force x into an exact match when available. Given any completion placing x elsewhere, transfer the matching slot's planned later items into x's previous place. There were at most x pounds of these. No other outgoing residual can collide with a transferred hole, since at most one exists. Thus the outgoing multiset is preserved. If x previously opened a group, its first item may move later, reducing cost. It cannot vanish since its final residual is below 100. With multiple outgoing slots the exchange can coalesce two residuals, so it is disabled.
* If every interval size is 2 or a multiple of five and each outgoing residual is representable by twos and fives, complete the terminal holes with virtual items. A positive r is representable except for 1 and 3. Its minimum required count of twos is b(r)=3r mod 5 in 0 through 4, since 2b is congruent to r. Use b per hole for the virtual fills. Reject generated residuals 1 and 3 and states needing more twos than the remaining actual and virtual twos combined.
* For each of up to eight future boundaries, subset DP computes each current slot's minimum unused capacity using only intervening items. Even allowing their reuse across slots, the sum z of these minima is unavoidable residual. At that future boundary excess is at least ceil((z−(S' negated modulo 100))/100) where the modulo expression is the baseline slack in 0 through 99. The code uses the incumbent residual sum modulo 100, which is identical. Sum these estimates with accrued loss and prune only above budget.

With B retained nodes per interval, m the maximum number of positive residuals on explored paths and q interval length, expected time O(B (m+1)^2 + q) with fixed lookahead, capacity and ordinary hashing. Trace storage is O(B), layer storage O(B(m+1)), plus input paths O(n(m+1)). The driver keeps all incumbent boundaries. The limit is cumulative per attempt.

## Results

Log columns give n, dataset SHA-256, final score, attempts, overflows, retained nodes including aborted runs, gain, elapsed solver and replay seconds, solution SHA-256. Detailed full-instance rows are l, h, overflow, nodes, gain. The initial pass cuts at the first residual total below ten after twelve steps. It proved 7,414 of 8,011 intervals covering 238,904 items, including 5,922 intervals with two nonempty boundary multisets. The longest proved interval was 151. The remaining 597 exceeded 40,000 states. No full gain in 10.718 seconds.

The refinement pass initially selects an endpoint 64–103 steps ahead minimizing the count of active slots and then slack. Every overflow beyond 32,000 states is split at a low-slot boundary in the middle third. Only unresolved parents are subdivided. Completed siblings are disjoint and remain valid when other intervals are improved. The resulting local proofs do not extend to the subdivided parents or to arbitrary changes across boundaries.
