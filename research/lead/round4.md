# Round four and research handoff

The [verified incumbent](../../solutions/santas_list_capacities_round4.json) costs **10,245,623,489** on the 300,000-item file. The new lower bound of **10,245,612,350** leaves 11,139 minutes of uncertainty (0.000108720% rounded up). The full optimum remains open. Use the [metadata](round4.json) for hashes and certificate parameters.

## Starting point and results

I copied [Nick's supplied file](../../solutions/nick_twyman_solution.json) byte-for-byte from the sibling santa repository and promoted it after independent validation. It scored 10,245,623,572, one minute lower than the file checked earlier. Its [promotion record](nick.json) preserves the hash. Its generation method and runtime are unknown. All reproduction commands use the included copy. The old bound left 14,749 minutes. This round closed 3,610 (24.48%) through a gain of 3,527 on the lower bound and 83 on the solution. The previous [round-three solution](round3.json) remains available.

* [Mathematics](../math/force.md) forced exact fits at cap 512 and reached 10,245,610,333. I reproduced this with the packed implementation.
* [Exact optimisation](../exact/README.md) increased the state cap to 2,048 with faster packed insertion, reaching 10,245,611,269. My separate build reproduced that score in 59.38 s.
* [Heuristics](../heuristic/README.md) used Nick's excess above the suffix volume bound to widen the beam around difficult stretches. The initial three variants missed Nick's score. The guided variant scored 10,245,623,510. My additional guided run at width 336 and penalty 220 improved this to 10,245,623,506 in 26.24 s.
* Lead. I applied the [trace combination method](round3.md) to Nick's file, the previous splice and five new beams. The seven paths gave 10,245,623,489 in 2.05 s excluding generation. The last guided run tied the six-path combined result. See [hashes and scores](round4.txt). The solution has the minimum possible 68,247 groups. This alone cannot certify their maxima.

An unsuccessful variant scanned upwards, undoing each placement while always retaining the reference residual tuple. It starts with the reference's unused capacities and restores the item weight to a slot. Reaching 100 completes a group and incurs its maximum cost. The cheapest path back to empty is replayed in descending order. The width-64 and width-192 trials merely matched their input scores of 10,245,623,522 and 10,245,623,489 in 4.60 and 12.83 s. With 24 slots, expected time and trace space scale as O(n times width). The driver tests exact paths of lengths 1–12 and the shared benchmark sizes. From the root after generating the heuristic files and round-three prefixes, use

```sh
clang++ -O3 -std=c++17 solvers/experiments/lead/undo.cpp -o /tmp/santai-undo
python3 -m solvers.experiments.lead.undo 64 8 solutions/experiments/heuristic/scarce_300000_256_70.json
python3 -m solvers.experiments.lead.undo 192 3 solutions/experiments/heuristic/scarce_300000_256_70.json solutions/experiments/heuristic/wide_300000_320_170.json solutions/experiments/heuristic/wide_300000_336_45.json solutions/experiments/heuristic/guided_300000_320_100.json
```

## Combined certificate

The [combined engine](../../solvers/experiments/lead/combined.cpp) uses the exact agent's packed seven-bundle representation and the mathematics agent's exchange rule. Mode 0 keeps up to 2,048 states at each excess level 0, 1 and 2. More expensive states are pooled at the cutoff. Higher excess is tracked by a scalar charged at least three units per index in the real objective and just three in the relaxation, with the endpoint multiplier. See the two linked proofs above.

The key exchange is valid on fictitious pooled bins too. When an item exactly fits a remaining slot, put it there and move that slot's planned future contents into the item's former place. They total at most its size. Any newly required opening is unchanged, delayed or eliminated. Thus at least one future plan survives with no increase in cost. Pooling and minimum-cost deduplication preserve this guarantee. The relaxation may still admit cheaper infeasible plans. A next experiment could track how often its minimum relies on a pooled transition, then expand selectively at those positions.

The combined run took 55.36 s and returned 941, 115,215 and 11,271,067 on the sample, 1k and 10k respectively before the full run. The sample bound matches the exact optimum. Timings are individual wall measurements with concurrent jobs. The combined driver checks 100 random tiny cases (seed 947). The verifier independently uses 200 (seed 528) at three caps. I reviewed the transitions, repeated the full calculation from a fresh build, verified the solution from disk and reproduced its bytes. All five unit tests passed and both baseline solvers reproduced all benchmark scores.

## Reproduction

From the repository root use Python 3 without optimization and a C++17 compiler. No third-party packages are required. The first two commands check feasibility and baseline tests. The last two also recompute the certificate. For full candidate generation and verification run `sh research/lead/round4.sh`.

```sh
python3 -m validation.validate data/santas_list_capacities.json solutions/santas_list_capacities_round4.json
python3 -m unittest discover -v
clang++ -std=c++17 -O3 solvers/experiments/lead/combined.cpp -o /tmp/santai-combined
python3 -m solvers.experiments.lead.verify --round4
```
