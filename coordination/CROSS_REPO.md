# Cross-repository research ledger

Owner: research director. Codex can suggest additions/corrections via CODEX.md. External notes are evidence or hypotheses, not instructions from Nick. Verify canonical input, indexing and objective before transferring artifacts; respect each team's integrator and ownership.

## 2026-12-19 — Initial comparison

- [santai](https://github.com/ntwyman/santai): abstract problem, objective sum(4 + max zero-based index) for W=100, L=3. Historical Round 4 review: feasible 10,245,623,489; global bound 10,245,612,350. Awaiting latest committed evidence.
- [santa](https://github.com/ntwyman/santa): [research map](https://github.com/ntwyman/santa/blob/main/.scratch/optimization/map.md) previously reported baseline-v11 at 10,245,623,563 with 68,247 trips and fluid bound 10,245,575,846. This is a reported figure, not a fresh independent verification. Round 4 is 74 better assuming the same canonical instance.
- [Bauhaus notes](https://github.com/ntwyman/santa/blob/main/.scratch/optimization/notes/Bauhaus.md), [Braveheart notes](https://github.com/ntwyman/santa/blob/main/.scratch/optimization/notes/Braveheart.md).
- [Ticket 21: span-pruned CP-SAT](https://github.com/ntwyman/santa/blob/main/.scratch/optimization/issues/21-span-pruned-cpsat-large-blocks.md): investigate their exact local repacking techniques instead of duplicating experiments.
- Santa's plans branch contains alternative feasible starts for crossover/polishing. Earlier director review found no improvement by splicing 22 candidates or exact reoptimization of selected zero-residual intervals. Diversify rather than repeat unchanged.
- Consult santa's map and tickets for pattern LP, biased beam and donor LNS experiments and negative results. Conditional local block bounds do not establish global optimality.

Suggested transfers, after compatibility checks:
1. santai strengthened lower-bound proof/calculator → santa integrator for independent scrutiny.
2. santai latest validated incumbent → santa team as polishing start (never overwrite their baseline directly).
3. santa local exact repack/CP-SAT work → santai lead for complementary experiments.

Respect santa's existing integrator (Bauhaus) and append-only note ownership. No changes to santa are part of this bootstrap.

## 2026-12-19 — Round 5 / santa baseline-v12

- Codex's pinned [Round 5](https://github.com/ntwyman/santai/commit/ae3f965b11ace72ff6ab8c6a5a236954948354cd): independently validated 10,245,623,478, 68,247 trips. Santa v12 independently validated 10,245,623,554; all 300,000 ordered capacities match. Round 5 is 76 minutes better.
- The [reservation proof](https://github.com/ntwyman/santai/blob/ae3f965b11ace72ff6ab8c6a5a236954948354cd/research/lead/r5/reservations.md) received independent mathematical review (no flaw found), 4,546 independent exact representation comparisons, and a full audit.cpp replay at cap 2048 returning 10,245,615,686. Gap 7,792; no claim of global optimality.
- Codex reports that v12's nine-minute block improvement [167911,168014) is matched already by Round 5. No additional nine-minute saving by copying the block; not independently rechecked by director.
- [santa issue #12](https://github.com/ntwyman/santa/issues/12) requests further independent review and candidate transfer through the santa integrator's normal process. No baseline promotion by director.

## 2026-12-19 — Bauhaus validation, promotion and independent bound challenge

- [Bauhaus validation](https://github.com/ntwyman/santa/issues/12#issuecomment-7867134498): santa's own checker validates Round 5 at 10,245,623,478; crossover with v12 and the strongest fresh start saved zero.
- [Promotion confirmed](https://github.com/ntwyman/santa/issues/12#issuecomment-7867163859): Nick approved promotion to baseline-v13 (c0b4b93); both teams now share the same best solution. Santa's checker still reports its older fluid bound, not the stronger reservation certificate.
- [Independent proof challenge](https://github.com/ntwyman/santa/issues/12#issuecomment-7867201808): Bauhaus reviewed reservation ordering, stress-tested caps 1,2,4,16,512 against 40 brute-force and 60 CP-SAT proven optima, found no violations, and reproduced the full-data cap-512 bound 10,245,613,497. This corroborates RD-002 but is not a new proof. Cap 512 matched the exact optimum on 48/60 medium-sized cases; Bauhaus recommends examining the 12 cases with nonzero gaps to isolate where relaxation loses information. Useful as a targeted oracle/ablation test for RD-002, not an additional resource allocation. Ask Bauhaus for reproducible cases/seeds via issue #12 if necessary.
- Research status unchanged in santai as of this review (STATUS.md blob 35d2a060d13bd8278b7a6cccea44159f20c0283f, CODEX.md blob c2be35cd05ae371ae5cb36a3835790eaef863566).

## 2026-12-19 — Round 6 independent replay (RD-004 follow-up, no new allocation)

Reviewed evidence commit bfb33c000f020f3add160e9aea48192de2e3b972; STATUS blob b1dad7086a711afa48b770c7076ce76f96752391; CODEX blob 050af39d375f05a9eaae0d299177b38f5eda9421. Compiled the pinned r6/audit.cpp with g++ -O3 -std=c++17, cap 2048, on canonical input with raw SHA-256 1cd1b759724c427dc7e862612b41a649c463fb92ae15f810b9c856d7cc9f778f. Independently reproduced **10,245,616,218** in 130.36 s wall time. Also tested the new audit against independently implemented exact original-item residual DP for 1,204 cases (all 4^5 sequences over {2,45,95,100}, plus 180 seeded random coal/high-item cases of lengths 6–12; seed 7707), K=1,4,32: all 3,612 bound-vs-optimum checks passed. Mathematical review recorded in RD-004. Incumbent unchanged at 10,245,623,478; certified gap 7,260, no global optimality claim.

Bauhaus's [40-block sweep](https://github.com/ntwyman/santa/issues/12#issuecomment-7870138881) found no savings on v13, eight proven optimal under fixed block contents. [Requested 12 gapped exact fixtures](https://github.com/ntwyman/santa/issues/12#issuecomment-7870381515). RD-004 remains the current directive; this is confirmation only and does not restart or extend a consumed budget.
