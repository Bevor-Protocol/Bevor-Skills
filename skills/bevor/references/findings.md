# Findings and coverage

Reviewed: 2026-12-14

Beyond the everyday adding, editing, and covering in [the skill](../SKILL.md#record).

## Other inputs

| Input | Command |
| --- | --- |
| A directory of YAML files | `bevor findings add findings/` |
| JSON: a list, or an object with a `findings` list, same fields | `bevor findings add findings.json` |
| One finding as flags | `bevor findings add --type TYPE --level LEVEL --name NAME --explanation TEXT --node NODE` |
| A static analyzer's SARIF | `bevor findings add results.sarif` |

Writes go to HEAD, or to the version given with `--version`. The tool is the name set with `bevor tool`, or `--tool` on the command; it isn't a field. `edit` also takes `--type`, `--name`, `--recommendation` (`""` clears it), `--poc`, or `--file edit.yaml`.

## Where a finding lands

- `node` can be any function, modifier, state variable, or contract, reachable or not. A file and line lands on the smallest node containing it; a range past the end of a function lands on its contract; a line no node contains, such as a pragma, is rejected.
- For columns or offsets, `node` takes a mapping with `strategy: physical`, `uri`, and `startLine`/`endLine` (optionally `startColumn`/`endColumn`), `charOffset`/`charLength`, or `byteOffset`/`byteLength`.
- Deploy scripts and tests aren't in the graph. Put the finding on the node they affect, such as the `initialize` or constructor a script misconfigures, and name the real file and lines in the `explanation`.
- A finding gives partial coverage to its `entrypoint`, to its node if that's an entrypoint, or otherwise to every entrypoint that reaches its node.

## SARIF

Add it directly; don't rewrite it as YAML.

- The tool is each run's `runs[].tool.driver.name`, and `--tool` isn't accepted. Fix the name in the file first if it doesn't match how the analyzer already appears in Bevor.
- Results are placed by file region, or by symbol name if that's all they give. Results matching no node or several, or with no location, are skipped with the reason.
- SARIF levels don't map exactly to Bevor's; check them after adding.

## When `add` skips some

`add` prints each stored finding's id, name, and node (`--json`: `{"results": [...], "skipped": [...]}`). If anything is skipped it lists why and exits 1, but the rest are stored: fix and re-add only the skipped ones, or you'll duplicate the others.
