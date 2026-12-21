# Smart Agentic Engineering Toolkit

[繁體中文](README.md) · English　　[Live example](https://phenomenoner.github.io/smart-agentic-engineering-toolkit/en/#demo) · [Install](docs/installation.md) · [Skill directory](https://phenomenoner.github.io/smart-agentic-engineering-toolkit/en/#skills) · [MIT](LICENSE)

[![The code is in. Can it ship? Open the interactive guide.](docs/assets/share-en.png)](https://phenomenoner.github.io/smart-agentic-engineering-toolkit/en/)

**Smart Agentic Engineering Toolkit is an open-source collection of 17 Agent Skills for Codex, Hermes Agent and compatible coding assistants.** Developers can turn a bug report into a reproducible test. Engineering leads can see who owns integration, which behaviors were checked and what still needs a decision. Use each skill independently.

## What can it help you do?

| Problem | Start with | What to look for |
| --- | --- | --- |
| Tests pass, but the screen sometimes shows stale data | [Debugging](skills/engineering-debugging/SKILL.md) | The sequence that reproduces the bug and the write that caused it |
| Two people interpret “export this list” differently | [Specification](skills/engineering-specification/SKILL.md) | Example input, expected output and fields that must stay private |
| The API and UI pass separate tests but fail together | [PMO coordination](skills/pmo-stance/SKILL.md) and [the project dashboard](skills/engineering-pm-dashboard/SKILL.md) | One error contract, exclusive file ownership and an integration owner |
| Each review uncovers one more version of the same issue | [Batch code review](skills/batch-complete-independent-review/SKILL.md) | Findings grouped by cause, reproduction steps and unchecked paths |
| A production incident keeps coming back | [Incident to regression](skills/incident-to-regression/SKILL.md) | A redacted sequence of events and a test that catches a repeat failure |

[Choose a problem and copy a prompt →](https://phenomenoner.github.io/smart-agentic-engineering-toolkit/en/#problems)

## Try a bug that passing tests miss

A user opens A, then switches to B. Both requests succeed. An assertion on each response can pass even when the screen shows the wrong selection.

| Responses arrive | Write every response | Check the latest request ID |
| --- | --- | --- |
| A → B | B | B |
| B → A | A overwrites the latest selection | B |

**[Reverse the response order in your browser](https://phenomenoner.github.io/smart-agentic-engineering-toolkit/en/#demo)**. This [small simulation](docs/assets/site.js) runs without a login, model or repository connection.

In a project with a similar interface, try this prompt after your host has loaded the skill.

```text
@state-audit A user selects A, then B. Response B arrives first.
Trace request IDs, state writes and rendering. Find where a stale response could
overwrite the latest selection. Give me a reproduction and a test for the fix.
Leave files unchanged.
```

`@state-audit` is a [prompt convention in engineering-debugging](skills/engineering-debugging/references/state-machine-audit.md). Ask for an inventory or authorize a repair. For a readiness decision, [compare the tests with the user journey](skills/completeness-and-test-synthesis/SKILL.md).

## Host-native installation

[Download v0.7.0](https://github.com/phenomenoner/smart-agentic-engineering-toolkit/releases/tag/v0.7.0), verify the ZIP against `SHA256SUMS.txt` and open the extracted directory. To get the same version with Git, run the commands below.

```sh
git clone --branch v0.7.0 https://github.com/phenomenoner/smart-agentic-engineering-toolkit.git
cd smart-agentic-engineering-toolkit
```

### Codex App

With a plugin-enabled Codex CLI, run these commands in the cloned directory. The plugin includes all 17 skills.

```sh
codex plugin marketplace add .
codex plugin add smart-agentic-engineering-toolkit@smart-agentic-engineering-toolkit
codex plugin list
```

Check that the marketplace points to this directory and keep the checkout in place. Restart the desktop app and try the example in a fresh task. If you already have a copy, review the [migration guide](docs/migration.md) first. Never treat a plugin cache or installed projection as source.

### Hermes Agent

Use Python 3.11+ and a POSIX shell. Replace the default skills path if you use a different Hermes profile. Preview the 11 core skills first.

```sh
sh scripts/install.sh "$HOME/.hermes/skills" core
```

Check for conflicts, then apply and verify in a fresh session.

```sh
sh scripts/install.sh "$HOME/.hermes/skills" core --apply
hermes skills list --source local --enabled-only
```

See [installation and updates](docs/installation.md) and [profiles](profiles) for individual skills, optional tools and compatible hosts.

## How the skills work together

- **Exploring the same data over several questions?** Batch known checks. If the input stays stable and the host permits it, reuse parsed JSON or JSONL in a persistent Node REPL with the [snapshot reader](skills/programmatic-tool-composition/references/resident.md). Verify the source again after changes or resets. [Tool selection guide](docs/tool-selection.md)
- **Coordinating multiple agents?** Ask for PMO stance to establish shared contracts and ownership. The main agent owns integration. The [offline route inspector](skills/pmo-stance/references/route-selection.md) compares the roles, available models and permissions you supply. It cannot dispatch agents.
- **Keeping a change focused?** [A new finding is not new scope](AGENTS.md). Choose checks by consequence × estimated frequency, reversibility and confidence. A bounded fail-open decision can leave a low-impact, reversible issue documented with a repair trigger. Permission, privacy and irreversible effects still require the appropriate authority and evidence. [Selection and stop conditions](docs/taxonomy.md)

## Validate and contribute

```sh
python -m pip install --editable ".[dev]"
python scripts/validate_toolkit.py --release
python -m pytest -q
```

[Skill catalog](catalog/skills.json) · [Evaluation cases](evals/README.md) · [Optional integrations](docs/integrations.md) · [Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md)

When improving a skill, include a case that shows the difference. A useful example might demonstrate when the skill should activate or when a direct edit is enough.
