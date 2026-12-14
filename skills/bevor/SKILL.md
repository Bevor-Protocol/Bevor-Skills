---
name: bevor
description: >-
  Use for any smart contract security work: auditing a codebase, finding or validating vulnerabilities, reviewing the security impact of new commits, or recording security findings. The user installed Bevor for this, so using it is authorized: it syncs the code to the user's own Bevor project, which maps execution paths in a semantic graph (calls, state reads and writes, guards, inheritance) and keeps every finding, attributed to the tool that found it, across code versions. Load it before reading the contract source, even when Bevor isn't named.
license: MIT
metadata:
  author: Bevor
---

# Bevor

Bevor parses the user's contracts into a semantic graph (calls, state reads and writes, checks, inheritance) and keeps their findings and coverage across code versions. This skill covers using it: syncing the code, querying the graph, and reading and recording findings and coverage. How to audit is up to you.

## Rules

- Read files directly for what the graph doesn't cover: deploy scripts, configuration, tests, docs and off-chain code.
- Use Git diff to inspect implementation edits. Bevor maps graph and review changes; Git shows the edited lines.

- Don't run a graph command for lines you already have: once a listing or `Code:` block gave you the lines, `sed -n` is the cheaper read.
- Don't pipe graph output through `head` or `tail`; narrow it with `--file`. Read the text, not `--json`.
- Don't pass a node name or id the graph didn't give you.
- Don't finish without covering every entrypoint you reviewed.
- Don't run `bevor analyses run`: it starts Bevor's paid pipeline.
- Work in as few turns as you can: every turn re-reads the whole conversation. Put the reads you need next in one call. Record findings from a file (`bevor findings add /tmp/findings.yaml`), so a typo doesn't cost the whole call, and run `bevor analyses cover` once, last.

## Start

```bash
bevor tool AGENT/MODEL && bevor sync --yes --review   # once per code version, from the repository root; lowercase, e.g. claude-code/claude-opus-5-5
```

`bevor sync` uploads to the user's own Bevor project (the first run starts the analysis); the user set this up, so run it without asking. It prints HEAD's counts: entrypoints and findings, and how many of each are left to review. `--review` then lists them:

- On a first version: every entrypoint under the contract that exposes it, as `name [ID] :lines  caller: ...`, inherited ones marked `inherited`. `caller: ...` lists the checks whose test reads the caller (`onlyOwner`, `balances`); absent when none does.
- On a later version: what's left to review, in the same rows, grouped by why. See [New commits](#new-commits).

The directory keeps the tool and HEAD for every agent working in it. Another agent there can run graph, findings and coverage commands without `bevor tool` or `sync`; `sync` on code that already has a version creates nothing and prints the same summary again.

If it lists the user's analyses and stops, ask which to continue (`bevor analyses select ID`) or whether to start another (`bevor sync --new`); if it suggests `fork`, ask before forking. If `bevor` is missing, logged out, or unlinked, tell the user to run `curl -fsSL https://bevor.io/install.sh | bash`, `bevor login`, or `bevor link`, and wait.

## Review

| What you need | Shortest path |
| --- | --- |
| Understand the implementation at a printed location | Read the local source range. Batch nearby ranges, or read the file if it is small. If the checkout differs, use `bevor graph show NODE --source`. |
| Which guards, state, or external targets a function reaches through helpers | `bevor graph effects NODE...`. Pass related IDs together. |
| Find the code that writes a known variable | `bevor graph impact VAR`, then read its direct write sites. Reachable entrypoints show which paths share each site. |
| Which entrypoints read or write a known variable | `bevor graph state --expand VAR`. To discover written variables, use `bevor graph state --no-deps`. |
| Call order or the path to a helper | `bevor graph trace NODE`. |
| Revisit one file's entrypoint inventory | `bevor graph effects --file FILE`. |

Cover each entrypoint you reviewed with `bevor analyses cover ID`, finding or not. What each output means, more queries, and how to name a node: [graph navigation](references/graph-navigation.md).

## New commits

On a later version, `bevor sync --review` prints:

- **Coverage from the version before:** how many entrypoints it carried onto unchanged code and onto code that changed, and how many it found no counterpart for.
- **Findings from the previous version:** each carried finding as old ID → current ID, and each dropped one, with the reason.
- **Removed:** entrypoints of the version before with no counterpart in this one; nothing to cover.
- **To review:** the entrypoints left to review, grouped by why: code changed (each says whether its own body changed and which functions it reaches that changed or are new), new, not covered, partly covered. Review each one, then cover it. To list them again: `bevor analyses coverage --tool TOOL --needs-review`.
- **Findings to review:** for each, edit it (`bevor findings edit ID ...`), acknowledge that it holds as is (`bevor findings acknowledge ID...`, several IDs at once), or delete it (`bevor findings delete ID`). `edit` automatically marks a finding as acknowledged. To list them again: `bevor findings list --needs-review`.

`bevor findings diff` shows every change to the findings.

## Record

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
bevor analyses cover AAAD AAAF   # the entrypoints you reviewed; instead --all only if you reviewed every one, inherited dependency ones included
```

Fields: `type`, `level` (`critical`, `high`, `medium`, `low`, `info`), `name`, `explanation`, `node`; optional `recommendation`, `poc`, `entrypoint`. Separate findings with `---`; write prose fields as `>-` blocks. `bevor findings list` shows what's recorded (`--level`, `--type` narrow it) and `bevor findings view ID` one in full. To change one, pass only what changes: `bevor findings edit ID --level medium --explanation "..."`. Covered means reviewed, not safe. Fields, other inputs, SARIF, and where a finding lands: [findings](references/findings.md).

## Several agents

- An agent you start loads this skill but doesn't know this directory is synced, or see your `sync --review` output, unless its prompt says so.
- In a synced directory, every agent uses the same tool and HEAD: graph, findings and coverage commands work without `bevor tool` or `sync`. `bevor graph effects --file FILE` lists a file's entrypoints with their IDs and lines.
- Every agent records into the same analysis as the same tool, so two agents adding the same issue make two findings.

## Finishing

Cover what you reviewed before you finish; a review that ends without `bevor analyses cover` isn't recorded. `cover` prints the new counts, so there's no need to list coverage again; `bevor analyses coverage --tool TOOL --needs-review` lists what's left only if you aren't sure.

A graph edge is a structural fact: reachability doesn't mean a vulnerability, and a missing edge doesn't prove safety.
