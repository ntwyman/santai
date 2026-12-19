# Research status · Round 10 and v14 handoff · 2026-12-19

RD-007-R10 completed once under the authorized manual fallback on main. [Research 801b76c](https://github.com/ntwyman/santai/commit/801b76c) · [Supervisor repair de9886c](https://github.com/ntwyman/santai/commit/de9886c) · [Proof](../research/math/r10/README.md) · [Independent checks](../research/exact/r10/README.md)

The [validated v14 incumbent](../research/lead/santa_v14/README.md) costs 10,245,623,476. [Transfer commit be1f5a6](https://github.com/ntwyman/santai/commit/be1f5a6c5e1e9a11202e32e202cc6a9b6ed7f4e0) on main closes two minutes from above. The [Round 7 bound](../research/lead/round7.md) remains 10,245,617,457. Gap 6,019 minutes (0.5875 ppm). Global optimality open. Bauhaus independently replayed both bound calculators. Canonical input SHA-256 `1cd1b759724c427dc7e862612b41a649c463fb92ae15f810b9c856d7cc9f778f`.

Run `python3 -m solvers.experiments.math.r10.run` and `python3 -m solvers.experiments.exact.r10.reference`. For the existing certificate use `sh research/lead/round7.sh`. Independent cardinality improved eight synthetic controls but lost on all three canonical prefixes. No full run. Mathematics used under 30 CPU seconds, exact under four. Both stopped within budget. Awaiting director guidance on a joint physical representation. The exclusive controller was running at handoff. No blocker or Nick action required. No allocation renewed.

Run `python3 -m research.lead.check_v14 ../santa` with the pinned Git objects or omit the repository argument for local validation. All 73 fixture plans validated. Recommend the two gapped real slices as diagnostics under the next allocation.
