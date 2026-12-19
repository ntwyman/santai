# Local director check-in · RD-003

This is a user-started foreground tool for this repository on macOS or Linux. No daemon, credentials, permissions or installation changes are needed. Polling never launches a model. The ChatGPT desktop bundle here supplied codex-cli 0.179.0-alpha.5.1. I checked `codex --version`, `codex --help` and `codex exec --help`. The supported one-shot command is `codex exec PROMPT`. There is no reliable idle signal for an independent desktop chat in those commands. **Only Nick can authorize one manual start after checking all sessions are idle.** The watcher cannot wake the desktop thread by itself.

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
