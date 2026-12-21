[CmdletBinding()]
param()

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$skillRoot = Split-Path -Parent $PSScriptRoot
$skill = (Get-Content -Raw -LiteralPath (Join-Path $skillRoot 'SKILL.md')) -replace '\s+', ' '
$metadata = Get-Content -Raw -LiteralPath (Join-Path $skillRoot 'agents/openai.yaml')

# Runtime tests cover the processes and receipts. Keep the routing and recovery guidance
# aligned with those contracts across line wrapping, section moves and host API changes.
$rules = [ordered]@{
    'supervision trigger'   = @('losing output', 'recovery is ambiguous', 'owned process receipts')
    'direct path'           = @('reliable native wait', 'Never wrap a native subagent', 'mailbox or wait primitive directly')
    'single launch'         = @('-Action Start -CommandFile', 'Do not relaunch a command whose outcome is unknown')
    'transport yield'       = @('continue that same handle', 'transport interval from a process deadline')
    'bounded observation'   = @('finite observation budget', 'Exhaustion ends observation only')
    'wait and readback'     = @('-Action Wait -TaskDirectory', "child's terminal receipt", 'check the expected output')
    'lost observer'         = @('-Action Poll', 'no prior wait is still attached', 'Preserve uncertain outcomes')
    'turn boundary'         = @('cannot resume the agent after a final reply', 'original task ID and receipt', 'next authorized turn')
    'no artificial wake'    = @('Do not use nested CLI workers', 'schedule to simulate a native wait')
    'idle fan-in'           = @('only when the main agent has no useful independent work', 'one immutable generation')
    'shared wait'           = @('-Action CreateWatchSet', '-Action WaitMany', 'AnyTerminal', 'FailFastAll', 'all_completed')
    'event recovery'        = @('-Action AckWatchEvent', '-EventId $event.eventId', '-PreviousWatchSetDirectory', 'stable ID')
    'single snapshot'       = @('PollMany', 'Never wrap it in a caller-side loop')
}
$missing = foreach ($rule in $rules.GetEnumerator()) {
    foreach ($fragment in $rule.Value) {
        if (-not $skill.Contains($fragment, [StringComparison]::OrdinalIgnoreCase)) {
            "$($rule.Key) lacks '$fragment'"
        }
    }
}
foreach ($fragment in @(
    '$long-run-supervisor',
    'native wait',
    'same operation',
    'allow_implicit_invocation: true'
)) {
    if (-not $metadata.Contains($fragment, [StringComparison]::Ordinal)) {
        $missing = @($missing) + "Agent metadata lacks '$fragment'"
    }
}
if ($missing) {
    throw ($missing -join [Environment]::NewLine)
}

[pscustomobject]@{
    guidanceContracts = $rules.Count
    transportResumeFallbackContract = 'passed'
    metadata = 'current'
} | ConvertTo-Json -Compress
