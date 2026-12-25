# CodeGraph

CodeGraph indexes the repo into a symbol and call graph that agents query over MCP, so finding code takes fewer tool calls than grep plus reads. It is set up for every target agent.

Package: `@colbymchenry/codegraph` (https://github.com/colbymchenry/codegraph). Flags differ between releases, so check `codegraph --help` and `codegraph help <command>` before using any flag below.

## Check

- `codegraph --version` shows whether it's installed.
- `.codegraph/` shows whether the repo is indexed.
- A `codegraph` entry in each target's MCP config (paths in `agent-formats.md`) shows whether it's connected.

Reuse whatever already works.

## Proposal rows

Each missing piece is its own row: install, index, and one MCP entry per target agent. Running `codegraph init` without an MCP entry leaves agents unable to use the graph, so the MCP entries are required.

## Install (after go)

Use whichever global package manager the user's other CLIs come from (`bun`, `pnpm` or `npm`):

```bash
bun add -g @colbymchenry/codegraph    # or: pnpm add -g … / npm install -g …
```

If the repo pins its dev tools in the manifest, propose a dev dependency instead, and point the MCP configs at `node_modules/.bin/codegraph` (`codegraph.cmd` on Windows). With no Node package manager, download the install script named in the README to a file, read it, say in the install row what it does, and run that file after go. Never pipe a remote script into a shell.

## Index

```bash
codegraph init        # older releases: codegraph init -i (check `codegraph help init`)
```

Add `.codegraph/` to `.gitignore`. If native Windows and WSL share a working tree, give each its own index with `CODEGRAPH_DIR` (`.codegraph-win`, `.codegraph-wsl`).

## Connect

Write the MCP entry from `agent-formats.md` into each target's project config. Add `"env": { "CODEGRAPH_TELEMETRY": "0" }` unless the user wants telemetry. `codegraph install --print-config <agent>` shows the installer's version of the entry. `codegraph install` itself may also change hooks, permissions and global config, so if you use it, list every file it touches in the row. On Windows, write paths in JSON and TOML with forward slashes or escaped backslashes.

## Verify

Run `claude mcp list` / `codex mcp list`. If a CLI isn't available, report the entry as written but not verified.

## Usage note for the marker block

```markdown
### CodeGraph
This repo is indexed by CodeGraph (`.codegraph/`). To find or understand code, use the CodeGraph MCP tools first (`codegraph_explore` returns the relevant symbols' source and the call paths between them in one call); fall back to search and file reads when it has no answer. Shell fallback: `codegraph explore "<symbols or question>"`.
```

Updating CodeGraph and diagnosing a broken setup are out of scope.
