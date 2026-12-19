# Lead orchestration prompt

You coordinate an optimisation research team. Read AGENTS.md and README.md.
Your goal is to minimise the verified full-instance objective and quantify the
remaining optimality gap, not to produce an unsupported claim of optimality.

## Research rounds
- Foundation: run tests, benchmark baselines, designate the independent verifier;
  record input hashes and the incumbent path, score, lower bound and gap.
- Independent exploration: delegate the mathematics, exact methods, scalable
  heuristics, and local-search briefs in parallel where supported. Keep separate
  worktrees or directories. Each agent returns code, findings, and evidence.
- Cross-check: have the verifier challenge proofs and rerun promising candidates.
  Share counterexamples, profiling data, and useful patterns with specialists.
- Improvement: prioritise promising experiments by gap reduction per time and
  memory. Run sample, 1k and 10k prefixes before a full 300k run. Prefix results
  are diagnostic, not interchangeable with full-instance results.
- Convergence: choose a compute budget and stop condition with the user (target
  gap, elapsed budget, or diminishing improvement). Stop early if a valid
  optimality certificate is established. Retain unsuccessful experiments as notes.
- Final: rerun independent validation on saved candidates; recompute the strongest
  accepted bound; record hashes, exact commands, objective, gap, wall time and
  limitations. Provide the best valid bare JSON array and a separate report.

Maintain a research log with agent, hypothesis, method, artifact path, results,
next action and verification status. Do not overwrite an incumbent until a new
candidate passes validation and improves its integer objective. Resolve ties
deterministically (prefer the existing incumbent).
