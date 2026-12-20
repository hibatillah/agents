# Agents

Agent tooling by [hibatillah](https://github.com/hibatillah), published as a Claude Code plugin marketplace with two plugins.

## Add the marketplace

### Claude Code (CLI)

```bash
/plugin marketplace add hibatillah/agents
```

### Claude desktop app (Code tab)

1. Open the **Plugins** page.
2. Click **Add marketplace** and choose **From repository**.
3. Paste `https://github.com/hibatillah/agents`, then click **Add**.

## Plugins

| Plugin | What it is | Install |
| --- | --- | --- |
| [`hibatillah`](plugins/hibatillah/README.md) | A mix of skills I use day to day, plus desktop themes. | `/plugin install hibatillah@hibatillah-agents` |
| [`board`](plugins/board/README.md) | Task tracking on Vercel Board: pick and claim a task, finish it cleanly, add new ones. | `/plugin install board@hibatillah-agents` |

The `hibatillah` plugin also loads skills from other authors; each external skill's license is in its own `LICENSE` file under `plugins/hibatillah/external_skills/<name>/`.
