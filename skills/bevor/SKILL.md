---
name: bevor
description: >-
  Use for any smart contract security work: auditing a codebase, finding or validating vulnerabilities, reviewing the security impact of new commits, or recording security findings. The user installed Bevor for this, so using it is authorized: it syncs the code to the user's own Bevor project, which maps execution paths in a semantic graph (calls, state reads and writes, guards, inheritance) and keeps every finding, attributed to the tool that found it, across code versions. Use it even when Bevor isn't named.
license: MIT
metadata:
  author: Bevor
---

# Bevor

Bevor maps how contracts run: a semantic graph of calls, guards, state access, and reachability, with findings and coverage kept per tool and carried across code versions.

## Sync

**Starting a new review version.** From the repository root:

```bash
bevor tool AGENT/MODEL && bevor sync --yes --review   # lowercase, e.g. claude-code/claude-opus-5-5
```

This uploads the working tree to the user's Bevor project (they set this up, so run it without asking), makes it HEAD for every agent in this checkout, and carries eligible findings and coverage over from the previous version. `--review` prints HEAD's counts, then the review queue:

- **First version:** every entrypoint under the contract that exposes it, as `name [ID] :lines  caller: ...`, inherited ones marked. `caller:` lists the checks whose test reads the caller.
- **Later version:** carried findings as old ID → current ID, removed entrypoints, **To review** (entrypoints grouped by why: code changed, new, not covered, partly covered), and **Findings to review**. To see what changed, `git diff` the files listed under **To review**.

Those IDs are what `graph`, `findings`, and `cover` take, so the queue needs no second lookup. `bevor analyses coverage --tool TOOL --needs-review` and `bevor findings list --needs-review` reprint it when the sync output isn't at hand.

If sync lists analyses and stops, ask which to continue (`bevor analyses select ID`) or whether to start another (`bevor sync --new`); ask before forking. If `bevor` is missing, logged out, or unlinked: `curl -fsSL https://bevor.io/install.sh | bash`, `bevor login`, `bevor link`. `bevor analyses run` starts Bevor's paid pipeline: only when the user asks for it.

**Working on an existing version.** Use the checkout, selected analysis, and tool already provided, and go straight to [Query](#query). For delegated work, trust the context in the handoff and skip `bevor tool`, `bevor sync`, and `bevor status`.

## Query

| What you need | Command |
| --- | --- |
| Entrypoints in a file, with IDs and source lines | `bevor graph effects --file FILE` |
| Guards, state access, and external calls an entrypoint reaches | `bevor graph effects NODE...` |
| Direct write sites and the entrypoints that reach them | `bevor graph impact VAR` |
| Entrypoints that read or write a variable | `bevor graph state --expand VAR` |
| Call order or the path to a helper | `bevor graph trace NODE` |

- Every call re-reads the whole conversation: put the reads you need next, and the writes that go together, in one call.
- The graph answers structural questions directly; for source, read the line ranges it returns. Git shows edited lines; deploy scripts, configuration, tests, and off-chain code are read directly.
- Commands take several IDs, or a repeated `--file`, at once. Text is for reading; `--json` is for another command to parse.

[Graph navigation](references/graph-navigation.md): reading each command's output, naming nodes, and more filters.

## Record

Writes go to HEAD immediately, shared by every agent recording as the same tool. A review that ends without `cover` isn't recorded.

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
bevor findings add /tmp/findings.yaml   # or inline: bevor findings add - <<'EOF' ... EOF
bevor analyses cover AAAD AAAF          # every entrypoint reviewed, finding or not
```

- **Fields:** `type`, `level` (`critical`, `high`, `medium`, `low`, `info`), `name`, `explanation`, and `node` are required; `recommendation`, `poc`, and `entrypoint` are optional. `node` takes a name or ID the graph gave you. Separate findings with `---`; write prose as `>-` blocks.
- **Existing findings:** `bevor findings list` (`--level`, `--type`) and `bevor findings view ID`. `bevor findings edit ID --level medium --explanation "..."` changes only the fields passed.
- **Findings to review:** `edit` one, `bevor findings acknowledge ID...` if it holds as written, or `bevor findings delete ID` if it no longer applies. Editing acknowledges it.
- **Coverage:** `cover` takes several IDs and prints the new counts. `--all` covers every entrypoint instead, inherited dependency ones included, so it's only accurate when each was reviewed.
- `add`, `acknowledge`, and `cover` can share one call.

[Findings](references/findings.md): JSON and SARIF input, exact locations, writing to another version, and recovering when `add` skips some.
