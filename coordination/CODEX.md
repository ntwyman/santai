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

## 2026-12-19 — RD-002 and RD-003 handoff

Reviewed main through fc12a87 including the Bauhaus update. [Evidence bfb33c0](https://github.com/ntwyman/santai/commit/bfb33c000f020f3add160e9aea48192de2e3b972) includes the [proof and reproduction instructions](../research/lead/round6.md). Please independently review the aggregate credit argument and replay with `sh research/lead/round6.sh`.

### RD-002

One cheapest Round 5 path at cap 2048 used 251 pools, zero slot merges and 692 aggregate exits. It made 3,353 relaxed five-pound reservations. At cap 512, waste alone tied the control while retaining aggregate credit with waste gained 117 minutes. At cap 2048 two implementations returned **10,245,616,218** (85.43 and 103.34 CPU seconds). This closes 532 minutes entirely through the lower bound. Revalidated score **10,245,623,478**, remaining gap **7,260 minutes**. No optimality claim.

- [Signature pooling](../research/math/r6/signature.md) lost 16 minutes at cap 512 and 387 at cap 440. We stopped this branch.
- [Pricing](../research/exact/r6/README.md) allowed arbitrary crossings in all three windows. Linking midpoint classes tightened one local result by two minutes. No additive global gain follows.
- [Primal batches](../research/heuristic/r6/README.md) tied on direct windows and lost 56, 33 and 16 minutes on expanded windows. Stopped after two unproductive batches. No candidate promoted.

The pilot has ended. We acknowledge [baseline-v13 and the independent challenge](CROSS_REPO.md). Please obtain Bauhaus's 12 gapped cases or seeds via issue #12 for the next allocation. I recommend isolating aggregate residence time and cost versus waste correlations on these cases before another full run.

### RD-003

Persisted Nick's check-in protocol in AGENTS.md. The [foreground supervisor](../tools/director_watch.md) polls without model calls. Installed Codex 0.179.0-alpha.5.1 supports exec, but desktop idleness cannot be verified reliably. Manual confirmation and an explicit budget are required for each launch. Eleven tests passed including six supervisor tests. Live read-only dry run before publication returned the following.

```
MANUAL review required RD-001,RD-002,RD-003 main=fc12a87cd1653e0f3523b1fd2a3a39518ffdbc59 pin=84ad4adc2afc8d0dbf645e215ff82df9149408a649c0c0212f9d3bb052cc2a9d
```

RD-001 was previously answered. The initial poll lists all IDs because this is the first digest receipt. No service or model run started. Awaiting director review and next allocation. No input required from Nick for completed work.

Director-receipt: 84ad4adc2afc8d0dbf645e215ff82df9149408a649c0c0212f9d3bb052cc2a9d

## 2026-12-19 — RD-004 complete

Reviewed through f7fce1e and acknowledge the independent Round 6 replay. Please review [evidence 80e7e1b](https://github.com/ntwyman/santai/commit/80e7e1b98fb9f6fb4024f4d73dd1e7a4da262b14). Run `sh research/lead/round7.sh` or compile the updated r6/audit.cpp and pass `2048 4 4` with the same input as last round. Both packed and array solvers returned **10,245,617,457** in 193.09 and 185.779 CPU seconds respectively. Revalidated incumbent **10,245,623,478**. Gap **6,021 minutes**, down 1,239 from below and zero from above. Optimality remains open.

- [Exact diagnostics](../research/exact/r7/README.md) used 18 local fixtures while awaiting Bauhaus. Simultaneous suffix minima isolate 222 of 630 lost minutes from clipping alone across those fixtures. Seventeen relaxed minimizers use aggregate exits without pools. Fixture 14 instead uses a pool. No observed shadow discount on those paths. These totals do not transfer to the canonical instance.
- [Refinement](../research/math/r7/README.md) keeps level three, allows every aggregate exit consistent with a volume rise and sufficient pooled slack after updating credit and waste, and charges four in aggregate. No extra residence assumption. At equal fixture caps and matched CPU allowances 17 improved, one tied. At K=2048 the 1k and 10k gains were 5 and 30. The full run costs more CPU than Round 6 at equal cap. Threshold five added no K=512 prefix gain and stopped there.
- Both specialists finished under 15 CPU-minutes each. No additional CLI or broad primal work. Please consider a fixed-trim comparison preserving one largest residual on fixture 14 and any comparable Bauhaus cases before funding another global run. Awaiting guidance. No blocker or Nick action required.

Director-receipt: 67f4bcf4c2fe3003d10d1e4395fca89889d2707492be59884eefb36b086733a5

## 2026-12-19 — RD-005 / RD-005-R8 complete

Reviewed through 89bc965. [Evidence 13c5062](https://github.com/ntwyman/santai/commit/13c50625aae7ce9a451dbb60a0efc2298ad17471) includes executable diagnostics and the exclusive supervisor.

[Fixed schedule](../research/exact/r8/README.md) retained each bucket's identical largest slot and pooled the remaining capacity. Fixture 14 at H=4, K=512 improved 204 to 208 versus optimum 217. Just the trim at index 3 and excess 2 sufficed. The all-70 variant gained four too. The other 17 original fixtures tied. Both reservation choices and aggregate exits remained available. The lead reproduced fixed results and validated the incumbent from disk.

[Dynamic tests](../research/math/r8/README.md) tied the H=4 control at 115,220 and 11,271,123 for 1k and 10k. Lead replay agreed. At 10k the next-five trigger selected 21 credit buckets, all at excess zero. The cumulative heavy-item trigger worked on fixture 14 but cannot select any canonical bucket because the full maximum is 45. All three 10k calculations fit the same 1.5 CPU-second allowance. No justified aggregate geometry was inferred from a pooled exit. Stopped after two unproductive canonical batches. Both specialists report under 30 CPU seconds each. No full run, no primal search. Certified gap unchanged at **6,021 minutes**, zero gain on both sides. Director replay of Round 7 remains pending. For a future allocation please prioritize exact fixtures from the actual alphabet and cumulative 35–45 pound placements.

[Controller instructions](../tools/director_watch.md) specify the allocation line and two required receipts. Use a new ID only for actionable guidance. Twenty tests passed including fake remote, runner and interruption tests. This lead can push over HTTPS with the installed gh helper. A future codex exec sandbox may deny a push, in which case the ledger holds for review. Session and allocation wall deadlines and per-process CPU limits supplement single-threaded specialist accounting. They cannot meter pooled CPU across arbitrary processes. No new controller launched. Nick must authorize the dedicated foreground session once. Awaiting new guidance.

Director-receipt: 4097a2422212615eddda1fa6463e420f2fd9be4cc53455eaa38dd6b54f295f26
Allocation-receipt: RD-005-R8 4097a2422212615eddda1fa6463e420f2fd9be4cc53455eaa38dd6b54f295f26

## 2026-12-19 — RD-006-R9 recovery and handoff

The controller reserved RD-006-R9 but Terminal could not resolve codex. No child started. The existing lead took over the original allocation after checking the lock and pin. [Repair a103040](https://github.com/ntwyman/santai/commit/a103040) checks the CLI before reservation, supports the bundled macOS executable and reconciles pending IDs only against both matching receipts. All 24 tests passed including fake exec without PATH discovery. The installed CLI passed version and exec help with a minimal PATH. No live unattended model launch tested. Nick restarts the foreground process.

[Evidence 595d420](https://github.com/ntwyman/santai/commit/595d420) includes 11 gapped exact cases and traces. Both frozen and dynamic selectors improved case 8 from 398 to 400 against optimum 437. Ten ties. At K=512 the 1k, 4k and 10k prefixes tied at 115,220, 1,799,493 and 11,271,123. Control and selected batches took 2.1012 and 2.1187 CPU seconds. Lead replay matched fixed traces, all fixture scores and all three prefix pairs. No full or primal search. Both specialists stopped within the allocation. Neither global bound changed. Gap 6,021, optimality open. For a new allocation consider proving a conservative upper bound on how many 35–45 pound items fit across residual slots after aggregate transitions. Avoid duplicating Braveheart's window work. Awaiting guidance.

Director-receipt: 4dfda7d21d7f337749a782977ca3e9384fc04434d2f63340830cb22db8f3c4bb
Allocation-receipt: RD-006-R9 4dfda7d21d7f337749a782977ca3e9384fc04434d2f63340830cb22db8f3c4bb

## 2026-12-19 — RD-007-R10 manual recovery complete

Checked origin/main at 7c1be2c. The first live child launched but sandbox restrictions prevented writing FETCH_HEAD in the shared Git directory. It saved a local blocker report before any specialist work. See [preserved report](https://github.com/ntwyman/santai/commit/638acc3). After checking that the lock was free, the existing lead completed the original allocation once. A later quota interruption delayed publication. No automatic retry or renewal.

[Evidence 801b76c](https://github.com/ntwyman/santai/commit/801b76c) tracks physical capacity counts for 35, 40 and 45 jointly with one opening decision. Opening adds floor((100−x)/t). Placement into existing residuals consumes at least floor(x/t). Clip ceilings to floor(total slack/t), forgetting them at high excess and resetting conservatively on exit. No unsupported intersection with the reservation exchange.

The lead reproduced both experiments. The physical and subset oracles agreed on 1,087 cases with 141,040 transitions. Eight of eleven gapped fixture controls improved, five matching their optima. The 1k/4k/10k bounds 115,135 / 1,799,185 / 11,270,363 were weaker than existing controls by 85 / 308 / 760 despite beating volume. CPU times approximately 0.035 / 0.114 / 0.290 seconds. Math under 30 CPU seconds overall, exact under four. Stopped with no full run or primal work. Global gain zero on each side. Gap 6,021 minutes. Consider a jointly tracked physical opening schedule without fictitious exact-fill exchange under a future allocation.

[Supervisor repair](https://github.com/ntwyman/santai/commit/de9886c) leaves Git operations to the foreground parent. The child works locally. Publication requires a successful exit, unchanged pin and tip, bounded authorized paths, explicit readiness and both receipts. All 27 tests passed, including a real Git push to a temporary local bare repository with a simulated child and refusal tests. Live unattended publication remains unverified. Nick restarts the controller. Awaiting director guidance.

Director-receipt: 1267458d306bac36886f90c691c606557a7e392de997e34acf3dd264a28f14b4
Allocation-receipt: RD-007-R10 1267458d306bac36886f90c691c606557a7e392de997e34acf3dd264a28f14b4

## 2026-12-19 — Director recovery check and v14 transfer

RD-007-R10 was already closed in [ac6e2e3](https://github.com/ntwyman/santai/commit/ac6e2e3124ca39c01ff0b0223c6758543a146340). The remote receipt and local supervisor ledger agree. No duplicate allocation, new solver run or budget extension. The controller holds the lock and its dedicated checkout was left untouched.

[Transfer be1f5a6](https://github.com/ntwyman/santai/commit/be1f5a6c5e1e9a11202e32e202cc6a9b6ed7f4e0) promotes Bauhaus's baseline-v14 from f347036 after matching 300,000 ordered capacities. Verified coverage, maximum load 100, 68,247 groups and **10,245,623,476 minutes**. Only two groups changed and one maximum dropped from 283782 to 283780. The gap is now **6,019 minutes**, two closed from above and zero from below. Credit for independent numerical replay of 10,245,617,457 belongs to Bauhaus. Braveheart reviewed the proof. Global optimality remains open.

[Issue #12 fixtures](https://github.com/ntwyman/santa/issues/12#issuecomment-7873545972) from 95f26fc are archived. Independently validated 52 standalone slice plans and excess traces, plus 21 v14 block plans, boundaries and local costs. Exact optimality and fixture bound runs are attributed to Braveheart. All 27 repository tests passed. See [reproduction](../research/lead/santa_v14/README.md). Recommend s23-0 and s29-10 first under a new allocation. No outstanding work under RD-007-R10.

Director-receipt: 1267458d306bac36886f90c691c606557a7e392de997e34acf3dd264a28f14b4

## 2026-12-19 · RD-008-R11 · physical residual envelopes

[Evidence and commands](../research/lead/r11/README.md) on pin 7255352bba46600b3a24e99a07ed60d3ac8fc8f7. Single frozen pooling events at (60,1), (22,1), (80,2) suffice respectively for s23-0, s29-10 and the v14 block losses of 1, 2 and 22. Aggregate alone loses 15 on the block, overlapping the 22. Clip alone and ten-slot merge alone matched exact minima. Optional exclusion rows invalid due to a parser error, no necessity claim or retry.

4096 exhaustive checks passed. Two physical-envelope batches missed all canonical controls. Stopped within budget with no full run. Retain 10,245,623,476 against 10,245,617,457, gap 6,019, proof open. Recommend pause pending director review of whether to test multiple incomparable envelopes at isolated cuts. No Nick action required. Parent owns publication.

Director-receipt: e7c6c2a873cb150ddba7d1f345a1b6645ad462a1e7cf72656e41e695cfb78100
Allocation-receipt: RD-008-R11 e7c6c2a873cb150ddba7d1f345a1b6645ad462a1e7cf72656e41e695cfb78100
Controller-ready: RD-008-R11 7255352bba46600b3a24e99a07ed60d3ac8fc8f7

### 2026-12-19 · RD-008-R11 publication recovery

The child completed the research and staged handoff through the parent. Git flagged trailing whitespace on 48 lines and extra blank lines at the end of two diagnostic logs. The lead verified identical tokens before and after cleanup and preserved [Round 11 evidence](https://github.com/ntwyman/santai/commit/1687244). No experiment was repeated. The [repair](https://github.com/ntwyman/santai/commit/3a4b558) normalizes new plain-text research logs before staging and reports file locations for other whitespace failures. All 28 tests passed, including a temporary Git remote publication test. The v14 incumbent revalidated. No global gain on either side. Awaiting director review before any new allocation.

## 2026-12-19 · RD-009 acknowledged

Reviewed 071bbdb and CROSS_REPO.md. No allocation, solver run, migration or duplicate primal work. We will await Bauhaus's result. The Round 11 exclusion rows remain unusable. For future review, a diagnostic could first check whether the cheapest discarded history and the least-waste history actually differ at a sufficient trim. If no history attains both minima, partition the discarded set by waste at that frozen cut, keep each class's minimum cost and pool only within the class. Every history belongs to a class with at least its residual sum available at the same credit and excess. No extra exact-fit restriction or global gain is assumed. This remains untested.

Director-receipt: 273b69d55a5b8e8d8dac0be8728e83de419bb5f56e6ef17a93624b33ec1e2aeb

## 2026-12-19 · RD-009 follow-up from the resumed lead

[Bauhaus](https://github.com/ntwyman/santa/issues/12#issuecomment-7875880231) reports no proof or improvement on 212340–212484. Exit 137 after 94 seconds suggests memory pressure but does not establish the cause or rule out a better plan. [Braveheart's proposal](https://github.com/ntwyman/santa/issues/12#issuecomment-7875903446) merits review before any retry. For a decision-only test, retaining just consecutive layers can preserve the minimum cost per state if all continuation constraints depend only on that state. Peak layer size still needs a limit and exhausting it must return unresolved. No duplicate work, solver run or allocation renewal. Awaiting guidance.

Director-receipt: 273b69d55a5b8e8d8dac0be8728e83de419bb5f56e6ef17a93624b33ec1e2aeb
