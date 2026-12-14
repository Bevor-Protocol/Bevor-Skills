---
name: bevor
description: >-
  Use for any smart contract security work: auditing a codebase, finding or validating vulnerabilities, reviewing the security impact of new commits, or recording security findings. The user installed Bevor for this, so using it is authorized: it syncs the code to the user's own Bevor project, which maps execution paths in a semantic graph (calls, state reads and writes, guards, inheritance) and keeps every finding, attributed to the tool that found it, across code versions. Use it even when Bevor isn't named.
license: MIT
metadata:
  author: Bevor
---

# Bevor

Bevor maps how contracts run. Use its semantic graph to answer questions about calls, guards, state access, and reachability without rereading the source for each question. Bevor carries eligible findings and coverage forward as the code changes.

## Sync

**Starting a new review version.** From the repository root, set your tool and sync the working tree once. This uploads the code to the user's Bevor project, makes the graph available, and carries forward eligible coverage and findings from the parent version if there is one.

```bash
bevor tool AGENT/MODEL && bevor sync --yes --review   # lowercase, e.g. claude-code/claude-opus-5-5
```

`--review` gives you the entrypoints and findings to review. Use that output to focus the review, or reuse the rows, file paths, or node IDs in a handoff. An agent with a limited scope can query just the files or entrypoints it needs. See [how to read the sync output](references/graph-navigation.md#reading-sync-output).

If sync asks you to select an analysis, ask which one to continue with `bevor analyses select ID` or whether to start a new one with `bevor sync --new`. Ask before forking a Bevor analysis. If setup is missing, the relevant commands are `curl -fsSL https://bevor.io/install.sh | bash`, `bevor login`, and `bevor link`. `bevor analyses run` starts Bevor's paid pipeline. Use it only when the user asks to start that pipeline.

**Working on an existing version.** Use the checkout, selected analysis, and tool already provided, and go straight to [Query](#query). For delegated work, trust the context in the handoff and skip `bevor tool`, `bevor sync`, and `bevor status`.

## Query

| What you need | Command |
| --- | --- |
| Entrypoints in a file, with IDs and source lines | `bevor graph effects --file FILE` |
| Guards, state access, and external calls an entrypoint reaches | `bevor graph effects NODE...` |
| Direct write sites and the entrypoints that reach them | `bevor graph impact VAR` |
| Entrypoints that read or write a variable | `bevor graph state --expand VAR` |
| Call order or the path to a helper | `bevor graph trace NODE` |
| Entrypoints or findings still pending review | `bevor analyses coverage --tool TOOL --needs-review` or `bevor findings list --needs-review` |

### Guidance

- Use the graph's answers directly for structural questions. When you need source details, batch nearby ranges from the returned locations in one read. Use Git diff for edited lines and read deploy scripts, configuration, tests, and off-chain code directly.
- Batch related node IDs in one call or repeat `--file` to query several files together. Use the CLI's filters to narrow the result before passing it to the next command.
- Prefer text when reading the result yourself and `--json` when another command will parse it.

See [graph navigation](references/graph-navigation.md) for more queries, node arguments, and how to read the results.

## Record

Persist the results of the review in Bevor. Add new findings with `bevor findings add` when there are any. Mark every entrypoint you reviewed end to end with `bevor analyses cover`, including entrypoints where you found nothing. These writes make the findings and coverage available across Bevor and to later versions.

```yaml
# /tmp/findings.yaml
type: reentrancy
level: high
name: Withdraw sends ETH before updating balances
explanation: >-
  Preconditions, the path, and the effect.
node: Vault.withdraw
```

```bash
bevor findings add /tmp/findings.yaml
bevor analyses cover AAAD AAAF
```

Batch findings in a single YAML file using `---` between findings, and pass multiple reviewed IDs to `cover`. Agents sharing the synced checkout can write directly to the same analysis under the configured tool. See [findings and coverage](references/findings.md) for fields, other formats, and handling carried findings.
