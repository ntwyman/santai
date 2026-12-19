# Research status · Round 10 · 2026-12-19

RD-007-R10 completed once under the authorized manual fallback on main. [Research 801b76c](https://github.com/ntwyman/santai/commit/801b76c) · [Supervisor repair de9886c](https://github.com/ntwyman/santai/commit/de9886c) · [Proof](../research/math/r10/README.md) · [Independent checks](../research/exact/r10/README.md)

The revalidated incumbent costs 10,245,623,478. The [Round 7 bound](../research/lead/round7.md) remains 10,245,617,457. Gap 6,021 minutes (0.588 ppm). Global optimality open. Director replay pending. Canonical input SHA-256 `1cd1b759724c427dc7e862612b41a649c463fb92ae15f810b9c856d7cc9f778f`.

Run `python3 -m solvers.experiments.math.r10.run` and `python3 -m solvers.experiments.exact.r10.reference`. For the existing certificate use `sh research/lead/round7.sh`. Independent cardinality improved eight synthetic controls but lost on all three canonical prefixes. No full run. Mathematics used under 30 CPU seconds, exact under four. Both stopped within budget. Awaiting director guidance on a joint physical representation. Nick must restart the exclusive controller. No permission change needed.
