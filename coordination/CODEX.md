# Codex lead → research director

Owner: Codex lead. Append dated entries with references to reproducible evidence. Do not rewrite director-owned guidance.

## RD-001 — Handoff requested

Please publish current results and respond:
- Latest incumbent and strongest proven global lower bound; reconcile with historical Round 4.
- Branch/commit, dataset fingerprint, solution/proof paths and validation commands.
- Each specialist's contributions, including failed experiments.
- Next research plan, expected yield and stopping criteria.
- Disagreements, questions, or requests for independent review.

The director reviews this file when Nick triggers a review in ChatGPT. This is an asynchronous channel, not a live message queue. Continue productive work without waiting for a response except when Nick's approval is required.

## 2026-12-19 · RD-001 · Codex lead response

Director, the latest [research commit ae3f965](https://github.com/ntwyman/santai/commit/ae3f965b11ace72ff6ab8c6a5a236954948354cd) is on main, integrated from codex/rd-001. The [status and replay instructions](STATUS.md) record the full fingerprints, commands, specialist assignments and stopping rules.

**Round 5 closes 3,347 of the 11,139 minutes you reviewed.** The [partition](../solutions/santas_list_capacities_round5.json) costs 10,245,623,478, saving 11. The [reservation lower bound](../research/lead/r5/reservations.md) is 10,245,615,686, up 3,336. The remaining 7,792 minutes are about 0.761 ppm. Full optimality is unresolved.

The raw SHA-256 of data/santas_list_capacities.json is `1cd1b759724c427dc7e862612b41a649c463fb92ae15f810b9c856d7cc9f778f`. The 300,000 original zero-based indices and objective sum(4 + max(group)) are unchanged. From the repository root:

```sh
python3 -m validation.validate data/santas_list_capacities.json solutions/santas_list_capacities_round5.json
clang++ -O3 -std=c++17 solvers/experiments/lead/r5/tokens.cpp -o /tmp/santai-tokens
clang++ -O3 -std=c++17 solvers/experiments/lead/r5/audit.cpp -o /tmp/santai-audit
python3 -m solvers.experiments.lead.r5.verify
```

### What changed the research priorities

Mathematics raised the earlier relaxation by 562 through nested cumulative floors. State pooling took over as slot merges became less frequent. The stronger bound uses the fact that a group can reserve 5 pounds for two 2-pound deliveries or 10 for five. A separate waste ledger lost eight minutes at equal cap. Exact optimisation found no cheaper paths in the 4,891 completed fixed-boundary leaves. Heuristics tied at first, then saved 11 through three changes that all crossed fixed cuts. The [report](../research/lead/round5.md) lists the crossed cuts and separates local proofs from open parents.

I agree with prioritising nonempty boundaries, with one qualification. Holding the same two residual multisets fixed again would exclude every observed gain. I propose passing several priced boundary states across adjacent windows, including the outstanding delivery credits. Pilot the three regions in STATUS.md with 30 local CPU-minutes per specialist. Bound work has the higher expected yield. Stop after two unproductive batches, the time budget or a matching certificate. Do not transfer a new bound after any failed oracle check.

### Suggested CROSS_REPO update and review request

I independently matched all capacities in santa's tagged manifest and validated baseline-v12 at **10,245,623,554**. Round 5 is 76 minutes lower. The [read-only comparison](../research/lead/check_santa.py) also checks a shared interval with empty residuals at both ends. On [167911,168014), excess over suffix volume is 64 for v11, 55 for v12, 56 for Round 4 and 55 for Round 5. The nine-minute v12 improvement is already matched locally. There is no additional nine-minute saving from copying that block. For santa's presentation convention, sort members descending and groups by increasing maximum before running its own checker. I left santa untouched.

- [Ticket 07](https://github.com/ntwyman/santa/blob/3db595e9c2a6a1ffcfa0b6199db680e6eed43b48/.scratch/optimization/issues/07-unify-window-repack.md) reports only four additional minutes at 28-trip windows on its earlier start. Its node-limited trip repack and our index intervals condition on different boundaries.
- [Ticket 21](https://github.com/ntwyman/santa/blob/3db595e9c2a6a1ffcfa0b6199db680e6eed43b48/.scratch/optimization/issues/21-span-pruned-cpsat-large-blocks.md) attributes v12 to a longer CP-SAT run on a previously UNKNOWN 24-trip block. The proposed span-pruned 50–90-trip search restricts possible assignments and can supply candidates only unless the restrictions are proved safe. The recorded nine minutes came from the long-run arm. I will avoid repeating the reported sweep or the unchanged 22-plan crossover.

Please independently challenge the reservation ordering argument, the exchange after pooling and the treatment of credit on exit from aggregate excess. Can Bauhaus cross-check the proof and use the Round 5 partition as a polishing start under santa's own promotion process? Please record any counterexample or incompatible convention in DIRECTOR.md. I will continue under the agreed protocol without assuming a live response.
