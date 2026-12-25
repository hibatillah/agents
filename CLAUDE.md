# CLAUDE.md

Guidance for agents working in this repo (`hibatillah/agents`). It holds his agent tooling, packaged as a Claude Code plugin marketplace (`.claude-plugin/marketplace.json`) with two plugins: `plugins/hibatillah` (day-to-day skills, invoked as `/hibatillah:tone`) and `plugins/board` (task tracking on Vercel Board, invoked as `/board:next`, `/board:done`, `/board:add`, `/board:setup`).

## Layout

- Put each plugin under `plugins/<name>/`, with a `.claude-plugin/plugin.json` and each component type in its plugin-standard directory: `skills/`, `commands/`, `agents/`, `hooks/`. Marketplace sources start with `./plugins/`.
- Put the files `hooks.json` runs in `hooks/`, and helpers that skills or commands run, or that several files share, in `scripts/`. Reference them as `${CLAUDE_PLUGIN_ROOT}/hooks/<file>` and `${CLAUDE_PLUGIN_ROOT}/scripts/<file>`. An installed plugin runs from a cache copy, so repo-relative or `~/.claude` paths break.
- Keep the README "What's inside" table in sync with what exists, in the same change that adds or removes a component.
- Never put another author's skill in `skills/`. Copy it unmodified into `plugins/hibatillah/external_skills/<name>/`, with the upstream `LICENSE` and a `SOURCE.md` naming the upstream repo, path and commit. `plugin.json` loads `external_skills/` into the `hibatillah` plugin, so no manifest or marketplace entry is needed. List each one in the "Third-party skills" table of `plugins/hibatillah/README.md` (license and source); the credit stays in its `SOURCE.md` and `LICENSE`, and it does not go in the "What's inside" table.
- Add a `{name, license, info}` entry to `plugins/hibatillah/third-party-sources.json` for each new external skill, then run `uv run plugins/hibatillah/scripts/check_third_party.py`. It checks that every entry matches an `external_skills/` folder with a `SKILL.md`, a `LICENSE` of the declared license and a `SOURCE.md`, and the reverse.
- Write your own skills in `plugins/hibatillah/skills/<name>/` with the `superpowers:writing-skills` skill: a description that starts with "Use when...", a `SKILL.md` kept short, and heavy reference material in `references/`.
- When one of your own skills rewrites ideas from someone else's skill, credit the source in that skill's `SOURCE.md`, as `setup-agents` does.
- Don't point marketplace entries at other repos (`git-subdir`, `github`, `url`): they work in Claude Code but claude.ai does not show them.
- To update a third-party skill, read what changed upstream, copy the folder again, and update the commit in its `SOURCE.md`.
- After changing `marketplace.json`, `plugin.json` or `external_skills/`, run `claude plugin validate .` and `claude plugin validate ./plugins/<name>`, and install each changed entry under a throwaway `CLAUDE_CONFIG_DIR`. Then confirm `claude plugin details hibatillah@hibatillah-agents` lists exactly the expected skills.
- Keep each plugin name (`hibatillah`, `board`) identical in its `plugin.json`, its `marketplace.json` entry, and the README install command. The marketplace name is `hibatillah-agents`.
- Name components without the `hibatillah` prefix; the plugin namespace supplies it (`/hibatillah:tone`).

## Rules

- Write every agent file (skill, command, subagent, hook) in English. Example sentences inside a language file may be in that language.
- Keep every component free of personal and work information: no project, company, product, or colleague names, no facts from his work or life, no raw sentences copied from his messages. Examples are patterns and neutral templates with placeholders (A, B, X).
- Exception: the `rate` skill (`plugins/hibatillah/skills/rate`, including `personal-weights.md` and `references.md`) is personal on purpose. Don't turn its content into a neutral template.
- When he edits a draft, log the correction in the skill's corrections log as a general pattern, not as the content of the edit. Check the log for private content before every commit.
- Change a skill's rules only with evidence from his own writing. Say when a rule is an inference.
- After changing rules in `plugins/hibatillah/skills/tone`, run `uv run plugins/hibatillah/skills/tone/check-voice.py` on a sample draft in each language to confirm the checker still agrees with the rules.
- Commit and push only when he asks.
- The board plugin's hooks are plain `.mjs` in `plugins/board/hooks/`, with the shared code and the helper in `plugins/board/scripts/`; Node built-ins only; run its tests with `node --test plugins/board/scripts/tests/*.test.mjs`.
