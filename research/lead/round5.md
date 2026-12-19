# Round 5 — locating the gap and improving the certificate

**The full optimum is between 10,245,615,686 and 10,245,623,478 minutes inclusive.** The remaining 7,792 minutes are at most 0.761 parts per million of the optimum. This is a certificate of proximity. Full optimality is open.

| Minutes | [Round 4](round4.json) | [Round 5](../../solutions/incumbent_metadata.json) | Gap closed |
|---|---:|---:|---:|
| Feasible score | 10,245,623,489 | 10,245,623,478 | 11 |
| Lower bound | 10,245,612,350 | 10,245,615,686 | 3,336 |
| Difference | 11,139 | 7,792 | 3,347 (30.05%) |

The [old partition](../../solutions/santas_list_capacities_round4.json) and its original certificate are preserved. The [new partition](../../solutions/santas_list_capacities_round5.json) is a bare array. Both have 68,247 groups, 300,000 distinct indices and total weight 6,824,638 on the canonical input whose SHA-256 starts 1cd1b759724c. Full hashes are in the linked metadata. Original baseline scores and all five unit tests reproduced.

## Lower bounds

1. The [mathematics investigation](../math/round5.md) traced the old cheapest relaxed path, then retained 12 residuals and targeted 40,663 positions for higher state limits. It preserved earlier cumulative inequalities. Merges fell from 3,195 to 143 while pool events rose from 812 to 1,408. This lifted the bound by 562 minutes to 10,245,612,912. Events identify where a relaxation was used. They do not measure the cost of each use.
2. The lead's [reservation proof](r5/reservations.md) exploits the data alphabet. A group can reserve five pounds for up to two twos, or ten pounds for up to five. The proof orders these reservations without making any opening earlier. This permits exact representation before relaxation in five-pound units, retaining a count of prepaid deliveries. Ordinary batching into consecutive fives would exclude solutions, so allowing both choices matters.
3. With cap 512 this gave 10,245,613,497. The separate waste accounting variant at the same cap lost eight. At the inherited cap 2,048 the reservation calculation reached 10,245,615,686 (39,840 above the volume bound). I used the strongest single lower bound. The gains of alternative relaxations overlap.

The packed and independent array implementations returned 941, 115,230, 11,271,189 and 10,245,615,686 on sample, first 1k, first 10k and full data. Full runs took 88.37 and 86.29 seconds respectively. The sample matches its proved optimum. Measurements in this round are single local wall runs, sometimes concurrent. No data was sent elsewhere.

## Fixed boundaries and bidirectional search

The [exact investigation](../exact/interval.md) tried nonempty endpoints and larger intervals. The first subdivision left 597 over budget. In the separate recursive pass 1,256 of 6,147 attempts exceeded the state budget and were split. Its 4,891 completed leaves cover the full instance, 3,518 with both endpoints nonempty. The longest leaf contains 103 items. I repeated the 160 oracle tests and the recursive pass, matching all [rows](../exact/refine_rows.txt). No completed leaf admits an improvement with **those fixed endpoints**. The larger unresolved parents have no such certificate.

The [heuristic investigation](../heuristic/bidirectional.md) joined independently generated paths from both directions inside windows. The first pass tied Round 4. Targeting high-pressure windows, keeping low twos explicit and permitting a free final residual distribution yielded 941, 115,260, 11,271,420 and 10,245,623,478. I reproduced the winning full partition byte-for-byte (22.30 s original, 24.47 s replay), checked every index and weight and independently summed the maxima.

The two partitions differ at 5,819 residual cuts, including 59 fixed cuts from the recursive pass. Only three contiguous runs of changed cuts contribute a nonzero net saving. A cut i means the point after indices i through 299,999 have been processed. The ranges below are half-open in cut coordinates.

| Changed cuts | Saving | Crossed fixed cuts |
|---|---:|---|
| [23571,23633) | 4 | 23585, 23608, 23629 |
| [167935,168013) | 1 | 167968, 167991 |
| [283781,283858) | 6 | 283797, 283827, 283857 |

Every gain crossed an endpoint held fixed in the exact experiment. This explains why its local proofs and the new candidate are consistent.

## Forward and backward localization

I reproduced all 1,774 zero-residual cuts of Round 4, excluding the initial empty state. Including the incomplete low end gives 1,775 intervals. These are reference coordinates only. Every competing partition can carry arbitrary feasible residuals across them.

[The conditional table](r5/matrices.txt) has one row per interval [l,h), stored as h, l and four costs in low-low, low-high, high-low, high-high order. Low means actual excess zero or one and high means at least two. It charges suffix excess for cuts h−1 down through l, including the loading multiplier at zero. At h the suffix volume is divisible by 100. If the starting excess is one, pool its 100 free pounds into a fictitious empty bin and defer opening that bin until first needed. This makes a zero-excess start a valid relaxation of both low cases. For high starts use 200 pooled pounds at two or the aggregate state at three or more. These choices cover every possible true interval plan, including bins that straddle a cut.

The seven-slot engine then applies the exchange and pooling proof. A simulated endpoint y never exceeds the corresponding real excess. For a low destination minimize over y less than two. For a high destination add max(0,2−y) times the endpoint weight before minimizing, since this much of the real last charge remains unpaid. Early termination at the reference interval excess plus ten just truncates a nonnegative lower bound. In 100 tiny random cases (seed 125) each cell was checked against every reachable pair by unrestricted DP. The matrix calculation took 99.52 seconds.

The [analysis](../../solvers/experiments/lead/r5/analyze.py) sweeps towards lower indices, adding matrix costs by minimum over incoming classes, then lifting each destination by the corresponding independently proved cumulative floor. The opposite sweep starts at zero cost at index zero and takes the minimum of each outgoing cost plus its continuation. Joining these through an interval gives a valid bound on total excess. An unconstrained interval lower bound is the smallest of its four cells. Subtracting this from the new incumbent's excess in that interval bounds the possible local saving even if other boundaries move.

* The backward sweep alone gives 35,364 excess minutes. The forward sweep with nested floors gives 37,066. These are weaker than the global reservation result of 39,840.
* [The localization table](r5/localization.csv) proves that 668 intervals cannot save any excess minutes. In the other intervals the local limits sum to 12,340, exceeding the 7,792 global gap because their most favorable boundaries need not agree. These are upper limits on potential savings, not a decomposition of the true error.
* The 100 largest limits account for 4,493 of the 12,340. The largest three are [202208,202753), [106314,107624) and [140108,140434), with limits 126, 108 and 91. The next proof attempt should retain reservation credits at these cuts and price transitions between those credits. This tests a specific information loss without requiring that any boundary be empty.

In the CSV, forward values end at h, backward values begin at l, and through_lb includes the entire interval and both sides. Values are excess minutes above volume. The 10^12 sentinel denotes an impossible initial high state. Event counts refer to the refined 12-slot traceback. The matrix pass uses O(n K) expected work and O(n+K) storage at fixed capacity and slot count. The independent first experiment [b2048_3.txt](r5/b2048_3.txt) charged the upper cut instead, yielding 34,312. It is superseded by the conditional calculation.

## Reproduction

From the repository root use Python 3 with assertions enabled and a C++17 compiler. Run `sh research/lead/round5.sh` for candidate generation and both certificate engines. To verify the saved result alone run

```sh
python3 -m unittest discover -v
python3 -m validation.validate data/santas_list_capacities.json solutions/santas_list_capacities_round5.json
clang++ -O3 -std=c++17 solvers/experiments/lead/r5/tokens.cpp -o /tmp/santai-tokens
clang++ -O3 -std=c++17 solvers/experiments/lead/r5/audit.cpp -o /tmp/santai-audit
python3 -m solvers.experiments.lead.r5.verify
```

To reconstruct the auxiliary nested proof and localization (Clang or GCC with 128-bit integers), use the following. The saved trace fixes the targeting mask across compilers. The optional first block experiment also needs the three Round 3 splice diagnostic JSONs in solutions/experiments/lead.

```sh
clang++ -O3 -std=c++17 solvers/experiments/math/floors.cpp -o /tmp/santai-mfloors
clang++ -O3 -std=c++17 -DSLOTS=12 solvers/experiments/math/floors.cpp -o /tmp/santai-mwide
python3 -m solvers.experiments.math.floors
python3 -m solvers.experiments.lead.r5.certify --record
clang++ -O3 -std=c++17 solvers/experiments/lead/r5/matrix.cpp -o /tmp/santai-matrix
python3 -m solvers.experiments.lead.r5.matrix
python3 -m solvers.experiments.lead.r5.analyze
```
