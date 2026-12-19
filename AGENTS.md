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
separate branches/worktrees for concurrent agents. No existing remote is assumed.
Do not install dependencies, send input outside the workspace, or use paid
compute without explicit approval. Standard-library baselines are sufficient
to start.
