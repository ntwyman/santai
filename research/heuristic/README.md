# Nearby exact fills

Run `python3 -m solvers.experiments.heuristic.run` from the root. See search.txt for solver seconds, hashes, validation and scores from a serial run using benchmark utilities and prefixes. results.txt is the initial 80-item run. No solver randomness. The test seed is 63 with four adversarial cases and 100 random cases. The favored reconstruction matched exact_small on 27/104, worst loss 9. Initial reverse reconstruction matched 21/104, worst loss 49.

Take the highest remaining index, then scan the other indices in a window of H remaining items in descending order. A bitset marks reachable sums up to the free capacity by shifting once per item. Stop when full is reachable or use the largest reachable sum after exhaustion. H=80,99 reconstruct backwards skipping dispensable items. H=100,200,400 recompute suffix reachability on the scanned region, including each high index whenever the remaining sum stays feasible. Each step removes the leader and exactly the chosen items, so identity and capacity hold. For fixed W time is O(nH) including list shifts (at most n pops), storage O(n+H) including output. Bitsets have O(W) bits each.

H=400 scored 990 and 115796 on sample and 1k, losing to both baselines despite fewer groups. Exact fills can pull items from too far away. At 10k it beat both with 11276132 and on full scored 10245766585 versus 10262545196 first fit and 10262795935 best fit. Increasing H reduced expensive waste that persists across many subsequent suffixes. Full group count reaches the weight bound but group maxima remain heuristic. Try repacking small overlapping neighborhoods to reduce maxima while preserving exact fills.

## Rolling lookahead

Run `python3 -m solvers.experiments.heuristic.roll`. depth.txt records n, penalty, depth, validator result, suffix bound, seconds and SHA-256. roll.txt records the initial depth-two sweep. For H=400 compare the favored earliest completion with the favored fill allowed 12 additional positions. Where different, simulate D-1 greedy earliest completions within the remaining buffer. Charge W times the next D leader costs plus penalty/100 times the sum over removed items below the final simulated leader of size times index distance to that leader. This approximates the future cost of taking items early. Commit only the first group. The penalty ignores previously consumed items and the simulation ignores refills until commitment. No guarantee of improvement. Fixed W and positive sizes give O(nDH) time with fixed minimum size and O(n+H) space. Test uses penalty 50, D=2, same cases and seed (38 matches, worst loss 21).

Removing the penalty scored 10245683149 versus 10245680069 at penalty 100 with D=2. Increasing depth to 3 then 4 at penalty 100 scored 10245677750 then 10245677188. The latter took 1.89 seconds, with diminishing returns. D=2 penalty 100 still lost on sample (954 vs 946) despite beating both baselines on both prefixes and full data.

## Adaptive search

Adapted the lead beam solver into adapt.cpp and adapt.py. From root run

```
clang++ -std=c++17 -O3 solvers/experiments/heuristic/adapt.cpp -o /tmp/santai-adapt
python3 -m solvers.experiments.heuristic.adapt 128 -24
python3 -m solvers.experiments.heuristic.adapt 256 28
python3 -m solvers.experiments.heuristic.adapt 128 20
```

See adaptive.txt for n, cost, excess over canonical suffix volume bound, wall seconds including subprocess, reconstruction and initial validation for each command in order. Seed 731 plus adversarial exact_small checks precede each run and saved JSON is revalidated. On positive canonical inputs use 24 descending residual slots sorted incrementally, with total slack at most 1499. Allow 1.5 times the nominal width after items at least 30. Rank by accumulated excess plus abs(second argument)/10 per nonzero residual and 0.8 per equal positive pair. Fixed slot count gives expected O(n width) time with hashing and partial selection and O(n width) space for traceback. A beam can fail to find a partition.

Positive second argument reserves each consecutive batch of five size-2 items in descending index order together at the highest of those indices (last batch may be shorter). Their original indices are restored in one group, preserving weight and maximum. The other four steps still count for elapsed objective but make no decisions. The transformed volume bound is internal to search only. This heuristic excludes some feasible partitions. Negative argument keeps original items and charges six additional rank points per complete five required future twos, rounding down after summing (3r mod 5) across residuals r. This quantity comes from solving 2t = r modulo 5 when filling exactly. Residuals 1 and 3 are forbidden above index 20 in that variant.

Unbatched 128 scored 10245624697, two minutes worse than the original lead incumbent. Batched 128 scored 10245624211. Batched 256 scored 10245623842, 853 minutes better than lead 128. Its sample 942 misses the known 941 optimum. An initial prototype allowed zero placeholders to open an empty residual in the search and scored 10245624343 (adapt.txt). The replay omitted those openings, so that prototype risked inconsistent reconstruction. The final version explicitly forces no-op transitions at placeholders and checks the transformed score as well as canonical feasibility.

## Fourth round, ranking by time to fill

Reproduction from root after creating solutions/experiments/heuristic

```
for s in scarce wide guided; do
  clang++ -std=c++17 -O3 solvers/experiments/heuristic/$s.cpp -o /tmp/santai-$s
done
python3 -m solvers.experiments.heuristic.scarce 256 70
python3 -m solvers.experiments.heuristic.wide 320 170
python3 -m solvers.experiments.heuristic.wide 336 45
python3 -m solvers.experiments.heuristic.guided 320 100
```

Logs in scarce.txt, wide.txt, wide45.txt and guided.txt follow adaptive.txt's format. Each driver retains seed 731, 43 exact-small checks, the four benchmark sizes and reload validation. Use Nick's solution at solutions/nick_twyman_solution.json for guided on the full instance. No prefix uses an independently reindexed portion of the incumbent.

All four configurations keep the five-twos reservation. For each residual r estimate the smallest possible cumulative unfilled capacity over the next 32 steps, charging the residual after each action. Starting from terminal zero, work backwards. On item x choose the smaller of r + V(r) and r-x + V(r-x) if x fits, where V is the remaining horizon's cost. Incorporate this estimate divided by 100 in rank for every residual, plus the second command argument divided by 100 per slot and 0.9 per duplicate pair. This overuses favorable future items independently across residuals. It is a ranking heuristic only.

The scarce variant otherwise uses the prior adaptive width schedule. Wide uses three times nominal width if minimum unpruned gap increased by at least six across the last sixteen items and six times nominal width at ten. Guided additionally widens to at least three or six times nominal when Nick's summed suffix excess between i-25 and i+6 inclusive reaches 8 or 12. This spends effort ahead of difficult runs. Both replace unordered_map with generation-tagged open addressing (65536 entries vs at most 336*6*24 transitions) and compact the traceback to eleven parent bits and five slot bits. At fixed window and capacity expected time and trace space remain O(n width).

Scarce scored 10245623624 in 19.63 seconds. Wide scored 10245623585 in 19.17 seconds and 10245623592 in 20.57 seconds. All three missed Nick's score of 10245623572.
Guided scored 10245623510 in 26.51 seconds, a 62-minute improvement on the supplied solution. Its 942 sample score remains one above the proven optimum.
