# Graph navigation

Reviewed: 2026-12-09

## Reading sync output

`bevor sync --review` prints HEAD's counts and the review list. On the first version, it lists entrypoints under the contracts that expose them, marking inherited entries. Each row gives a node ID and source lines. A `caller` label identifies checks whose test reads the caller.

On a later version, the output summarizes carryover from the parent and separates these results.

- **Coverage carried forward** counts entrypoints with retained coverage and entries without a counterpart in the new version.
- **Findings from the previous version** maps carried finding IDs to their current IDs and gives the reasons for dropped findings.
- **Removed** lists earlier entrypoints with no current counterpart.
- **To review** groups current entrypoints by reason, such as changed code, new code, missing coverage, or partial coverage. Changed entries can show changes in the entrypoint itself and in the code it reaches.
- **Findings to review** lists carried findings that need rechecking. See [carried findings](findings.md#carried-findings).

Use the supplied review rows or the [scoped queries](../SKILL.md#query) to revisit the review list from an existing synced version.

## More queries

| Question | Command |
| --- | --- |
| Which entrypoints have no check that reads the caller? | `bevor graph effects --no-deps --caller-unchecked` |
| Which entrypoints does a modifier, role or state variable guard? | `bevor graph effects --no-deps --gated-by NODE` |
| How does each entrypoint reach a function or variable? | `bevor graph impact NODE --paths`: the fewest steps per entrypoint, each call with its lines |
| Which entrypoints reach a delegatecall, value transfer, or other low-level kind? | `bevor graph nodes --entrypoint --no-deps --ll-kind KIND` |
| What runs at deployment, and what does it set? | `bevor graph effects --no-deps --deploy-time` |
| Where is this name defined? | `bevor graph nodes --name NAME` |
| Which functions does a file define? | `bevor graph nodes --file FILE --callable --limit 0` |
| Which entrypoints write and read each state variable? | `bevor graph state --no-deps` |
| Where a function and everything it calls are | the `Code:` block at the end of `bevor graph trace NODE` |
| Any other relation | `bevor graph edges --node NODE --type TYPE --direction out` (or `in`) |

`effects`, `trace`, `impact` and `state` follow resolved execution: a write in a helper counts for every entrypoint that reaches it, and a write through a storage reference counts against the variable it hits. `graph edges` is the raw graph without either, so use it only for what the others don't answer.

## Batching and output

`show`, `effects`, and `impact` accept several node arguments in one call. To list entrypoints from several files, repeat `--file` on `effects`. Use `--no-deps` to focus on user code.

```bash
bevor graph effects --file src/Vault.sol --file src/Router.sol
bevor graph effects AAAD AAAF --json
```

The first command gives a text inventory. The second gives structured effects for a script to consume. Narrow the query with CLI filters before piping output so the next step receives the relevant rows. `graph nodes` and `graph edges` show 10 rows by default. Narrow by file where supported or use `--limit 0` for all matches.

Listings give `name [ID]` and source lines such as `:50-59`. For a source detail outside the graph's output, use the location to read the relevant range, for example `sed -n '50,59p' FILE`. Use `bevor graph show NODE... --source` for source from the synced version. `--ids` adds short IDs for variables and call targets in effects. Given a name shared by several nodes, `effects` shows the implemented matches.

## Naming a node

- A short id or id: `AAMQ`.
- A name: `withdraw`, `Vault.withdraw`, `Vault.withdraw(uint256)` to pick an overload, or `src/Vault.sol:withdraw`. `Vault.withdraw` means the one declared in `Vault`, not one it inherits; name the base contract for that.
- A member path: `Vault.positions.amount` names `Vault.positions`. Namespaced storage (ERC-7201) is named by the contract it belongs to: `ERC721Upgradeable._owners` names the slot holding it.
- A file and line: `src/Vault.sol:42`, `src/Vault.sol:42-50`, or `src/Vault.sol#L42-L50`. This picks the smallest node containing it, which can be a statement.

A name must match exactly one node, except where a command says it shows each. If several do, the error lists them with short ids; if none do, it suggests close names. A dependency vendored twice (an upgradeable copy and a plain one) is two sets of nodes: pick by id.

## Reading effects

`effects` covers the function's whole execution, helpers included (without NODE, each row lists the entrypoint and its behavior, such as `writes` or `writes after external call`):

- `caller`: the checks whose test reads the caller, each named by the modifier or call it sits in and what it's passed (`onlyRole(MINTER_ROLE)`), or by what it tests, then what it throws. That includes the caller compared to an address, used as a key (`balances[msg.sender]`), or passed into a call whose check reads it, however many calls down. No `caller` line means no check reads the caller.
- `stops if`: the other checks that can stop it, such as a paused flag or a token's existence. A check on parameters alone shows as `→ ERROR`, since its test isn't in the graph.
- `writes`: state by variable and member path. A compound assignment such as `+=` is a write.
- `calls`: calls that leave the contract and can run any code. A call through an interface stops there, even when this codebase implements it. Find the implementation with `bevor graph nodes --name FUNCTION` and run `effects` on it.
- `writes after external call`: state written after a call has left the contract. A call to a `view` or `pure` function doesn't count.
- An early `return` isn't a check. Constant values such as `address(0)` aren't tracked, so a check can list errors that can't occur.

## Reading impact

`impact NODE` lists the functions that use the node, grouped by how (`reads`, `writes`, `calls`), then every entrypoint and piece of deployment code that reaches it, then a `Code:` block with where each is. An entrypoint that writes it shows what it checks; deployment code shows `(at deployment)`. For a member path (`Vault.positions.amount`, `ERC721Upgradeable._owners`), only uses that touch that member count. `through a binding` means the use was resolved through a storage reference or an argument passed to a helper.

## Reading a trace

```
Vault.withdraw [AAAE]
├── calls _balanceOf [AAAG] (args: limit [AAAH]) (reads balances [AAAB])
├── conditionally throws IVault.InsufficientBalance [AAAJ]
├── conditionally writes balances [AAAB]
└── calls _transfer [AAAF]  ↺ body shown above

Code:
  src/Vault.sol
    _transfer   20-26
    _balanceOf  28-30
    withdraw    41-52
```

- Each line is one step, nested under the step that reaches it, in execution order.
- `Code:` lists every function the chain reaches, by file, with its lines: read several with one `sed -n` per file.
- A name inside the contract the step's code runs in is shown without the contract; anything else carries where it's defined (`IVault.InsufficientBalance`). The `[ID]` is exact either way.
- `calls external`: a call to another contract, which can call back in. `accesses`: a method call on state that can change it. `uses`: a type or enum value.
- `low-level method NAME (KIND)`: an operation such as `msg.sender` (`caller`) or sending value.
- `conditionally`: runs on one side of a check. `(checked)`: its value decides a check.
- `(args: …)`: the values passed to the call. `(using: …)`: the inputs of a check, write, or event. A value read is named without a verb; a call or a write keeps its verb (`low-level method unchecked (using: writes balances)`: the write wraps on overflow).
- `(reads …)`: a call that only reads, folded onto its line. Calls that only return a storage reference are left out, since the line using that storage names it, and a step repeated beside itself is shown once.
- `↺ body shown above`: the same body was already shown.
- `--detail summary` also collapses calls that write nothing and stay in the contract, marked `[COLLAPSED]`; `--expand NODE` keeps one open. `--detail full` shows every step.

## Outside the graph

The graph describes structural reachability and behavior in the synced contracts. Use the relevant source and context to judge whether that behavior is a vulnerability. Check configuration, deployment, tests, and off-chain behavior in their own files.
