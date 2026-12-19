# Local director check-in · RD-003 and RD-005

This is a user-started foreground tool for this repository on macOS or Linux. No daemon, credentials, permissions or installation changes are needed. Read-only watch never launches a model. The ChatGPT desktop bundle here supplied codex-cli 0.179.0-alpha.5.1. I checked `codex --version`, `codex --help` and `codex exec --help`. The supported one-shot command is `codex exec PROMPT`. There is no reliable idle signal for an independent desktop chat in those commands. Manual mode requires Nick to confirm idleness each time. Exclusive mode below requires one explicit session authorization. The watcher cannot wake the desktop thread by itself.

From the repository root, run the fake-remote tests, inspect the dry run and then, if desired, start the watcher.

```sh
python3 -m unittest tests.test_director_watch -v
python3 tools/director_watch.py --https --dry-run
python3 tools/director_watch.py --https --watch
```

Omit --https to use the configured origin directly. The HTTPS option fetches the same repository via HTTPS for machines where SSH fails. A fetch only updates origin/main and Git objects. It does not merge, reset, stash or edit a checkout. The disposable lock and local state are under the common Git directory. Stop with Ctrl-C. To pause future starts, create a file named PAUSE in the director-watch directory there. A watch exits at its next check. After a proof, review the certificate before manually clearing PAUSE. A stop does not roll back a child session's work.

Actual pre-publication dry run, with no runner started:

```text
MANUAL review required RD-001,RD-002,RD-003 main=2d0f005e71cd04a49f61b5c9c9abcecf356695b1 pin=84eb1730a3e7cee1ea80399f084fe422b5ff9024a17e30645411d979028a4ac6
```

The pin is SHA-256 of the two remote director files, in DIRECTOR then CROSS_REPO order, decoded as text with surrounding whitespace stripped and separated by NUL. The display lists all IDs for review, including previous entries. One receipt covers the exact combined snapshot. A wording-only edit may alert, so review substance first. Unrelated and own commits do not cause a second launch. The default is a single dry check. Watch polls every 300 seconds with exponential error backoff to one hour. It rotates two local logs at approximately 64 KiB each. The JSON state is local to all worktrees of this clone. It is recoverable from the standalone receipt line in pushed CODEX.md. Only a matching remote receipt counts as pushed.

### Manual handoff

1. Stop watching. Inspect the outstanding entries, replies and budget. If other work is active, the checkout is not suitable or approval is unclear, wait. Prefer a dedicated clean worktree with the protocol present. To use an existing manually opened chat, give it the displayed SHA, IDs, pin and remaining approved budget. Have it follow AGENTS.md and include a standalone `Director-receipt: PIN` line in its dated reply, substituting the full pin. Verify the push before closing.
2. Alternatively, after confirming exclusive idleness and a specific approved CPU budget, manually start one fresh CLI run. Replace PIN and MINUTES with the displayed digest and approved whole minutes per specialist, maximum 30. Do not restart or extend a consumed allocation. The budget is passed to the lead as an instruction, not an OS-enforced quota.

```sh
python3 tools/director_watch.py --https --start PIN --confirm-idle --cpu-minutes MINUTES
```

3. The supervisor verifies the pin again. It holds an exclusive lock, writes pending state before invocation and checks for a published receipt after success. It never guesses a session ID or types into a terminal. Manual desktop sessions do not take this lock. Do not launch one concurrently. If a CLI run cannot push due to sandbox permissions, review its work and finish the handoff manually. A nonzero exit, quota exhaustion, interruption or missing receipt leaves a hold. A changed directive requires fresh review. For explicit local deferral use `--blocked PIN` with --https and publish the blocker in CODEX.md through the normal process. Only after resolving a hold and rechecking quota, budget and idleness may Nick add --retry to the one-shot command. There is no unattended retry.

## Exclusive foreground controller

Nick starts this mode only when the linked checkout is dedicated to this
controller. Do not run another chat, watcher, agent or Git operation on that
checkout. Its common Git directory lock excludes other supervisors, including
the manual launcher. It cannot prevent an independent desktop chat from
writing files. Stop an existing watch first. Use a new branch and directory
for the first setup from the up-to-date repository.

```sh
git worktree add -b codex/director-local ../santai-controller origin/main
cd ../santai-controller
python3 -m unittest tests.test_controller tests.test_controller_publish tests.test_director_watch -v
python3 tools/director_watch.py --check-cli
python3 tools/director_watch.py --https --dry-run
```

Subsequent sessions can reuse a clean dedicated checkout. Verify the branch
and pending work before launch. The following example authorizes up to two
new allocations over eight hours, each limited to the smaller of 15 minutes
and the director's approved allowance. Only run this command if those limits
and exclusive control are intended.

```sh
python3 tools/director_watch.py --https --controller --confirm-exclusive \
  --runs 2 --session-minutes 480 --cpu-minutes 15
```

The first poll is immediate. Later polls are five minutes apart. Only the
latest `## RD-NNN` section is eligible. Give it one unindented line in this
format, changing the ID and limits as appropriate.

```text
Allocation ID RD-005-R8: up to 15 CPU-minutes per specialist, at most two proof specialists.
```

This is the already completed allocation. Never reuse an ID. The section
number must match. Use one or two specialists, whole minutes and a unique
ID. A replay, commentary change or cross-repository update cannot renew
an answered allocation. The controller checks GitHub receipts, pins both
director files and fast-forwards a clean linked codex/director-* branch
before launch. It refuses divergent branches, changed supervisor or AGENTS
instructions and malformed allocation lines. No resets, stashes or force pushes.

One foreground-owned `codex exec` process group runs at a time. The session
clock includes waiting. A child has a conservative wall deadline including
handoff and an inherited per-process CPU limit. Each specialist must run
single-threaded and account for its own CPU. The operating system limit
does not sum CPU across separate workers or remote services. Never detach
workers. Child output is discarded. Only state changes go to the console.
No unattended changes to credentials, sandbox or approval policy are made.
The controller handles Git operations. The child reads the pinned checkout,
writes the validated results locally and never needs Git metadata access.
For --https the controller uses the installed gh credential helper for
this push only. It does not modify Git configuration. It rechecks the tip
before publication and verifies the receipts after a non-force push.

Starting exclusive mode authorizes the parent to publish only a completed
handoff. The child must update STATUS.md and append to CODEX.md under
coordination/, including both receipts and a standalone
`Controller-ready: ID SHA` line with the allocation ID and pinned main SHA.
DECISIONS.md may be appended. Other changes are limited to new UTF-8 files
directly under research/ or solvers/experiments/ followed by the specialist
(lead, math or exact) and round directory (for example math/r11/).
Allowed extensions are md, txt, json, csv, py, cpp, h and hpp. The total
handoff limit is 8 MiB. Before staging newly generated research .txt logs,
the controller strips trailing spaces and tabs and removes extra blank
lines at the end. It retains internal spacing. Source and Markdown files
remain unchanged. Git still checks the entire staged diff for whitespace
errors and reports up to three offending locations. Unexpected changes, pre-staged files, missing
approval, a changed tip or a failed push stop publication for review.
Inspect `git status -sb`, `git diff` and `git diff --cached` before recovery.
Preserve unfinished work. Do not delete the ledger or reset the checkout.

Stop with Ctrl-C or from another terminal in the repository run

```sh
touch "$(git rev-parse --path-format=absolute --git-common-dir)/director-watch/PAUSE"
```

Local PAUSE and expiry are checked during child execution. A remote standalone
PAUSE in the latest section or a closed certificate stops work at the next
poll. A changed directive during execution stops the child for review. The
controller sends termination to the process group on interruption or expiry.
Check for any unfinished work before restarting.

The persistent ledger is `director-watch/allocations.json` under the common
Git directory. It records pending intent before launch. Both standalone
`Director-receipt: PIN` and `Allocation-receipt: ID PIN` must reach main.
A failed run, crash, quota error or missing receipt blocks automatic starts,
even across restarts. Inspect the ledger, Git status, local commits and
remote replies. Resolve outstanding work manually and publish the pinned
receipts with a clear outcome including any blocker. Run the following command after publishing the handoff.

```sh
python3 tools/director_watch.py --https --reconcile
```

It verifies both remote receipts against the local pending ID and pin before
recording completion. It never starts a child, clears a failed allocation
without receipts or renews the budget. Review any PAUSE before clearing it.
The same verification runs at the next controller check.

## CLI discovery

The controller checks the CLI version and exec help at startup, before
reserving an allocation. Test from the Terminal that will run it with
`python3 tools/director_watch.py --check-cli`. This launches no model.
The search order is an explicit absolute `CODEX_BIN` override, the codex
executable on PATH, then the CLI bundled in /Applications/ChatGPT.app.
An invalid override stops startup. If needed, set the override in that
Terminal to the absolute path of your installed executable. No shell profile
or new installation is required for the bundled version.
