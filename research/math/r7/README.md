# Round 7 · Aggregate threshold

## Proof

Use the [Round 5 reservation exchange](../../lead/r5/reservations.md) and [Round 6 waste proof](../../lead/round6.md), on exactly the same alphabet (2 or positive multiples of five up to 100), W=100 and L=3. In [levels.cpp](../../../solvers/experiments/math/r7/levels.cpp) choose threshold H in {3,4,5} and aggregate charge C between 3 and H. Tracked levels are 0 through H−1. Keep the existing ten-slot merge and trim rule separately in each. Thus a witness with excess e<H, slack s and outstanding credit r has a relaxed history of no higher charge, a lower estimate w of cumulative waste and a feasible remaining placement in the slots, with

    5 sum(slots) + 2 r + w = s + 100 e.

Slot merging preserves the sum and embeds all prior continuations. At trim separately minimize history cost and waste by credit among discarded states. Minimum waste maximizes residual sum. One synthetic slot of that size embeds every discarded continuation. Congruence follows from the equation for the minimizing state. At identical keys weight equality fixes w.

For e>=H keep just minimum history cost and minimum w independently by credit. An opening increases e by one before subtracting the current volume rise (0 or 1). Therefore entry occurs only from H−1 on an opening without rise. Charge C at entry or on staying, never exceeding actual e. Advance r,w with **both** reservation choices for uncovered twos, as in Round 6. While remaining aggregate, no feasibility test is needed. For every possible exit the old e must be H, a rise must occur and there can be no opening. Allow exit on every rise for each credit transition with nonnegative s+100(H−1)−2r−w, where s,r,w are updated. One slot of the floor of this numerator divided by five dominates all real remaining capacity in that witness, since we used at most its waste. The residue is fixed modulo five even across excess levels. Charge H−1 there. Multiply destination charges by four at index zero. This covers each witness without deriving any delay from a specific hypothetical history. Taking the minimum and adding the suffix volume bound gives a lower bound. No restriction on final group count applies.

Ten seven-bit slots and credit fit in an unsigned 128-bit key. A tracked sum is at most floor(499/5)=99. Per level at most K+4 states survive trim and at most 22(K+4)+6 attempts reach a destination before trim (ten distinct placements or an opening per reservation type, plus aggregate exits). The table has at least 64(K+8) cells. Excess cost is bounded by 5(n+3), waste by n and the total uses signed 64-bit arithmetic. Expected time O(nHK), space O(n+HK). No monotonicity across thresholds or caps is assumed.

## Commands

Run from the repository root with assertions enabled. Standard library only.

```sh
clang++ -O3 -std=c++17 solvers/experiments/lead/r6/shadow.cpp -o /tmp/r7base
clang++ -O3 -std=c++17 solvers/experiments/math/r7/levels.cpp -o /tmp/r7levels
python3 -m solvers.experiments.math.r7.run research/exact/r7/cases.json
python3 -m solvers.experiments.math.r7.matched research/exact/r7/cases.json
python3 -m solvers.experiments.math.r7.full
```

## Diagnostics

[Results](results.txt) show zero-based case ID, optimum then bounds and child CPU seconds in order Round 6 mode 2, (H,C)=(3,3),(4,3),(4,4),(5,4),(5,5). Seed 704 passed 50 validated exact comparisons. K=512 matched the sample optimum 941 and reproduced Round 6 in (3,3). [Matched trials](matched.txt) use 0.5 CPU seconds per variant, finishing the last case, repeating the same fixtures for timing only. Each row gives command suffix, completed count, CPU seconds including startup, bounds and number of trims per fixture. The base binary has no trim instrumentation, so use its identical (3,3) port for those counts. All variants finished all 18 within budget. Timings on these tiny cases are dominated by process and table setup.

At (4,4), 17 of 18 bounds improved, one tied. Case 3 has no cost-dependent trim in any variant. The bound moves from 145 to 166 by retaining e=3 while keeping charge 3 above it, then to 169 by charging 4 on the same graph. Here the second change isolates clipping because without trimming, reachable keys and minimum waste do not depend on cost. Case 4 similarly goes from 176 to 194 to 195 and retaining e=4 reaches 203 even with charge 4. Do not extrapolate these differences additively to pooled cases. Case 14 stays at 204 versus 217, with trims in every variant.

K=512 gained seven on the 10k prefix with (4,4), unchanged at 1k. (5,5) gave no further gain at either prefix and took more CPU, so only (4,4) advanced to K=2048. [Larger run](full.txt) reports n, variant, cap, mode or H and C, bound, CPU and wall seconds. Prefix gains at that cap were 5 and 30 respectively, at roughly 2.3 times Round 6 CPU. Compare full data with [Round 6](../../lead/r6/full.txt) at the same cap. This comparison uses greater CPU and more tracked levels. It does not establish superior efficiency at equal full-data runtime.
