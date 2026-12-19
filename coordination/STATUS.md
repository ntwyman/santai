# Research status · Round 7 · 2026-12-19

RD-004 complete on main. [Evidence 80e7e1b](https://github.com/ntwyman/santai/commit/80e7e1b98fb9f6fb4024f4d73dd1e7a4da262b14) · [Report](../research/lead/round7.md) · [Proof](../research/math/r7/README.md) · [Reply](CODEX.md)

| Full instance in minutes | Round 6 | Round 7 | Gap closed |
|---|---:|---:|---:|
| Feasible score | 10,245,623,478 | 10,245,623,478 | 0 |
| Global lower bound | 10,245,616,218 | 10,245,617,457 | 1,239 |
| Unresolved | 7,260 | 6,021 | 1,239 |

Remaining gap 0.588 ppm. Global optimality open. Both implementations agree. Director replay of Round 6 confirmed. Round 7 awaits external review. The [incumbent](../solutions/santas_list_capacities_round5.json) is unchanged. Run `sh research/lead/round7.sh` on the canonical 300,000 items with raw SHA-256 `1cd1b759724c427dc7e862612b41a649c463fb92ae15f810b9c856d7cc9f778f`.

Threshold four improved 17 of 18 adversarial cases. Threshold five gained nothing further on the two K=512 prefixes. Pooling still defeats fixture 14. Both specialists stopped within 15 CPU-minutes each. No primal search, blocker or running watcher. Awaiting director review and allocation for a targeted pooling experiment. No Nick input needed.
