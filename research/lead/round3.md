# Third round on the full 300,000-item instance

**The certified interval is 10,245,608,823 to 10,245,623,820 minutes.** The remaining 14,997 minutes give a relative gap below 0.000146375%. This closes 10,821 minutes (41.91%) of the previous 25,818-minute gap. The stronger lower bound accounts for 9,946 minutes of that reduction.

The [new partition](../../solutions/santas_list_capacities_splice.json) saves 875 minutes over the [previous incumbent](round2.json). The [round-three metadata](round3.json) records the canonical SHA-256 hashes, cost and certificate. Each comparison uses the same indices and data. The original benchmark was rerun with outputs under /tmp/santai-r3 and all scores reproduced.

## Lower bounds and proof status

| Method | Full lower bound | Gain over volume |
|---|---:|---:|
| Previous two-level relaxation | 10,245,598,877 | 23,031 |
| Delayed pooling, two levels | 10,245,599,150 | 23,304 |
| Delayed pooling, three levels | 10,245,599,687 | 23,841 |
| Seven bundles, two levels, cap 128 | 10,245,601,620 | 25,774 |
| Seven bundles, three levels, cap 256 | 10,245,607,148 | 31,302 |
| Seven bundles, three levels, cap 512 | 10,245,608,823 | 32,977 |

The [mathematics agent](../math/jump.md) bounded the cost of discarded states by looking ahead up to 16 items. I reviewed the subset-sum relaxation and reproduced both gains from separate builds. For each residual, even reusing the same items independently cannot underestimate the maximum usable capacity. The resulting unavoidable waste forces excess when it exceeds suffix slack.

The [exact agent](../exact/README.md) preserved more residual capacities while merging expensive states at each excess level. I checked the seven-bundle implementation and reran both settings. Tracking three levels preserves excess zero, one and two. Excess is the group count on a suffix minus that suffix's volume bound. On a single step both counts change by zero or one, so the aggregate state for three or more can exit only to two when the volume bound rises. Charging three per step there is conservative. Each merge sums residuals, so any original item placement remains possible. When the cap is exceeded, every removed path can continue from a pooled state at no higher cost. The minimum relaxed score is therefore a lower bound. I doubled the cap to 512. This took 85.50 s on the full instance after returning 941, 115,195 and 11,270,957 on sample, 1k and 10k. The upper bound uses no pooled states. The two bounds refer to the same objective and all improvements to the lower bound overlap.

The promoted solution has suffix excess 0, 1, 2, 3 and 4 at respectively 253,314, 45,451, 1,187, 43 and 5 positions. These counts give 47,974 excess minutes including zero additional group cost at index zero. This is an independent arithmetic check on the score. Restricting all searches to zero excess would even rule out the known optimal sample. A proof would have to rule out cheaper paths allowed by pooling or close the gap with a feasible path. A promising refinement is to record where the cheapest relaxed traceback uses pooled states and expand those layers selectively. No proof of full optimality was found.

## Feasible search

The [heuristic agent](../heuristic/README.md) widened the beam after large items. Grouping five twos before search at width 256 reached 10,245,623,842. With width 384 and a smaller open-group penalty the score rose by three in 32.18 s. Keeping twos separate at width 128 with a modulo penalty lost two minutes to the old incumbent.

My forecast variant adapts width by near ties up to three times the nominal width. It ranks states using independently reachable subset sums over 24 future items, the existing accumulated score and penalties for open slots and outstanding twos. It keeps 20 slots. At fixed horizon and slot count expected time and trace storage scale as O(n times width). The three configurations in the reproduction script scored 10,245,626,489, 10,245,625,055 and 10,245,625,156 in 8.37, 23.80 and 31.17 s. They failed to beat the old incumbent alone.

The final search combined these traces, four adaptive runs and three prior beams. At each index in descending order, a path records the available capacity chosen before placement, using 100 to signal opening. Positive weights ensure existing groups have less than 100 remaining. Whenever two paths have identical sorted residual multisets they admit identical future actions and costs, so retain the cheaper history. Replaying a chosen action into any matching slot preserves all constraints. This finds the cheapest path using those recorded edges only. For P input paths with at most R open slots, time is O(n P R log(R+1)) with expected dictionary lookup and space O(n P + P R). The nine-path result saved another 18 and the tenth saved four more. Splicing took 3.46 s including file reads and validation, excluding input generation. The sample, 1k and 10k scores were 942, 115,262 and 11,271,422. The exact sample at 941 remains the preferred sample.

## Reproduction and checks

Run from the root with Python 3, assertions enabled, and clang++ with C++17. Timings are individual local measurements with concurrent tasks. For full generation run `sh research/lead/reproduce.sh`. Intermediate arrays are under ignored solutions/experiments directories. Existing beam and baseline files remain unchanged. For certificate checks alone run

```sh
clang++ -std=c++17 -O3 solvers/experiments/exact/bundle.cpp -o /tmp/santai-bundle
python3 -m validation.validate data/santas_list_capacities.json solutions/santas_list_capacities_splice.json
python3 -m unittest discover -v
```

The splice test includes an exact path for lengths 1–12 and requires the same optimum after recombination. The two beam drivers use seed 731 and adversarial cases. I validated all contributing full arrays from disk, reran the final splice to byte equality, and checked the promoted file with validation.validate. The verifier checks the sample proof, hashes, 200 seed-528 tiny oracle cases at three caps, full score and lower bound.
