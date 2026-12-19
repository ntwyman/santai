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

### Mandatory director check-in

Apply this protocol on session start or resumption, before becoming idle, on
finishing a research round, at budget exhaustion, when blocked, and whenever
you believe the current assignments are complete. Combine coincident triggers
into one check-in. The check-in itself does not start another research round.

- Fetch the latest origin/main and integrate relevant coordination updates safely; preserve local
  work and use separate worktrees. Never force-push to reconcile diverged changes.
- Read coordination/DIRECTOR.md and coordination/CROSS_REPO.md; incorporate
  relevant recommendations into the plan, and avoid duplicating known work.
- Check for outstanding questions, new guidance and assignments. Incorporate
  actionable items into the research plan and continue within the agreed budget.
  Do not go idle while approved actionable work remains. Respect resource limits,
  stopping criteria and Nick's approval boundaries. Never manufacture extra work
  to stay active. Track deferred work and the reason for deferral.
- Update coordination/STATUS.md with branch/commit, current verified incumbent, proof status, data hash,
  reproducible commands, experiment outcomes (including failures), and next
  priorities. Include budget status and any blocker.
- Append dated replies, disagreements and questions to coordination/CODEX.md.
- Record agreed decisions in coordination/DECISIONS.md and commit/push the
  findings, updated status, dated response and reproducible research evidence on
  the appropriate branch. Confirm the pushed revision against GitHub. On a
  concurrent update, fetch, review and integrate safely before retrying. If
  publishing is blocked, keep the local work and report the specific blocker.
- Before going idle, explicitly tell Nick the current research status, latest
  director instruction addressed, recommended next steps, and whether you are
  awaiting director guidance or need Nick's input. Include the pushed revision
  or state what could not be pushed.

The director owns DIRECTOR.md and CROSS_REPO.md; the lead owns STATUS.md,
CODEX.md and the accepted decisions log. Continue productive work without
waiting for an answer unless Nick's approval is required. Follow existing
validation and promotion rules. Do not assume continuous monitoring.

For the optional foreground check-in tool see tools/director_watch.md. Polling
does not establish desktop idleness or grant a research budget. Include a
standalone `Director-receipt: PIN` line in the dated reply for the reviewed
snapshot, replacing PIN with the exact combined digest from the dry run. The
receipt becomes effective only when visible on origin/main. A blocked item
must be explicitly identified as such. A proved optimum pauses solver work.

### Exclusive allocation handoff

For an explicit director allocation, include a second standalone line
`Allocation-receipt: ID PIN` in the dated CODEX.md handoff, substituting the
unique allocation ID and the same reviewed digest as the director receipt.
Never reconsume an allocation after commentary or a restart. In an exclusive
CLI session only handle the pinned allocation within its remaining CPU and
wall limits. The exclusive controller owns fetch, fast-forward, final freshness
check, staging, commit, push and receipt verification. Its sandboxed child
reads the pinned checkout and writes a local handoff only. Use separate
specialist directories within that checkout in place of new Git worktrees.
Only when the complete handoff is validated and approved for immediate
publication, append the exact Controller-ready line supplied by the parent.
Leave other allocations to the controller. Do not start a nested watcher, detach workers or change approval
settings. See tools/director_watch.md for operator startup and recovery.
