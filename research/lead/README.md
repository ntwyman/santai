# First two research rounds on the canonical input

See the [v14 handoff](santa_v14/README.md) for the current incumbent and [Round 7](round7.md) for its lower bound.

The [full partition](../../solutions/santas_list_capacities_beam.json) costs **10,245,624,695** minutes. The [certificate metadata](round2.json) records both SHA-256 hashes. The lower bound is **10,245,598,877**. The difference of 25,818 minutes divided by that bound gives a maximum relative error of **0.0002519912%** (rounded up). The 68,247 groups match ceil(6,824,638/100). Their maxima may still improve.

## Research log

* Foundation. Python 3.15.3 on macOS arm64. All five tests passed. Both greedy methods matched all eight benchmark scores. First-fit took 0.488 s on all 300,000 items. Its [archived metadata](original_incumbent.json) gives 10,262,545,196 against 10,245,575,846. The new solution saves 16,920,501. Original partitions and benchmark snapshot remain intact.
* [Mathematics](../math/proof.md). Tracking tight suffixes lifted the bound by 13,287. We then retained residual information through one extra group. I checked the transition cases against the pooling invariant. Excess changes by the opening indicator minus the change in the volume bound, so excess two or higher can return to the tracked levels only at one. Pooling allows every actual placement and charging two in that region underestimates or equals its true contribution. Caps 32, 64 and 128 yielded gains of 20,709, 22,063 and 23,031 in 9.56, 16.88 and 32.19 s. Use cap 128 for the certificate. Additional independent checks use seed 528 and 200 variable-capacity exact cases.
* [Exact](../exact/README.md). Residual multiset search with an incumbent cutoff proved [941 on the sample](../../solutions/sample_data_exact.json). Every residual's unavoidable unused capacity follows from subset sums over all remaining items. Even allowing the same item in several subset calculations can only underestimate waste. Thus the corresponding future suffix penalties are safe to prune. The main instance's 100-item prefix hit the state guard.
* [Heuristics](../heuristic/README.md). Nearby exact fills reached 10,245,766,585. After exchanging results on slack and excess we extended the horizon to four groups, reaching 10,245,677,188. All saved full heuristic and lead candidates were rescored from disk. Intermediate arrays live in ignored solutions/experiments directories and can be regenerated.
* Lead. Combined the exact residual representation with heuristic pruning. Width 64 and one irregular residual reached 10,245,625,385 in 10.21 s. Width 128 and two irregular residuals reached 10,245,625,491 in 20.54 s. At width 128 with one irregular residual the sample, 1k and 10k scores were 942, 115,262 and 11,271,435. Full took 20.90 s including reconstruction and in-memory validation. Timings are individual wall measurements with some runs concurrent. Stopped after two rounds as doubling width saved 690 minutes and relaxing the irregular limit lost 796 at width 128. A next test would vary width near long runs of large items.

## Lead algorithm

Scan backwards, storing a sorted vector of 32 open capacities padded with zeros. Zero denotes a free slot. Try one action per distinct feasible residual including opening. For positive sizes the sum of residuals divided by 100 and rounded down equals the number of groups above the suffix volume bound. Accumulate this excess with weight four at zero and one elsewhere. Keep the lowest accumulated cost for each vector. Recover group IDs by replaying recorded slot choices, breaking residual ties by ID.

Discard total slack above 999, more than the specified count of residuals indivisible by five, and residuals 1 or 3 above index 20 (impossible to fill exactly with these sizes). Rank by accumulated loss plus two per open group and one per equal positive residual pair, breaking ties lexicographically. Keep only the best width states. None of these restrictions certifies optimality. Four slots failed on the sample and twelve failed near index 271411 during a run dominated by 45s. Even 32 may fail elsewhere. At fixed slot count expected time is O(n width) with hashing and partial selection, space O(n width) for traceback. Search is deterministic. Seed 731 is only for tiny comparisons against exact_small.

## Reproduction from repository root

Use Python 3 and a C++17 compiler. Specialist commands are in the linked notes. The final command below reproduces the historical lower bound. Run without Python optimization so assertions execute.

```sh
python3 -m unittest discover -v
python3 -m benchmarks.run_benchmarks --output /tmp/santai-repeat.json --solutions /tmp/santai-repeat
mkdir -p solutions/experiments/{exact,heuristic,lead}
clang++ -std=c++17 -O3 solvers/experiments/lead/search.cpp -o /tmp/santai-search
python3 -m solvers.experiments.lead.run 64 1
python3 -m solvers.experiments.lead.run 128 2
python3 -m solvers.experiments.lead.run 128 1
cmp solutions/experiments/lead/300000_128_1.json solutions/santas_list_capacities_beam.json
python3 -m validation.validate data/santas_list_capacities.json solutions/santas_list_capacities_beam.json
python3 -c 'from problem import load_instance; from solvers.experiments.math.levels import bound; print(bound(load_instance("data/santas_list_capacities.json"),128))'
```
