# RD-008-R11 · 2026-12-19

Local standalone objectives only. All scans descend in original order.
The archived plans passed python3 -B -m research.lead.check_v14.
The following are minima, with one sufficient trim coordinate (local i,e).

|case|archive and exact E|clip C|aggregate A|trim T|R7 K2048|single trim only|
|---|---:|---:|---:|---:|---:|---|
|s23-0|1372|1372|1372|1371|1371|1371 at (60,1)|
|s29-10|2738|2738|2738|2736|2736|2736 at (22,1)|
|[167911,168014)|1454|1454|1439|1432|1432|1432 at (80,2)|

E uses the [exact reservation and exchange argument](../r5/reservations.md)
with unlimited slots and levels. The same transformations preserve or reduce
clipped charges since they never increase suffix counts. C charges min(e,4)
without changing geometry. M merges two smallest on slot eleven. M and CM
matched E throughout. A includes clipping, discards geometry at four and
allows a pooled exit on a volume rise. AM matched A. T pools the inclusive
high-cost tail by credit at frozen ATMc control cuts, taking minimum waste
and cost separately. ATMc agrees with the original packed calculator.
All non-control diagnostic variants prune if accrued excess plus the
minimum future charge assuming no new openings exceeds the verified plan
excess. This is exact for E and C. For pooled variants it can remove
expensive waste donors, so interpret these as specified counterfactuals.
ATM still reproduced every control. State counts can grow exponentially.
The 350k layer guard did not fire in diag.txt or single-trim runs.

Thus pooling alone suffices for each full deficit. Removing pooling leaves
zero loss on both slices and 15 on the block in AM. In A a minimizing
block path enters at 80 and exits at 79, skipping any interior stay.
The archived physical plan instead has e=1 at 80 and zero at 79.
The aggregate loss overlaps the trim loss. Reservation/exchange alone
lost nothing. These tests establish sufficiency, not uniqueness. Discard
the optional except rows in events.txt. The mode parser matches the c in
except, inadvertently enabling control behavior. ATMexcept repeats control
and Texcept hits the layer guard (-1). No exclusion claim or retry.

In diag.txt and events.txt the header carries the archive optimum, packed
control and nonzero physical excess pairs. Rows give mode, score, peak
layer, CPU seconds and a minimizing trace. Each token ends with one excess
digit and an action after the local index. o opens, f fits, u spends credit,
a enters, s stays, x exits, m merges and p marks pooling instead of the
underlying action. Zero levels omitted except pooling.

## Independent physical bound

For every actual history keep a state at its excess with cost no higher
and descending ranks at least its residuals, padding with zeros. Initially
empty. An opening inserts 100-x. A fit subtracts x at the witness rank,
which is eligible by dominance. Equal ranks give identical sorted results.
Sorting preserves dominance because each threshold count stays at least
as large. All choices including openings remain available. Physical slack
S = 100(b+e) minus scanned weight is known independently. Rank j cannot
exceed floor(S/j) or 100, and positive ranks number at most min(S,b+e).
Applying these caps preserves every witness. Merge all states at or above
the Kth cost by rankwise maximum and minimum cost. If the result already
exists below the cut its cheaper copy suffices.

At e>=H retain the least charge and allow staying for H units. Only a
volume rise can return to H-1, where the universal capped vector covers
every exit. Multiply charges at zero by four. Adding the volume base
proves the bound by the suffix identity. No reservation coupling. For
positive canonical sizes and fixed H=4 there are at most D=399 ranks.
Expected time O(n H K D²) with hashing and selection, working layer space
O(H K D²) including successors. The tiny reference raises H above n and
keeps all states, so its vectors are physical.

All 4096 length-six words over 2,35,40,45 matched subset optima in reference
mode and passed four bounded checks including H=1. Two deterministic batches
then stopped. Logs give case, R7 cap/value/child CPU seconds, envelope
cap/value/solver CPU seconds (R7 includes startup). R9 synthetic cases 1
and 2 improved by four and one at cap eight. No real fixture improved.
At closer CPU costs cap 56 trailed R7 cap 512 by 59, 196 and 477 minutes
on 1k/4k/10k, taking 0.129/0.606/1.553 versus 0.123/0.490/1.222 seconds.
Cap 128 also lost all three. Independent rank maxima admit incompatible
placements. Pause this approach. A future test could retain a union of
incomparable rank envelopes at the three identified cuts before considering
any prefix run. No full run or global change.

## Reproduction from root

    python3 -B -m unittest discover -v
    d=$(mktemp -d)
    python3 -B -m benchmarks.run_benchmarks --output "$d/results.json" --solutions "$d/sol"
    python3 -B -m research.lead.check_v14
    python3 -B -m solvers.experiments.lead.r11.run
    python3 -B -m solvers.experiments.lead.r11.run --events
    python3 -B -m solvers.experiments.lead.r11.pilot
    python3 -B -m solvers.experiments.lead.r11.pilot --matched

Outputs in order after validation are diag.txt, events.txt, pilot.txt,
matched.txt. Single lead only. CPU seconds including compilation were
10.11, 6.57, 8.35 and 6.34 respectively. Tests and baseline took about
three CPU seconds combined. 27 tests passed. Full first/best fit reproduced
10,262,545,196 and 10,262,795,935. No randomness or new dependencies.
