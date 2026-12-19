# RD-006-R9 dynamic cumulative selector

The [fixed experiment](../../exact/r9/README.md) completed first. From the
root with Python assertions enabled and a C++17 compiler supporting unsigned
128-bit integers, reproduce [these results](results.txt) with

```sh
clang++ -O3 -std=c++17 solvers/experiments/math/r9/subset.cpp -o /tmp/math9subset
clang++ -O3 -std=c++17 solvers/experiments/math/r7/levels.cpp -o /tmp/math9control
python3 -m solvers.experiments.math.r9.run research/exact/r9/cases.json
```

## Selection and proof

In [subset.cpp](../../../solvers/experiments/math/r9/subset.cpp), after
processing i in reverse order, collect sizes 35, 40, 45 over original
indices max(0,i−12) through i−1. Divide by five. Let D be their sum and
R the bit set of subset sums, initially bit zero. For each size x add
the shifted copy R << x by bitwise union. This enumerates exactly the
possibilities by inclusion or exclusion, with maximum bit 108.

For a prospective largest-slot bucket of anchor a and maximum total T
select if D ≤ T and no bit of R lies between max(0,D−(T−a)) and a
inclusive. These are precisely the anchor loads allowing all selected
items to fit in the two slots. Thus the one-slot replacement admits
a packing the two-slot replacement cannot. This ignores all other
items and possible openings. It only chooses the pooling representation.
Every credit and both reservation choices remain available, including
on aggregate exits.

If any bucket triggers, split all discarded rows of its credit and excess
by identical largest slot. Every such row has that same anchor and remaining
sum at most T−a. Its placements embed in the two sorted slots, while the
minimum history cost independently minimizes charge. Otherwise use the
original one-slot cover. Both choices preserve the [Round 8 proof](../r8/README.md)
and [threshold four invariant](../r7/README.md) for W=100, L=3 and sizes
2 or positive multiples of five up to 100. Expected time O(n(K+400)),
space O(n+K+400), since lookahead and bit operations are bounded. Dynamic
trim schedules may differ and no monotonicity is assumed.

## Outcome

Rows give n, cap, lookahead (0 control or 12 selector), bound, four
triples of trim count, selected credit buckets and extra rows in ascending
excess, then child CPU and wall seconds including startup. All 20 repository
tests passed and all eight baseline scores matched. Seed 906 yielded 40
tiny exact subset checks with validated partitions. Control matched the
Round 7 calculator there and on all 11 matched fixtures. The dynamic
results reproduced the frozen scores. Only fixture 8 gained, from 398
to 400 against 437. Both sample runs matched 941.

Under the same three CPU-second allowance per canonical batch, K=512,
1k, 4k and 10k prefixes tied at 115220, 1799493 and 11271123 respectively.
Control used 2.1012 CPU seconds and selection 2.1187. Even 7392 selected
credit buckets on 10k left the objective unchanged. Total specialist
CPU estimated under 30 seconds. Stop without full run. For a new direction,
investigate carrying upper bounds on counts of future matching slots
(sum of floor(residual/35) across bins) through aggregate transitions.
A proof must include every opening, placement and exchange before using
any such count to restrict exits.
