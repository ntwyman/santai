# Tracking tight suffixes

Run `python3 -m solvers.experiments.math.tight` from the project root. Deterministic, no seed. The harness reads benchmark rows, checks SHA-256 against canonical data, validates saved first-fit partitions and checks both caps 1 and 32 against independently validated exact solutions on every sequence of lengths 1–6 over {0,2,3,5}, W=5 and L=n mod 4. All 5,460 passed.

## Proof

Assume the repository integer model with positive W, nonnegative L, nonempty input, and sizes in [0,W]. Use B and N from research/lower_bounds.md with both zero at the empty suffix. In descending order, B increases by one at the first item and whenever the item exceeds the previous slack (B times W minus suffix weight), otherwise it stays constant. Incrementing B at i contributes i+1+L to the original bound. The remaining objective is a sum of nonnegative excesses N−B, weighted 1 except at index zero where the weight is 1+L.

Compute a shortest path for a relaxation of this excess. Initially there is one tight state with empty residual tuple and cost zero. For every partition we maintain the following invariant.

* If N=B, there is a tight state whose tuple consists of sums over disjoint bundles of the actual suffix groups' residual capacities, ignoring zeros, with cost at most the excess so far. Residuals count only items already scanned.
* If N>B, the loose state has cost at most the excess so far.

A tight-to-tight step must open a new group exactly when B rises, since adding one item can increase N only by starting its group. In that case append W minus the new size to the tuple. Otherwise the true item fits in an existing group, hence also in its bundle, so try subtracting its size from each distinct sufficient bundle. Zero sizes leave the tuple unchanged on a nonopening step. Sorting and dropping zeros preserves the invariant.

Loose-to-tight requires a B increase since N never falls. Allow a single bundle of all current slack then. To be loose allow any predecessor and charge one weighted unit, possibly too little but never too much. All tight steps charge zero. Keep minima for identical states. When more than K tight tuples arise, replace all of them by one bundle of all slack at the minimum tight cost. This further merging still satisfies the invariant. Induction proves that the final minimum plus the original bound is valid. No optimality inference follows from a positive gap.

Slack is below W after positive suffix weight and at most W even for all-zero suffixes. For cap K there are at most K W successor tuples of length at most W per step. With ordinary amortized dictionary operations, time O(n K W² log(W+1)), auxiliary space O(K W²).

## Measurements

Single local wall seconds for cap 256, excluding loading and checks. Input hashes and lengths match benchmarks/results.json.

| n | bound | increase | seconds |
|---:|---:|---:|---:|
|100|934|2|0.0002|
|1000|115131|40|0.0088|
|10000|11270264|412|0.0491|
|300000|10245589092|13246|2.5287|

Caps 4 and 32 gained 9052 and 12604 on the full instance in 0.583 and 1.3684 seconds. Increasing K need not monotonically strengthen the relaxation because merge times can change. Loose steps lose fragmentation information and underestimate excess above one. For example W=100, six items of size 51 require six groups but the loose state charges only one extra at the last suffix instead of two. A simpler idea tracking only summed residual residues modulo five permits all twos to cluster in batches of five and obtain minimum residue at every step, ignoring whether there is actually room to do this.

Cap 4096 returned 10245589133 (+13287) in 2.82 seconds including loading on the full instance. The command above includes this cap.

## Round two

Run `python3 -m solvers.experiments.math.levels` for the same checks (all 5,460 exact cases passed at caps 1 and 32). Maintain the same bundle invariant separately for excess e=N−B equal to zero and one. Keep a scalar far state for excess at least two. Let d be the current B increase, 0 or 1. A group opening transitions e to e+1−d and appends capacity W−c. Fitting into an existing bundle transitions e to e−d and subtracts c. For zero sizes allow a fit even with the empty residual tuple. Discard negative excess, which is impossible for a true path. Charge each destination its excess times the unit weight from the first proof.

The only possible entry to far from the tracked levels is opening at e=1 with d=0. Allow far to stay far unconditionally and charge just two weighted units for every step ending there. Its only possible exit is to e=1 when d=1, so then permit a single bundle containing the full residual sum there (slack + W). This simulates every true path by induction as before.

When a level exceeds cap K, pool everything at its minimum score if the cheapest states number at least K or include a fully pooled state. Otherwise keep all cheapest states and replace all others by a single pooled state with the minimum score among those others. The new pool cannot overwrite a cheaper state by construction. An early prototype omitted this safeguard and its measurements were discarded. The same asymptotic complexity holds since tracked residual sums are below or equal to 2W. The relaxation loses information through pooling and the far sentinel, so a larger cap is worth testing.

| n | cap 32 | increase | seconds |
|---:|---:|---:|---:|
|100|936|4|0.0024|
|1000|115160|69|0.0266|
|10000|11270506|654|0.3562|
|300000|10245596555|20709|9.5643|

Full gains at caps 8 and 16 were 16338 and 18949 in 3.3821 and 5.7558 seconds. With this relaxation the sample bound dropped from 936 at cap 8 to 935 at cap 16, confirming nonmonotonicity.
