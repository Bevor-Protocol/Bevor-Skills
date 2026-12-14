# Findings

Reviewed: 2026-12-06

## Don't duplicate

Check `bevor findings list` first (`--level` and `--type` narrow it): each finding comes with its node, lines and the start of its explanation. Compare by root cause and location, not title. `bevor findings view ID` shows one in full. To correct a finding, pass only what changes:

```bash
bevor findings edit FINDING_ID --level medium --explanation "Updated text."
```

`edit` takes `--type`, `--level`, `--name`, `--explanation`, `--recommendation` (`""` clears it), `--poc`, or `--file edit.yaml` with the same fields.

## Adding

Writes apply to HEAD (or `--version`) as soon as they run.

| Input | Command |
| --- | --- |
| Inline YAML | `bevor findings add - <<'EOF' ... EOF` |
| A YAML file or a directory of them | `bevor findings add findings.yaml` or `bevor findings add findings/` |
| JSON: a list, or an object with a `findings` list | `bevor findings add findings.json` |
| One finding as flags | `bevor findings add --type TYPE --level LEVEL --name NAME --explanation TEXT --node NODE` |
| A static analyzer's SARIF | `bevor findings add results.sarif` |

Each YAML document is one finding; separate them with `---`. Write prose fields as `>-` blocks: a plain value breaks on `: ` or a leading backtick. JSON uses the same fields.

## Fields

| Field | Required | Meaning |
| --- | --- | --- |
| `type` | yes | The vulnerability class, such as `reentrancy` or `access-control`. |
| `level` | yes | `critical`, `high`, `medium`, `low`, or `info` (no direct security impact). |
| `name` | yes | A short title naming the root cause. |
| `explanation` | yes | Preconditions, attacker capabilities, the path, and the effect. |
| `recommendation` | no | A concrete fix. |
| `poc` | no | Reproduction steps or a test reference. |
| `node` | yes | Where the issue is, named as in the [graph commands](graph-navigation.md#naming-a-node). |
| `entrypoint` | no | The entrypoint it was found through; it must reach the node. |

The tool isn't a field: it's the name set with `bevor tool`, or `--tool` on the command. For columns or offsets, `node` also takes a mapping with `strategy: physical`, `uri`, and `startLine`/`endLine` (optionally `startColumn`/`endColumn`), `charOffset`/`charLength`, or `byteOffset`/`byteLength`.

## Where it lands

- `node` can be any function, modifier, state variable, or contract, reachable or not. A file and line lands on the smallest node containing it; a range past the end of a function lands on its contract; a line no node contains, such as a pragma, is rejected.
- Deploy scripts and tests aren't in the graph. Put the finding on the node they affect, such as the `initialize` or constructor a script misconfigures, and name the real file and lines in the `explanation`.
- Coverage follows `entrypoint`: that entrypoint is marked partially covered by your tool. Without one, every entrypoint that reaches the node is; a finding on an entrypoint takes that entrypoint.

## SARIF

Add it directly; don't rewrite it as YAML.

- The tool is each run's `runs[].tool.driver.name`, and `--tool` isn't accepted. Fix the name in the file first if it doesn't match how the analyzer already appears in Bevor.
- Results are placed by file region, or by symbol name if that's all they give. Results matching no node or several, or with no location, are skipped with the reason.
- SARIF levels don't map exactly to Bevor's; check them after adding.

## Output

`add` prints each stored finding's id, name, and node (`--json`: `{"results": [...], "skipped": [...]}`). If anything is skipped it lists why and exits 1, but the rest are stored: fix and re-add only the skipped ones, or you'll duplicate the others.
