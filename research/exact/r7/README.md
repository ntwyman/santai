# RD-004 exact oracle and matched clipping experiment

Bauhaus's twelve arrays were unavailable at check-in. These are our own
deliberately adversarial instances, generated with seed 7004. Reproduce
from the root with assertions enabled (Python 3.15 on the test machine).

```sh
clang++ -std=c++17 -O3 solvers/experiments/lead/r6/shadow.cpp -o /tmp/ora7shadow
python3 -m solvers.experiments.exact.r7.generate
python3 -m solvers.experiments.exact.r7.trace
```

The 11 unit tests and baseline harness passed in the isolated worktree
(full first fit 10,262,545,196). The trace and 36 C++ reference checks
used 0.26 CPU seconds, 0.28 seconds elapsed. Including compilation, tests,
generation and exploratory checks, well below 15 CPU minutes.

## Exact oracle

[cases.json](cases.json) lists sizes a in original order and full optimum opt
for each synthetic instance, W=100, L=3. IDs are zero-based. Each size over
50 mandates a distinct group. Every smaller item precedes the last large item
and all fit in its group together, even reserving five pounds per pair of
twos (round up the number of pairs). The script verifies this and validates
the actual partition. Thus the count of large items in *each suffix* is a
simultaneously attainable lower bound on groups opened there. This proves
optimality for the original objective and also with each suffix count capped
at ceil(suffix mass / 100) + 3, by monotonicity. Suffix zero counts four times.
The latter exact optimum isolates charge clipping without changing paths,
pooling or state retention. The repository subset solver agrees through n=12.
The analytic oracle takes linear time and space.

## Diagnostic

[paths.json](paths.json) follows the same order. Each path scans descending
indices. The exact path records [index, excess, credit, cumulative actual
reservation waste], with no relaxed transitions. Excess above three is clipped
only when evaluating clip. Each cap records lb and a minimizing path with
[index, charged excess, credit, cumulative pair reservations, shadow waste,
action]. A pair reservation wastes one pound, distinct from unused terminal
credit. For relaxed paths the reservation count tracks choices along that
history, without asserting physical feasibility. The aggregate charges three
on enter and stay, two on exit. A +pool flag denotes layer pooling.
The Python implementation mirrors mode 2 on these fixtures, with sorted
residuals, independent shadow minima and path copies. All scores agree with
shadow.cpp. For cap K the diagnostic costs O(n K (n + log K)) time
and O(n K) space with fixed slot and credit limits, excluding subset checks.

Across the 18 separate fixtures, clipping alone loses 222 minutes. Allowing
relaxed histories at K=512 loses another 408 against the exact clipped
oracle. Seventeen minimizing paths use aggregate exits without any pool or
slot merge. Case 14 uses pooling alone. In case 0 the true excess never
exceeds three. The relaxation enters at index 1 and immediately exits on a
volume rise at index 0, saving four minutes despite every live residual
being smaller than 55. Merely correcting clipped charges cannot fix that exit.

At K=4 the gap relative to the clipped oracle is 532. All six mixed fixtures
(IDs 12–17) have pool-only minimizers in this run. No recorded path shows
a shadow discount relative to its own reservation count. Cap changes can
change which histories survive, so these differences do not estimate an
additive pooling penalty. The heavy-item bias favors aggregate refinements.
None of these totals transfers to the supplied full instance.
