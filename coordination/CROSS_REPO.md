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
