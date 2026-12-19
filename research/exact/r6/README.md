# Credit-sensitive interval prices, RD-002

Pilot for the three coordinates selected from [Round 5 localization](../../lead/r5/localization.csv). Run in a scratch worktree at repository root.

```sh
clang++ -std=c++17 -O3 -Wall solvers/experiments/exact/r6/price.cpp -o ./price
python3 -u -m solvers.experiments.exact.r6.pilot
```

The [calculator](../../../solvers/experiments/exact/r6/price.cpp) extends the Round 5 token DP. [Driver](../../../solvers/experiments/exact/r6/pilot.py) validates the saved incumbent, prints the raw input SHA-256, and checks 83 cases (seed 645, three adversarial plus 80 random). For each, unrestricted DP on actual slots and credits tests the matrix against all reachable endpoint pairs for a random interval. Whole-instance unrestricted optimum is checked against exact_small and its validated witness. All 83 passed. The five unit tests and eight baseline scores reproduced.

## Proof and scope

For any unrestricted reservation plan, label each reverse-scan boundary with excess e (open count less original suffix volume bound) and remaining credit r. Use class 5 min(e,3)+r. There are 20 classes. Prices apply to unrestricted reservation plans with these classes, not to an arbitrary real plan assigned an assumed credit. By [reservation ordering](../../lead/r5/reservations.md), every real plan has a reservation plan with no larger count at any suffix. Consequently the unconditional minimum of the price table bounds excess on this interval for every real plan. All boundaries remain free.

For [l,h) the input state is at h and the output at l. Charge the excess at h−1 through l, weighted by four at index zero. Original sizes above h determine slack s at the incoming boundary. Permit any pooled start of the indicated credit and low excess with floor((s+100e−2r)/5) five-pound units, which suffices by the reservation invariant. Negative available weight is impossible. For e≥3 start directly in the aggregate with that credit. Each row is computed separately, retaining ten slots and trimming at 2,048 states per explicit excess. Each trim pools by credit as in Round 5. Keep separate aggregate minima per credit. In the aggregate update credit exactly (a two spends one if possible or starts either reservation, every other item leaves it unchanged). Permit staying at aggregate charge three and returning at charge two only when volume rises, restoring the largest possible pooled slot for that new credit.

Along a witness continuation every relaxation preserves its credit schedule and never increases its count, because exact-fit exchange delays or removes openings without changing the reserved item sequence. So simulated terminal excess y can be below the real reservation endpoint class e. When y≤min(e,3), the last charge underestimated by at least min(e,3)−y, times the endpoint weight. Add that difference at output and minimize over compatible simulated levels. The aggregate terminal can cover only the high class. An unreachable cell uses 10^9 as infinity.

At midpoint m also compute separate prices R on [m,h) and L on [l,m). For fixed outer classes a,b, minimize R[a,z]+L[z,b] over all twenty middle classes z. The real reservation path's middle class is among them. Take cellwise maximum with the whole-interval lower bound before minimizing over outer classes. Thus even if changing a cut or cap weakens a relaxation, the combined certificate cannot decrease. The linked halves do forget slot shapes. No requirement to use the incumbent's middle or outer residuals is introduced.

Expected time per matrix O(20(n+K(h−l))) with fixed slot count, average hashing and selection, including suffix slack scans. Working memory O(n+K) plus tables. No candidate generation. No addition of local limits to the accepted global lower bound.

## Measurements

[Rows](results.txt) list l, m, h, incumbent excess, direct minimum, independently minimized halves sum, linked halves minimum, minimum of cellwise maximum, number of finite linked entries stronger than direct, elapsed seconds and child user CPU seconds. [Matrices](prices.json) are in class order above, with incoming rows and outgoing columns.

Direct conditional tables imply unconditional interval bounds 115, 227, 87 versus earlier 105, 209, 81. The corresponding local savings ceilings are 116, 90, 85. Linking the two halves improved the independent halves by two in the second interval only. It did not beat the direct minimum or improve any finite direct price. Further fragmentation without richer boundary information looks unattractive. The result neither proves the incumbent optimal on these windows nor tightens the published global certificate by itself. Prefer selective slot retention over additional midpoint cuts.
