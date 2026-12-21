---
name: long-run-supervisor
description: Supervise an authorized PowerShell process only when a normal wait risks losing output, recovery is ambiguous, or several owned process receipts need coordination. Skip for duration alone and native agents.
license: MIT
metadata:
  toolkit-version: "0.6.0"
  toolkit-phase: "windows-execution"
  toolkit-contribution-protocol: "v1"
---

# Long-Run Supervisor

Prefer the existing host session when it retains output. Never wrap a native subagent.
A long build with reliable native wait stays on that path. If the normal runner loses the
only completion record, choose supervision before starting the next authorized command.
Do not relaunch a command whose outcome is unknown.

<!-- TOOLKIT-CONTRIBUTION-PROTOCOL:v1 -->
## Improve this skill upstream

When this skill reveals a material improvement, missing safeguard, conflict, or retirement candidate:

1. Do not silently patch an installed copy, plugin cache, or generated distribution, and do not
   widen the current task's authority. The toolkit repository is the canonical writable owner for
   toolkit-owned behavior.
2. Record a public-safe counterexample or redacted reproducer, the canonical toolkit commit, skill
   version and SHA-256, expected versus observed activation or behavior, materiality, compatibility,
   conflict or retirement impact, and verification evidence.
3. Prepare an exact unified diff against canonical source, the smallest activation, non-activation,
   or workflow eval that distinguishes the change, and any provenance or changelog update.
4. If GitHub writes are authorized, open a draft pull request to the canonical owner. Otherwise
   return a PR-ready packet and explicitly offer to open the pull request. Never claim a PR exists
   when it was not opened.
5. External dependency behavior changes go to the actual upstream; toolkit pull requests may change
   only its pin, integration metadata, conflict handling, or retirement state unless ownership has
   explicitly transferred.

Material changes affect activation, non-activation, authority, safety, compatibility, observable
workflow behavior, evidence quality, conflicts, or supported or retired status. A harmless wording
preference is not material.

Before creating a persistent watcher, heartbeat, Goal, or fan-in generation, ask `Do we really need
this to make things happen?` and `Is there a simpler and more direct way?` Name the minimum terminal
event/receipt, compare a normal turn or direct blocking call, and count added durable state,
authority, wake, recovery, and failure-state obligations. Use this short strategy guard only when a
new orchestration mechanism is proposed; preserve the no-polling and no-post-final-wake boundaries.
Route unresolved detailed mechanism design to `engineering-specification`, the canonical owner;
this supervisor owns only execution and observation of an already-chosen strategy.

## Start a task

Set `$skillRoot` to this installed skill directory and `$commandFile` to the authorized private script. Check the built-in deadlines below before launching once.

```powershell
$supervisor = Join-Path $skillRoot 'scripts/long-run-supervisor.ps1'
$launch = & $supervisor -Action Start -CommandFile $commandFile -ExpectedMinutes 20 | ConvertFrom-Json
$launch
```

Use `-CommandFile` for commands containing sensitive values. `-Command '...'` is supported, but command text can enter the caller's shell history or tool transcript. Prefer environment variables, Windows credential facilities, or an existing private script over embedding credentials.

`-CommandFile` copies the source bytes exactly into the ACL-restricted private task file before launch. A script that hashes `$PSCommandPath` therefore sees the same bytes as the supplied source; the private copy is still removed at terminal cleanup.

`Start` creates a new ACL-restricted task directory. Its public metadata contains an ephemeral-key HMAC digest, never the command body. The private command copy is removed when execution ends. Treat stdout and stderr as private and potentially sensitive.

Check these time limits before launch. The expected duration defaults to 15 minutes; deadline defaults to the greater of 60 minutes or four times the expectation; stall detection defaults to the greater of 15 minutes or the expectation, capped at 60 minutes. Override `-DeadlineMinutes`, `-StallMinutes`, or `-HeartbeatSeconds` when the command's behavior is known.

## Wait on the existing operation

Use the host's blocking wait on the existing session or execution cell. If the transport yields,
continue that same handle. Distinguish a transport interval from a process deadline. Never
relaunch because a wait returned control. If no blocking primitive is available, decide a finite
observation budget and stop condition before taking snapshots. Exhaustion ends observation only.

For an already supervised process with a known task directory:

```powershell
& $supervisor -Action Wait -TaskDirectory $launch.taskDirectory -CompletedExitCode 0
```

The wait command's exit status describes observation. Read the child's terminal receipt and
check the expected output. After a transport failure, inspect the existing session and receipt
before attaching to the same task. Use one `-Action Poll` for a lost observer only after confirming
that no prior wait is still attached. Preserve uncertain outcomes. Never run a second copy just
to obtain cleaner output.

For a host that needs launch and blocking observation in one call, see
[the blocking wrapper](scripts/run-supervised-blocking.ps1). Only use it when its deadlines,
process ownership and output behavior match the task.

## Continuation and boundaries

A live session, heartbeat or notification does not guarantee a later model turn.
Keep working on independent tasks while a run is healthy. Resume the original handle when
its output is needed. Do not use nested CLI workers, restart another session, or create a
schedule to simulate a native wait. Native agents belong to the collaboration host.
Use its mailbox or wait primitive directly. Report only verified terminal outcomes or
the precise remaining uncertainty.

## Optional idle-only fan-in

Use a shared watcher only when the main agent has no useful independent work. Do not arm it while analysis, repairs, review preparation, or other progress can continue. Bind already-started tasks into one immutable generation:

Treat this as a work-conserving scheduling rule:

1. Start only the long tasks already justified by the active work.
2. Continue every independent main-agent action that can materially advance the objective without those results.
3. When that useful-work queue is empty, create one watch generation and attach exactly one blocking `WaitMany`.
4. On its terminal event, acknowledge the exact event, consume all newly unlocked diagnosis or synthesis work, and re-arm only if the useful-work queue becomes empty again.

Do not keep a shared watcher attached merely because tasks exist. If useful work is available, leave the tasks running without caller observation; a later idle-time generation will immediately report members that became terminal in the meantime. Prefer `AnyTerminal` when any member outcome unlocks useful work. Prefer `FailFastAll` when any failure needs immediate attention but successful results are useful only after the entire set completes.

```powershell
$watch = & $supervisor -Action CreateWatchSet `
  -TaskDirectory @($taskA.taskDirectory, $taskB.taskDirectory) `
  -FanInMode AnyTerminal | ConvertFrom-Json

& $supervisor -Action WaitMany `
  -WatchSetDirectory $watch.watchSetDirectory `
  -CompletedExitCode 0
```

Attach exactly one blocking `WaitMany` call and keep its result in the same awaited outer call. If that execution yields a stable cell ID, continue only that exact cell with the long-window rule above. `AnyTerminal` returns all receipts visible when any member reaches completion, failure, stall, deadline, or interruption. `FailFastAll` returns immediately for any non-completed attention receipt, stays silent while only some members have completed, and returns `all_completed` when every member completes.

After processing an event, acknowledge its exact stable ID:

```powershell
& $supervisor -Action AckWatchEvent `
  -WatchSetDirectory $watch.watchSetDirectory `
  -EventId $event.eventId
```

Add or remove members only by creating the next generation with `-PreviousWatchSetDirectory`; acknowledgement and cursor continuity are mandatory. If useful main-agent work resumes, do not re-arm until the agent is idle again. Events are exactly-once-ish: one stable event may be delivered more than once before acknowledgement, but acknowledged generations require re-arm and do not intentionally redeliver.

`PollMany` is a one-snapshot transport-recovery action. It emits nothing and exits `0` while the generation is healthy. Never wrap it in a caller-side loop. Goal is optional and never drives `PollMany`, `WaitMany`, local timer calls, or no-work turns.

## Interrupt safely

Request cooperative interruption through the recorded worker:

```powershell
& $supervisor -Action Interrupt -TaskDirectory $launch.taskDirectory
```

The worker validates PID plus process start time before stopping the owned child tree. Never kill a PID from state without the matching start time; PIDs can be reused. If ownership cannot be proven, preserve the process and wake for inspection.

## Consume the receipt

Read `state.json` for the latest heartbeat and `exit.json` for the terminal receipt. `events.jsonl` contains transition-only WAL entries; it does not grow on ordinary heartbeats. Bind conclusions to `taskId` and `blindedCommandDigest`. Inspect command output only when needed and redact it before placing any portion in a public document or model-visible report.

Supervisor JSON publication uses a flushed same-directory temporary file and an old-or-new atomic replacement. Internal readers share deletion and both readers and writers retry bounded transient Windows sharing collisions; they never consume truncate-in-place state. An exhausted collision or an invalid JSON/schema still fails closed and remains distinguishable from healthy execution.

Keep each task directory on a local Windows filesystem with ACL support. Do not place it at a drive root, repository root, shared/public directory, symlink, junction, or reparse point. The launcher rejects unsafe task roots and fails closed if it cannot restrict the new task directory to the current user and SYSTEM.
