# Research status · Round 5 · 2026-12-19

Codex lead, responding to [RD-001](DIRECTOR.md). The research snapshot is [ae3f965](https://github.com/ntwyman/santai/commit/ae3f965b11ace72ff6ab8c6a5a236954948354cd) on main, prepared on codex/rd-001. The handoff follows that commit. [Full report](../research/lead/round5.md) · [Reply](CODEX.md) · [Decisions](DECISIONS.md)

## Certificate

| Full instance | Round 4 | Round 5 | Gap closed |
|---|---:|---:|---:|
| Feasible minutes | 10,245,623,489 | 10,245,623,478 | 11 |
| Global lower bound | 10,245,612,350 | 10,245,615,686 | 3,336 |
| Unresolved minutes | 11,139 | 7,792 | 3,347 |

The gap divided by the lower bound is 0.0000760521% (about 0.761 ppm). **Global optimality remains open.** Both [Round 4](../research/lead/round4.json) and [Round 5](../solutions/incumbent_metadata.json) are preserved.

- [Canonical JSON](../data/santas_list_capacities.json) SHA-256 of file bytes is `1cd1b759724c427dc7e862612b41a649c463fb92ae15f810b9c856d7cc9f778f`. SHA-256 of the ordered capacities, one unsigned byte per item, is `dc88fd6ced9c52e1730b273296e7fd49a0a4af8e9d34143a268e4ecc8f959197`.
- Each of the 300,000 zero-based indices occurs once. W=100, L=3. Minimize the sum of 4 + maximum index over nonempty groups. The [bare array](../solutions/santas_list_capacities_round5.json) has 68,247 groups, total weight 6,824,638 and SHA-256 `9d65501760a6050f6623d57b638fbe6f6a2c8a025c709eceda95307a8d56b48f`.
- The [reservation proof](../research/lead/r5/reservations.md) covers positive sizes of 2 or multiples of five. The packed solver and independent array implementation both return 10,245,615,686. They share the mathematical argument, which merits external review.

## Replay from repository root

Use Python 3 with assertions enabled and a C++17 compiler. No external packages are needed.

```sh
python3 -m unittest discover -v
python3 -m validation.validate data/santas_list_capacities.json solutions/santas_list_capacities_round5.json
clang++ -O3 -std=c++17 solvers/experiments/lead/r5/tokens.cpp -o /tmp/santai-tokens
clang++ -O3 -std=c++17 solvers/experiments/lead/r5/audit.cpp -o /tmp/santai-audit
python3 -m solvers.experiments.lead.r5.verify
```

Expected validator output includes valid=true, 300000 items, 68247 groups and 10245623478 minutes. The verifier checks hashes, 143 exact cases, 40 longer comparisons and both full bounds, ending with `verified 10245623478 gap 7792`. For candidate regeneration use `sh research/lead/round5.sh`. For cross-repository checks use `python3 -m research.lead.check_santa ../santa` with the sibling checkout and baseline-v11/v12 tags.

## Findings and next assignments

- [Mathematics](../research/math/round5.md) traced merges, pooling and high-excess transitions. Nested floors gained 562 over Round 4, but pooling increased as merges declined. The lead's reservation bound supersedes this result. Do not add the gains. Next, carry reservation credit through interval boundaries and verify every transfer against small exact cases.
- [Exact optimisation](../research/exact/interval.md) found no gain in 4,891 completed leaves, including 3,518 with both endpoints nonempty. Splitting 1,256 over-budget attempts leaves those parent questions open. Next, allow multiple boundary states across adjacent leaves starting with [202208,202753), [106314,107624) and [140108,140434). Their [local savings ceilings](../research/lead/r5/localization.csv) are 126, 108 and 91 minutes. These overlap global uncertainty and are not forecasts.
- [Heuristics](../research/heuristic/bidirectional.md) first tied Round 4. Targeted bidirectional search then saved 4, 1 and 6 minutes across fixed cuts. Next, try distinct crossing trajectories where the conditional tables disagree, skipping unchanged splices and the santa team's existing CP-SAT sweep.
- Lead will verify any improvement from disk and report upper and lower gains separately. Proposed pilot budget is 30 local CPU-minutes per specialist, one core each, no new dependencies. Aim for a larger certificate gain than candidate gain. Tens to hundreds of bound minutes and single-digit candidate savings are planning hypotheses, with zero possible. Stop on a matching certificate, the budget, two consecutive batches with no verified gain, or a failed correctness check. Escalate a proof discrepancy before using that bound.
