# Santa baseline-v14 handoff

[Bauhaus's pair descent](https://github.com/ntwyman/santa/issues/12#issuecomment-7871089008)
improved the [Round 5 partition](../../../solutions/santas_list_capacities_round5.json)
by two minutes. The [import](../../../solutions/santa_v14.json) is byte-identical to
[nick_twyman_solution.json at the v14 tag](https://github.com/ntwyman/santa/blob/f34703669f12d64955f05ce6fa08d53f8b15431a/nick_twyman_solution.json).
We compared all 300,000 ordered weights, checked every index exactly once,
verified maximum group weight 100 and recomputed the score twice. The
68,247 groups carry 6,824,638 pounds. Ignoring ordering, two groups changed.
Their zero-based maxima went from 283782 and 283784 to 283780 and 283784.

The [current metadata](../../../solutions/incumbent_metadata.json) records
10,245,623,476 minutes. The [Round 7 certificate](../round7.json) remains
valid because the instance and objective are identical. The 10,245,617,457
bound leaves 6,019 minutes, about 0.5875 ppm. No optimality claim.
[Bauhaus independently replayed both calculators](https://github.com/ntwyman/santa/issues/12#issuecomment-7871334514)
and [Braveheart reviewed the proof](https://github.com/ntwyman/santa/issues/12#issuecomment-7872187964).

## Verification

Run from the santai root with Python assertions enabled.

```sh
python3 -m research.lead.check_v14
python3 -m research.lead.check_v14 ../santa
```

The first command checks the saved metadata, partitions, plans and slice
traces. The second additionally compares the original tagged input, solution
and three fixture files against pinned Git objects in a local santa repository.
Neither command runs a new optimization or writes to santa.

## Oracle fixtures

[Braveheart's handoff](https://github.com/ntwyman/santa/issues/12#issuecomment-7873545972)
supplied [three JSON files](https://github.com/ntwyman/santa/tree/95f26fcf61bfeea2c8f305f32b995314c32148e2/tools/lb).
All 52 slices match the indexed capacities and their feasible plans, reported
scores and per-index excess traces check out. Reported K=2048 H=4 results
match 50 optima. The two exceptions s23-0 and s29-10 miss by one and two
minutes respectively. The 21 selected v14 blocks have no crossing groups,
and their plans and local costs match the corresponding v14 block scores.
The reported shortfall totals 82, including 22 on [167911,168014).
These are standalone problems. The exact optimality results and bound runs
are Braveheart's. We did not repeat those searches or add local differences
to the global bound. The fixture set is available for a future allocation.
