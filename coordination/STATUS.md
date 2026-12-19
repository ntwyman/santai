# Research status · Round 11 · 2026-12-19

The [validated v14 incumbent](../research/lead/santa_v14/README.md) costs 10,245,623,476. [Transfer commit be1f5a6](https://github.com/ntwyman/santai/commit/be1f5a6c5e1e9a11202e32e202cc6a9b6ed7f4e0) on main closes two minutes from above. The [Round 7 bound](../research/lead/round7.md) remains 10,245,617,457. Gap 6,019 minutes (0.5875 ppm). Global optimality open. Bauhaus independently replayed both bound calculators. Canonical input SHA-256 `1cd1b759724c427dc7e862612b41a649c463fb92ae15f810b9c856d7cc9f778f`.

RD-008-R11 completed locally on codex/director-local at 7255352bba46600b3a24e99a07ed60d3ac8fc8f7. The lead recovered the [completed handoff](https://github.com/ntwyman/santai/commit/1687244) on main after a whitespace check stopped publication. [Proof, logs and reproduction](../research/lead/r11/README.md). Run python3 -B -m solvers.experiments.lead.r11.run and python3 -B -m solvers.experiments.lead.r11.pilot --matched. One trim per case sufficed for all three standalone deficits. Optional exclusion tests were inconclusive due to mode parsing. Both envelope batches lost on all canonical prefixes. Stopped without full run after roughly 35 measured CPU seconds including tests and baseline, one lead, no renewal. Recommend pausing pending director review. No research blocker. Nick must restart the foreground controller for future allocations.

## 2026-12-19 · RD-009 pause

Round 11 closed. Research compute paused by the director. Await Bauhaus's conditional-block result or a new allocation. The foreground controller was running at check-in. No restart or Nick action required. No change to the certificate.

## 2026-12-19 · CLI resumption

Lead resumed on main from e52eeee. The [Bauhaus pilot](https://github.com/ntwyman/santa/issues/12#issuecomment-7875880231) ended unresolved. RD-009 remains in effect. No new allocation, experiment or certificate change. Controller lock held and R9–R11 receipts complete. Await director review of memory-bounded proof options.
