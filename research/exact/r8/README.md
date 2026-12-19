# RD-005-R8 · Fixed trim ablation

From the root, with assertions enabled, run

```sh
clang++ -O3 -std=c++17 solvers/experiments/math/r7/levels.cpp -o /tmp/r8exact
python3 -m solvers.experiments.exact.r8.fixed
```

[Results](results.txt) show case ID, optimum, Round 7 control, fixed signature bound, dynamic signature bound, control trim count and pool indices on one control minimizer. The [script](../../../solvers/experiments/exact/r8/fixed.py) uses W=100, L=3, charge and threshold four, K=512, both reservation choices, the same aggregate exit rule and the [threshold proof](../../math/r7/README.md). For each control trim save index, excess level and inclusive full cumulative cost cut (including volume). Replay only these events with the same cost thresholds even if the number of states changes. Dynamic runs recompute cuts instead. K triggers trimming and is not a hard memory limit.

At a trim, bucket removed states at this level by outstanding credit and largest slot, including zero for no slots. Keep that slot and pool the rest into one sorted companion using the largest total capacity in the bucket. Every represented continuation still fits by mapping the identical anchor to itself and all other placements to the pooled companion. Minimum waste realizes maximum total by the conserved slot sum identity. Taking minimum history cost separately can only decrease charge. Equal resulting keys have identical waste and retain cheaper cost. The same coverage argument holds at arbitrary frozen cuts and for the credit-only control. No claim of nested bounds across changing histories. For peak layer width M the trace-copy implementation takes O(n M (n + log M)) time and O(n M) space with fixed slot limits. Frozen schedules need not bound M independently of n.

All 18 [fixtures](../r7/cases.json) and four additional instances use the [exact suffix oracle](../r7/README.md). Variants replace the first three weights of fixture 14 as shown and preserve its proof. We also checked 40 tiny subset optima (seed 8005, length ten, K in 1,4,16). All controls matched C++, fixed replay without signatures matched control, and every bound passed. The 11 repository tests and baseline harness ran with temporary output.

Only fixture 14 improves among the original 18, from 204 to 208 against optimum 217. The three event rows substitute the signature for just one frozen cut at a time. Only index 3 at excess 2 matters here. After pooling the control minimizer fits 60, 80, 65 in that order. A signature minimizer still fits 60 and 80 but opens for 65 at index zero, hence four extra minutes. The all-70 variant also gains four. The other three variants tie. This points to cumulative packing across several upcoming large items as a local diagnostic. Gains are not additive or global.

With one process CPU second per method, finishing the last case, repeated cyclic trials over the four variants then fixture 14 completed 88 control, 79 fixed and 70 dynamic solves. Fixed timings exclude schedule generation. Full script took 4.61 CPU seconds and 5.52 wall seconds. Total pilot including setup, tests and preliminary runs under 30 CPU seconds. No full-instance run.
