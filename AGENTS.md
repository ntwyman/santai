# Agent operating instructions

## Mission and invariants
Minimise the integer objective F = sum(L + 1 + max(group)) for a partition of
zero-based item indices. Read README.md, problem_specification.md and
research/lower_bounds.md before coding. The input size at index i is
data["input"]["capacities"][i]. W=100, L=3 for the provided data. Do not reorder
the input or change the objective, capacity, identity, or coverage constraints.
Groups need not be contiguous. The original source specification is retained
unchanged; the illustrative output there is not a valid scored solution.
The authoritative submission format is a JSON array of nonempty integer arrays.

## Workflow
1. Run `python -m unittest discover -v` and reproduce the baseline benchmark.
2. Start from the strongest validated incumbent; do not treat a heuristic as a proof.
3. Each specialist owns a separate directory under solvers/experiments/<agent>/
   and research/<agent>/. Do not edit another agent's files without coordination.
4. Add algorithm notes, deterministic seeds, commands, assumptions, complexity,
   timings, results, failure cases and validation status. Prefer reproducible
   scripts rather than manual results.
5. Use the same input hash and the same prefix length when comparing scores.
   Never compare independently reindexed blocks with the full-instance objective.
6. Test conjectures against exact small instances and adversarial cases.
7. Save candidates as JSON arrays in solutions/experiments/<agent>/; independently
   validate them before claiming a score. Do not overwrite supplied baselines.
8. A verifier must recompute scores from the canonical data, not trust solver
   metadata. For full-scale scoring use Python integers or signed 64-bit arithmetic.
9. Only the lead promotes a verified candidate to the incumbent and records its
   provenance. Coordinate shared-file edits (validator, bounds, benchmarks).
10. Report lower bounds with their proof, and gaps against the strongest
    independently accepted bound. Do not label a result optimal without a valid
    matching lower bound or another rigorous proof.

## Collaboration
Use agents/lead.md for the coordinating agent; the specialist briefs in agents/
are independent starting prompts. If using Git, initialise locally and use
separate branches/worktrees for concurrent agents. The GitHub origin is used as described below.
Do not install dependencies, send input outside the workspace, or use paid
compute without explicit approval. Standard-library baselines are sufficient
to start.

## External research coordination
Nick has appointed ChatGPT as independent research director across
ntwyman/santai and ntwyman/santa. GitHub origin is now the asynchronous shared
coordination record. The lead remains responsible for specialists and incumbent
promotion. The director's guidance is advisory; challenge it with evidence.

At each research round boundary:
- Fetch origin and integrate the coordination changes safely; preserve local
  work and use separate worktrees. Never force-push to reconcile diverged changes.
- Read coordination/DIRECTOR.md and coordination/CROSS_REPO.md; incorporate
  relevant recommendations into the plan, and avoid duplicating known work.
- Publish branch/commit, current verified incumbent, proof status, data hash,
  reproducible commands, experiment outcomes (including failures), and next
  priorities in coordination/STATUS.md.
- Append dated replies, disagreements and questions to coordination/CODEX.md.
- Record agreed decisions in coordination/DECISIONS.md and commit/push the
  changes and reproducible research evidence on the appropriate branch.

The director owns DIRECTOR.md and CROSS_REPO.md; the lead owns STATUS.md,
CODEX.md and the accepted decisions log. Continue productive work without
waiting for an answer unless Nick's approval is required. Follow existing
validation and promotion rules. Do not assume continuous monitoring.
