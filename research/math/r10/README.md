# RD-007-R10 · Joint physical cardinality ceilings

From the repository root, run `python3 -m solvers.experiments.math.r10.run`
with assertions enabled. The [calculator](../../../solvers/experiments/math/r10/counts.py)
uses original order, W=100, L=3 and the positive alphabet 2 and multiples of
five through 45. It makes no assumptions about the number of final groups.

## Proof

Fix any feasible partition and scan descending indices. Let b be the number
of volume bins (ceiling of suffix weight divided by 100), e the number of
opened groups less b, and s the current physical free space 100(b+e) minus
suffix weight. For each t in 35,40,45 store an upper bound on the physical
sum Q_t of floor(r/t) over current residuals r. Initially e and all ceilings
are zero. A new group for item x increases Q_t by exactly floor((100−x)/t).
Otherwise the decrease floor(r/t)−floor((r−x)/t) is at least floor(x/t).
Use these respective updates on all three ceilings with the same opening
choice. For example opening on 35 adds one unit at t=40, improving on the
director's safe allowance of two. Negative updated ceilings are impossible
for a physical witness. Intersect each with floor(s/t) since flooring each
summand first cannot increase the total.

Track e=0,1,2,3 separately. Increment e by the opening indicator less the
increase in b, skipping negative e. At e>=4 forget the ceilings and store
one aggregate charging four. A witness can only return to tracked levels
on a volume rise without an opening from e=4 to e=3. Allow a return on
every rise with all ceilings reset to floor(s/t) at destination e=3. Always
allow staying aggregate. In the code the aggregate self-loop is available
through the opening branch even on a rise. This branch encodes any actual
stay, irrespective of opening choice. Only the destination charge matters.

Use [the suffix identity](../../lower_bounds.md) to charge b+min(e,4) after
each transition, quadrupling at index zero. Each physical witness has a
path of no higher cost by the inequalities above. At identical keys future
relaxed transitions coincide, so retaining just the cheaper past history
is safe. The minimum total underestimates or equals the unrestricted optimum.
No exact-fill exchange or fictitious slot counts enter this argument.
The bound stands independently. Combining it with H4 by forcing cardinality
constraints on a transformed witness would need an additional joint proof.

Since tracked slack never exceeds 399, at most
4 × 12 × 10 × 9 + 1 keys occur per layer. Expected time O(n) and auxiliary
space O(1) for the fixed alphabet and threshold, with dictionary hashing.
The small physical reference instead enumerates all distinct residual
multisets, taking exponential resources in the worst case.

## Outcome and stop

[Results](results.txt) first check 68 tiny optima using exact physical
residual DP, subset DP and validated reconstruction (seed 1007 plus four
adversarial cases). Fixture columns are ID, length, volume, joint bound,
[Round 9 control](../../exact/r9/results.txt) and optimum. Eight of eleven
improve on control, five reach optimum. Fixture 9 is one worse and two tie.

Final rows show length, volume, joint bound, Round 9 K=512 control, CPU and
wall seconds. The 100 row is the sample. At 1k/4k/10k gains over volume
were 44/169/511, still 85/308/760 below the controls. No full test or global
gain justified. Stop here. A next question is whether local physical
constraints can be combined by joint tracking of opening schedules without
exact-fill exchange, preserving the same physical witness for both bounds.

The script took about 0.63 CPU seconds (0.64 wall). Baseline harness used
temporary output and all 24 repository tests passed. Pilot including setup
remained below 30 CPU seconds.
