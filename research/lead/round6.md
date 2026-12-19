# Round 6 · RD-002

The [Round 5 partition](../../solutions/santas_list_capacities_round5.json) remains the incumbent at 10,245,623,478. Two implementations of the new lower bound give **10,245,616,218** on the same 300,000 items. The difference is **7,260 minutes**, about 0.709 ppm. Of the previous 7,792-minute gap, 532 minutes closed from below and zero from above. Full optimality is open. See the [previous](round5.json) and [current](../../solutions/incumbent_metadata.json) certificates.

## What the relaxation used

I instrumented one cheapest history of the Round 5 calculator, propagating counters on every improving predecessor and selecting one minimizer on ties. At a pool the counters follow a cheapest discarded history of the appropriate credit. Ties can change the diagnostic counts. The [full trace summary](r6/trace.txt) at K=2048 shows **zero** ten-slot merges, 251 state pools and 692 entries into and exits from aggregate excess. Pools restored 1,015 pounds relative to their selected predecessors. The path bought 3,353 five-pound reservations. These are relaxation events on a fictitious path. They need not describe any actual partition or identify individual losses. In particular a 62-pound global cap on waste would be unjustified without a proof that every optimum uses the minimum group count.

## Proof of the new global bound

Use the [reservation equivalence and exchange](r5/reservations.md) with exactly its input assumptions. Reverse-scan original indices. Let s denote original suffix volume slack, e excess over the volume group count, r outstanding prepaid deliveries, and w a lower estimate of cumulative waste in pounds. Every five-pound reservation pays one irrevocable pound since it covers at most two twos. Ten-pound reservations pay zero. The residual slots are measured in five-pound units. For a real reservation path, and for the tracked relaxed states, the invariant is

    5 sum(slots) + 2 r + w <= s + 100 e.

Start with zero debt. A covered two consumes one credit. On a new two choose either a five-pound placement with one remaining credit and increment w, or ten pounds with four credits and unchanged w. Other items leave r and w unchanged. Each step preserves the inequality by subtracting the actual item weight from physical slack and adding 100 for any opening. Combining residual slots preserves the sum. The exact-fit exchange leaves the sequence of reservations unchanged, delaying or deleting openings without increasing any suffix count.

For a fixed excess and credit at overflow keep all states cheaper than the Kth cost across that excess. Among removed states of each credit independently minimize past cost and w. Restore one fictitious slot of size floor((s+100e−2r−min w)/5). Its capacity is at least every discarded residual sum. The simulated future plan of any discarded state still fits. Separately taking the minimum cost can only reduce past charge. At identical keys both minima are safe for the same reason.

When e reaches three or more, keep five aggregate entries, one for each r, independently minimizing charge and w. Charge just three units per step remaining there. Update credit and waste exactly as above even when individual residuals are forgotten. A transition back to two needs a volume rise and no opening. Allow a fully pooled slot using the new credit and minimum waste, at charge two. Negative available capacity cannot support the witness and is excluded. All destination charges at index zero are multiplied by four. This covers every witness continuation even though the minima may come from different histories. A minimum path in this relaxation therefore lower-bounds the unrestricted objective after adding the volume bound. Nothing restricts the actual terminal group count.

[Packed calculator](../../solvers/experiments/lead/r6/shadow.cpp) mode 2 carries w explicitly. [Array audit](../../solvers/experiments/lead/r6/audit.cpp) obtains the same answer without a waste field in tracked states. There is equality in the invariant for this mode since s+100e−2r−w is divisible by five at initialization and every transition, including the minimum over wastes of the same residue. The audit therefore pools to the largest removed live sum and derives aggregate entry debt by subtraction. Both have expected O(nK) time, O(n+K) space and signed 64-bit objectives, with the Round 5 packing limits. With a two and zero credit there are at most two reservation choices. The five aggregate entries add at most six successor attempts per destination level.

## Experiments and stopping decisions

- [Lead ablations](r6/pilot.txt) used the same K=512 threshold policy. Forgetting waste and credit in the aggregate and keeping waste only at ordinary pools both gave 10,245,613,497. Retaining both through the aggregate gave 10,245,613,614, up 117. Pool times can change, so this is an empirical comparison. The production [K=2048 run](r6/full.txt) used 85.43 CPU seconds and 91.76 wall seconds. Independent audit used 103.34 CPU and 114.73 wall seconds. Both returned 10,245,616,218. Sample, 1k and 10k gave 941, 115232 and 11271211. Tests included 83 seed-6002 exact cases, 100 seed-6102 exact checks and 50 longer cross-checks.
- [Mathematics](../math/r6/signature.md) kept two residual pools by credit and largest slot. K=512 was 16 minutes weaker than control at similar CPU. The pilot-adjusted K=440 was 387 weaker. Stop after both losses.
- [Exact](../exact/r6/README.md) retained 20 endpoint classes and allowed arbitrary crossings. Bounds in the three nominated intervals rose from 105, 209, 81 to 115, 227, 87. The local ceilings are now 116, 90, 85. Linking the middle cut improved one split by two minutes but failed to beat direct calculations. These numbers cannot be added to the full certificate.
- [Heuristics](../heuristic/r6/README.md) changed hundreds of internal cuts. Direct windows tied and expanded windows lost. Both stopped without promotion.

Each pilot stayed below 30 CPU-minutes per specialist. Specialist sessions hit a quota interruption after producing results. The lead completed integration, reran both primal batches and independently checked the global proof. No automatic extension. Next proposal for director review is to keep a lower bound on how long a witness must remain at high excess, using the next volume rises and the credit schedule. Establish continuation coverage before testing.

## Replay from the root

Run `sh research/lead/round6.sh` for tests, disk validation and both full implementations. The following commands reproduce the additional diagnostic and ablation runs. Use Python 3 with assertions enabled and a C++17 compiler. A pilot row contains n, cap, mode, lower bound, child CPU seconds and wall seconds. Trace rows include event counts before the bound.

```sh
for s in trace shadow audit; do
    clang++ -std=c++17 -O3 solvers/experiments/lead/r6/$s.cpp -o /tmp/r6-$s
done
python3 -m solvers.experiments.lead.r6.pilot 2048 trace
python3 -m solvers.experiments.lead.r6.pilot 512 0 1 2
python3 -m solvers.experiments.lead.r6.pilot 2048 2
```
