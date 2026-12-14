# Findings and coverage

Reviewed: 2026-12-06

## Existing findings

`bevor findings list` shows each finding's node, source lines, and the start of its explanation. Filter by `--level` or `--type`, and use `bevor findings view ID` for the full record. Compare root cause and location when deciding whether a finding already exists. To correct an existing finding, pass only the fields that change.

```bash
bevor findings edit FINDING_ID --level medium --explanation "Updated text."
```

`edit` takes `--type`, `--level`, `--name`, `--explanation`, `--recommendation` (`""` clears it), `--poc`, or `--file edit.yaml` with the same fields.

## Carried findings

`bevor findings diff` shows what changed from the previous version. If a carried finding needs review, use `bevor findings edit ID ...` to update it, `bevor findings acknowledge ID...` if it still holds as written, or `bevor findings delete ID` if it no longer applies. Editing also acknowledges the finding. You can acknowledge several IDs in one call.

## Adding

Writes apply to HEAD immediately, or to the version specified with `--version`. Agents writing under the same tool share its findings and coverage on that version.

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

## Coverage

A finding records partial coverage for the specified `entrypoint`. If the finding is on an entrypoint, Bevor uses that entrypoint. Otherwise, omitting `entrypoint` gives partial coverage to the entrypoints that reach the finding's node.

`bevor analyses cover ENTRYPOINT...` records completed coverage for the entrypoints you reviewed. Pass related IDs together when convenient. `--all` marks every entrypoint on the version, including inherited dependency entrypoints, so use it only after reviewing them all. With a tool configured, the command also reports how many entrypoints still need review.

## SARIF

Add it directly; don't rewrite it as YAML.

- The tool is each run's `runs[].tool.driver.name`, and `--tool` isn't accepted. Fix the name in the file first if it doesn't match how the analyzer already appears in Bevor.
- Results are placed by file region, or by symbol name if that's all they give. Results matching no node or several, or with no location, are skipped with the reason.
- SARIF levels don't map exactly to Bevor's; check them after adding.

## Output

`add` prints each stored finding's id, name, and node (`--json`: `{"results": [...], "skipped": [...]}`). If anything is skipped it lists why and exits 1, but the rest are stored: fix and re-add only the skipped ones, or you'll duplicate the others.
