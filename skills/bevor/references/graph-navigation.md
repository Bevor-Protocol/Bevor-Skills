# Graph navigation

Reviewed: 2026-12-09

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

Every node prints as `name [ID]`, and either part works as `NODE`. Listings end each node with its lines in the file (`:50-59`): read them with `sed -n '50,59p' FILE`. `show`, `effects` and `impact` take several nodes at once. With a name several nodes share, `effects` shows each implemented function among them and skips interfaces. `--ids` adds short ids to effects. `graph nodes` and `graph edges` show 10 results by default: pass `--limit 0`, or narrow with `--file`. `effects` takes `--file` once per file, several in one call; a file without entrypoints (an interface, a library) says so. `--no-deps` leaves out dependency code.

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

The graph covers contracts, not configuration, deploy scripts, tests, or off-chain code. Read those files directly.
