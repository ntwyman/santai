# Round 10 independent physical-state challenge

Run `python3 -m solvers.experiments.exact.r10.reference` with assertions enabled.
The [checker](../../../solvers/experiments/exact/r10/reference.py) imports the
[math specialist's independent bound](../../../solvers/experiments/math/r10/counts.py).
It uses W=100, L=3 and the original order of each fixture.

Scan from highest index to zero. Keep sorted residuals, including zeros,
for every group opened so far. For each item, try every distinct fitting
residual and a new group. Only an opening at i costs i+4. Indices in the
future scan are all smaller, so an identical residual multiset permits
identical continuation costs. Retaining only minimum cost per key is exact.
For peak layer size M this direct implementation takes O(n³ M log(n+1))
time and O(n M) space excluding subset validation. M can grow exponentially.

The checker recomputes Q and U from actual bins before and after each
transition. The floor decrease is at least floor(x/t) on an existing bin.
A fresh bin contributes exactly floor((100−x)/t). Capping by the floor of
total free capacity divided by t preserves an upper bound. Coordinatewise
upper bounds remain upper bounds after applying each update with the
witness's own opening decision. Keeping a cheaper cost at identical upper
bounds never requires these ceilings to be simultaneously attainable.
While aggregated, a volume rise can leave the true excess at least four
without opening. The abstract stay is still possible via the opening branch,
which retains the same clipped charge and forgets geometry. Every real
exit to three is covered by the other branch resetting all ceilings.
No slot-level exact-fill exchange is imposed on this argument.

[Results](results.txt) cover all 4⁵ sequences over {2,35,40,45}, 60 seed-1007
length-eight cases and three constant sequences. The subset optimum and
physical solver agreed on all 1,087. There were 141,040 transition checks
at each threshold, including 3,660 entries and 1,212 exits. Three tiny bounds
fell strictly short of optimum. All were valid. On the eleven [Round 9
fixtures](../r9/README.md), rescoring the saved feasible groups matched their
proved optimum. Cardinality matched five optima, beat eight recorded H4
controls, tied two and lost one. Use the maximum of individual valid bounds
on the same instance. These fixture gains have no additive global meaning.

Local replay took 0.412 CPU seconds. Initial 24 tests and baseline harness
passed in temporary output paths. Total specialist CPU under four seconds.
No full-instance bound run.
