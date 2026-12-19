# RD-005-R8 targeted pooling on canonical prefixes

The [fixed experiment](../../exact/r8/README.md) identified a lost 65-pound
placement following two other large placements on fixture 14. We tested
whether preserving the largest residual at selected trims transferred to
canonical data. This was a dynamic trim experiment. No full bound is claimed.

## Algorithm and proof

[anchor.cpp](../../../solvers/experiments/math/r8/anchor.cpp) uses the
[threshold-four proof](../r7/README.md) unchanged through generation of
discarded rows. For each excess and credit at a trim, bucket those rows by
the largest residual a, zero for no capacity. Independently minimize history
cost and shadow waste per bucket. At fixed slack, excess and credit the latter
maximizes total live units T by the Round 6 equality. Keep the two sorted
slots a and T−a. Any discarded row has one slot a and remaining sum at most
T−a, so a whole assignment to all other slots fits the second. Simulate
the same openings and reservation choices, with the earlier exact-fill
exchange if needed. The minimum past cost never overcharges this witness.
If a credit is unselected use the original one-slot pooling, also safe.
No inference about a required placement or the physical witness is needed
from the selection test. Aggregate exits retain the Round 7 rule. Inferring
a real largest residual merely from the fully pooled exit would be unsafe.

K remains the trigger threshold per level. A trim can leave up to K−1
strictly cheaper states plus 400 buckets (5 credits times at most 80 possible
largest slots, since physical slack is at most 399 pounds). The larger hash
table accommodates both incoming levels with up to 22 successors per state
and aggregate exits. Expected time O(n(K+400)) and space O(n+K+400).
A changed trim trajectory precludes any monotonicity claim.

The look argument 0 is control. With 5 use the maximum ordinary size in
the next five items of descending scan. Select the whole discarded credit
if some bucket has enough total space for this maximum but neither new
slot fits it. With 16 use instead the sum of items above 50 pounds in the
next sixteen steps. Select if T covers the sum, a cannot take even the
smallest of those items and T−a cannot take them together. These two tests
identify opportunities only.

## Reproduction

Run from the root with assertions enabled. A negative look in the driver
calls the Round 7 binary.

```sh
clang++ -std=c++17 -O3 solvers/experiments/math/r7/levels.cpp -o /tmp/math8base
clang++ -std=c++17 -O3 solvers/experiments/math/r8/anchor.cpp -o /tmp/math8anchor
python3 -m solvers.experiments.math.r8.run 5
python3 -m solvers.experiments.math.r8.run 5 1000,512,0 1000,512,5 10000,512,0 10000,512,5
python3 -m solvers.experiments.math.r8.run 16
python3 -m solvers.experiments.math.r8.run 16 1000,512,16 10000,512,16
```

Rows give n, K, look, bound, then (except for the original binary)
four triples for e=0 through 3 giving trim count, selected credit count and
extra buckets relative to one per selected credit. Final columns are child
CPU and wall seconds. Timings include process startup. Unit tests and
baseline harness passed. [Test 1](test.txt) and [test 2](test16.txt)
used the same seed 805, 50 exact subset comparisons with validated groups,
18 Round 7 fixtures at K=512, and the sample. Both strategies returned 941
on the sample. The first left case 14 at 204 while the second gave 208
against 217 exact.

[First batch](pilot.txt) and [second batch](cumulative.txt) both tied
control at 115220 (1k) and 11271123 (10k). At equal K=512 under a shared
1.5 CPU-second allowance per 10k run, control took 1.341, first 1.383 and
second 1.367 CPU seconds. These are near-matched single observations.
On 10k, control had 69, 7441, 9728 and 7554 trims by increasing excess.
The first strategy selected 21 credit buckets, all at e=0. The second
could never trigger. A histogram of the entire canonical input confirms
maximum 45, unlike the heavy adversarial cases. This second test therefore
only demonstrates the transfer failure of this specific synthetic trigger.
Stopped after two unproductive canonical batches without a full run.
CPU consumption including compilation, harness and tests estimated under
30 seconds. For future diagnostics prioritize mixed sequences restricted
to the canonical alphabet and cumulative 35–45 pound fits.
