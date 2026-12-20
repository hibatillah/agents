# Board Plugin Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Turn this repo into a two-plugin marketplace and build the `board` plugin (3 skills + 4 hooks) that tracks work on Vercel Board.

**Architecture:** Repo restructure first (`plugins/hibatillah`, `plugins/board`), then skills (instructions only, plus one small Python helper so the agent never hand-edits marker JSON), then hooks. All hook logic lives in a stdlib-only Python library (`board_state.py`) with one thin entry script per hook; hooks only read local state, git and stdin JSON, and never call MCP.

**Tech Stack:** Claude Code plugin manifests, Markdown skills, Python 3 stdlib (`unittest`, `json`, `subprocess`), git worktrees, Vercel MCP (skills) and Vercel CLI (SessionEnd only).

**Spec:** `docs/board-plugin-spec.md`

## Global Constraints

- Marketplace name stays `hibatillah-agents`; plugin names `hibatillah` and `board` identical in `plugin.json`, `marketplace.json`, README install commands.
- Marketplace sources start with `./`, never `..`; no entries pointing at other repos.
- Plugin files are English and neutral: no project, company or person names; project comes from the git remote at runtime. (Spec's hook strings say "Bib"; see Open Decisions.)
- Hooks: stdlib Python, read stdin JSON, exit 0 silently on any error, run as `${CLAUDE_PLUGIN_ROOT}/scripts/<file>`.
- Local state under `${CLAUDE_PLUGIN_DATA}`: `claims/<task_id>.json`, `cache/<repo-slug>.json`; missing files are normal.
- Claim lease is `3600` seconds. Marker fields: `task_id, channel, title, claim_token, epoch, claimed_at, lease_until, phase (claimed|working), session_id, repo, worktree_path, branch, reminded_at, wrap_up_reminded`.
- Cache fields: `fetched_at, counts{ready,held,needs_you,done}, ready (max 5 {title,id}), needs_you`.
- Vercel MCP calls use `as: "claude"`. Task text `Title: description`. Label `repo=owner/name`. Channels `project/area`, max 10.
- Every task commit ends with trailer `Task: <id>`; parent branch in git config `branch.<task-branch>.parent`.
- Never commit until the user says so. Do not touch the Vercel Board beyond what a step needs.
- Skills are written with `superpowers:writing-skills`; READMEs with `hibatillah:create-readme`.
- After manifest changes: `claude plugin validate .`, `claude plugin validate ./plugins/board`, install each under a throwaway `CLAUDE_CONFIG_DIR`, check `claude plugin details`.

## Open Decisions (resolved by the user: say "the user", never a name; /board:done keeps the branch and merges only on request; keep `external_skills` underscore; skills in English, any-language approval; `python3` chosen by probe; names unchanged; native execution)

1. **"Bib" in hook strings** (Tasks 8, 10) conflicts with "no person names in plugin files". Plan uses "the user" instead.
2. **Indonesian strings** (`/board:next` finished-question and start words `lanjut, gas, oke kerjain`) are kept as spec'd; they are language examples, not private content.
3. **Merging (spec §6)** is assigned to no skill. Plan: `/board:done` keeps the branch; a short "Merging" section in `/board:done` says to merge locally into the stored parent only when the user asks, then `git branch -d` and remove the worktree. No separate skill.
4. **`external_skills` → `external-skills`** is a rename of the existing folder (spec) and updates `CLAUDE.md`, which currently says `external_skills`.
5. **`python3` here** resolves to `~/bin/python3` though `CLAUDE.md` says bare python is absent. Task 1 probes it; hook command prefix (`python3` vs `uv run`) is decided from the probe.

## Review Focus

- Marker file corrupt or half-written JSON → every hook exits 0 silently and the session starts normally.
- Not a git repo / no `origin` remote → SessionStart injects nothing instead of failing.
- Two sessions, same repo, same folder → PostToolUse and Stop act only on the marker whose `session_id` matches; unknown `session_id` (e.g. after `/clear` if the id changes) → SessionStart lists markers and asks, never guesses.
- `${CLAUDE_PLUGIN_DATA}` unset in a skill's shell → helper script falls back to a clear error, not a write to the wrong place.
- Expired lease with unmerged worktree → SessionStart offers resume with re-claim; SessionEnd never releases an already-expired claim.
- Worktree path deleted by hand → hooks skip it without error.

---

### Task 1: Probes (spec §7)

**Files:**
- Create: `docs/board-plugin-findings.md` (results, one line per probe, with the evidence command)

**Interfaces:**
- Produces: answers that fix `hooks.json` matcher list, hook command prefix, SessionEnd release command, session-id handling.

- [ ] **Step 1: Hook payload probe.** In a throwaway `CLAUDE_CONFIG_DIR`, install a scratch plugin whose SessionStart, PostToolUse, Stop, SessionEnd hooks each append their stdin JSON and `env | grep CLAUDE_PLUGIN` to a log file. Run `claude -p` with a prompt that edits a file and runs Bash. Record: field names (`session_id`, `source`, `reason`, `stop_hook_active`, `tool_name`), the exact `tool_name` values for Edit, Write, Bash, NotebookEdit, MultiEdit, Agent, Task, and whether `CLAUDE_PLUGIN_DATA` is set in hooks.
- [ ] **Step 2: `/clear` and visibility (interactive only).** Ask the user to run `/clear` once in a session with the scratch plugin and report the two `session_id` values from the log; ask whether SessionStart `additionalContext` was visible to them. These cannot be tested headless.
- [ ] **Step 3: Skill-shell env.** In a scratch skill that runs `echo $CLAUDE_PLUGIN_DATA $CLAUDE_PLUGIN_ROOT $CLAUDE_SESSION_ID` through Bash, record which are set. If `CLAUDE_PLUGIN_DATA` is not, the helper script (Task 5) derives the path itself and the skills pass `${CLAUDE_PLUGIN_ROOT}` literally.
- [ ] **Step 4: Python.** Run `python3 -c "import sys;print(sys.version)"` and `uv run python -c ...` from a hook-style shell; record which works on this Windows machine. For cloud sessions: record "cannot confirm" unless a cloud session is available (state this plainly).
- [ ] **Step 5: Vercel auth.** Call `list_boards` via MCP; if unauthenticated, record "MCP not signed in" and continue. Run `vercel --version`, `vercel whoami`, and `vercel api --help`; find the CLI route for releasing a task claim (`vercel api` against the claim-release endpoint named in the MCP tool's `_meta["vercel.com/cli"]`). Record the exact command, or "no CLI release found" (then SessionEnd only logs and lease expiry is the fallback).
- [ ] **Step 6: Root hook module.** Confirm `hooks/hooks.json` (`{"modules":["./theme.tsx"]}`) loads from `plugins/hibatillah/hooks/` after Task 2 (checked there).

### Task 2: Restructure into a marketplace

**Files:**
- Move (`git mv`): `skills/`, `hooks/`, `scripts/`, `external_skills/` → `plugins/hibatillah/{skills,hooks,scripts,external-skills}`; `.claude-plugin/plugin.json` → `plugins/hibatillah/.claude-plugin/plugin.json`
- Modify: `.claude-plugin/marketplace.json`, `plugins/hibatillah/.claude-plugin/plugin.json`, `CLAUDE.md`, `.gitignore` (check paths)
- Create: `plugins/board/.claude-plugin/plugin.json`

**Interfaces:**
- Produces: marketplace `hibatillah-agents` with plugins `hibatillah` (`./plugins/hibatillah`) and `board` (`./plugins/board`).

- [ ] **Step 1: Move files** with `git mv` (keeps history). `plugin.json` `"skills"` becomes `["./external-skills/"]`; `userConfig.theme` unchanged. Fix any path in moved files that referenced the old root (`grep -rn "external_skills\|\.\./" plugins/hibatillah --include=*.md --include=*.json`).
- [ ] **Step 2: Write `marketplace.json`** with name `hibatillah-agents`, owner unchanged, two plugin entries (descriptions: "Mix of skills used day to day" and "Task tracking on Vercel Board").
- [ ] **Step 3: Write `plugins/board/.claude-plugin/plugin.json`** (`name: "board"`, description, author).
- [ ] **Step 4: Update `CLAUDE.md`** layout section: paths now under `plugins/<name>/`, `external-skills/` naming, board plugin rules, validate commands for both plugins.
- [ ] **Step 5: Validate.** Run `claude plugin validate .` and `claude plugin validate ./plugins/hibatillah` and `./plugins/board`. Expected: pass for all.
- [ ] **Step 6: Throwaway install test.** `CLAUDE_CONFIG_DIR=<tmp>`: `claude plugin marketplace add <repo path>`, `claude plugin install hibatillah@hibatillah-agents`, `claude plugin install board@hibatillah-agents`; `claude plugin details hibatillah@hibatillah-agents` lists the same skills as before (compare against `git ls-files` skills + external-skills) and the theme module still registers.
- [ ] **Step 7: Report install impact** (written into the final summary, no extra file): plugin and marketplace names are unchanged so `hibatillah@hibatillah-agents` and the `theme` setting persist; the cache path changes, so run `/plugin marketplace update hibatillah-agents` and restart sessions; `npx skills add hibatillah/agents` may no longer find skills at the repo root (cannot confirm until tested; check `npx skills add --list` against a local path).

### Task 3: READMEs

**Files:**
- Modify: `README.md` (root, short), create `plugins/hibatillah/README.md` (moved "What's inside" table + theme note), `plugins/board/README.md`

- [ ] **Step 1:** Run `hibatillah:create-readme` for each README. Root: marketplace add command, one sentence + install command per plugin. `plugins/hibatillah/README.md`: table moved from today's root README (keep the link to `skills/<name>` relative). `plugins/board/README.md`: what it does, the three commands, hooks overview, state location, requirements (Vercel MCP signed in, Vercel CLI login for SessionEnd, Python 3), merge convention.
- [ ] **Step 2:** Re-run validate (Task 2 Step 5). Expected: pass.

### Task 4: Helper script and state library

**Files:**
- Create: `plugins/board/scripts/board_state.py`, `plugins/board/scripts/board_marker.py`, `plugins/board/scripts/tests/test_board_state.py`

**Interfaces:**
- Produces in `board_state.py`:
  - `data_dir() -> Path` (from `CLAUDE_PLUGIN_DATA`; raises `RuntimeError` if unset)
  - `read_marker(path: Path) -> dict | None` (None on missing or corrupt)
  - `write_marker(data_dir: Path, marker: dict) -> Path` (atomic: temp file + `os.replace`)
  - `list_markers(data_dir: Path) -> list[dict]`
  - `is_active(marker: dict, now: float) -> bool` (`lease_until > now`)
  - `repo_slug(cwd: Path) -> str | None` (from `git remote get-url origin`; `owner/name`, `-` joined for filenames)
  - `project_name(cwd: Path) -> str | None`
  - `read_cache(data_dir: Path, slug: str) -> dict | None`, `write_cache(data_dir: Path, slug: str, cache: dict) -> None`
  - `worktree_changed(marker: dict) -> bool` (dirty status or HEAD differs from `head_at_claim`)
- Produces in `board_marker.py` CLI (used by skills): `write --json <string>`, `delete <task_id>`, `renew <task_id> --lease-until <epoch>`, `show <task_id>`, `cache --json <string>`. Prints one JSON line.
- Note: marker gains one field, `head_at_claim` (needed by `worktree_changed`); this is an addition to the spec's field list.

- [ ] **Step 1: Failing tests** in `tests/test_board_state.py` (`unittest`, temp dirs): `test_corrupt_marker_returns_none`, `test_write_marker_is_atomic_and_readable`, `test_is_active_boundary` (`lease_until == now` is not active), `test_repo_slug_from_ssh_and_https_remote`, `test_repo_slug_none_without_remote`, `test_worktree_changed_on_dirty_and_on_new_commit`.
- [ ] **Step 2:** Run `python3 -m unittest discover plugins/board/scripts/tests -v`. Expected: FAIL (module missing).
- [ ] **Step 3:** Implement `board_state.py` per Interfaces; use `subprocess.run(["git", ...], capture_output=True, timeout=5)`; every public function returns a safe default on error rather than raising (except `data_dir`).
- [ ] **Step 4:** Implement `board_marker.py` as a thin `argparse` wrapper; add `test_marker_cli_roundtrip` (write → show → renew → delete).
- [ ] **Step 5:** Run the tests. Expected: PASS.

### Task 5: `/board:next` skill

**Files:**
- Create: `plugins/board/skills/next/SKILL.md`

**Interfaces:**
- Consumes: `board_marker.py write|delete|cache`; Vercel MCP `list_board_tasks`, `claim_board_task`, `reply_to_board_thread`, `get_board_thread`, `update_board_task_claim`, `manage_board_task`.

- [ ] **Step 1: Baseline (writing-skills RED).** Give a subagent the spec §5 `next` text with no skill and a fake board response; note where it deviates (claims without asking, skips worktree rule, starts without a start word).
- [ ] **Step 2: Write `SKILL.md`** covering, in this order: list ready (refresh cache via `board_marker.py cache`), ordering, area filter, prefer free areas, skip needs-me tasks, user picks; worktree rule (active marker in same folder → `git worktree add ../<repo>-<short> -b task/<short> <current branch>` + `git config branch.task/<short>.parent <current branch>`); claim `lease: 3600, as: "claude"`; on refusal stop and tell user; write marker with `phase: claimed`; reply on task with machine + session id; read thread; write understanding + questions; start words (`go, lanjut, gas, oke kerjain, yes`), unclear → ask once; on start set `phase: working`; cancel → release and delete marker; finish question "Task ini udah selesai, jalanin /board:done?" and run `/board:done` only on a yes; commit trailer rule.
- [ ] **Step 3: Verify (GREEN).** Re-run the baseline scenario with the skill; fix gaps (REFACTOR).
- [ ] **Step 4: Manual board test** on the user's real board with their approval at each write (claim, reply). Confirm the marker file appears in `${CLAUDE_PLUGIN_DATA}/claims/`.
- [ ] **Step 5:** After the user confirms, close Vercel Board task 2 (`agents/skills next-task`) with `manage_board_task` (only that task).

### Task 6: `/board:done` skill

**Files:**
- Create: `plugins/board/skills/done/SKILL.md`

- [ ] **Step 1: Baseline** as in Task 5, scenarios: lease expired, uncommitted worktree, task blocked on user input, follow-up work found.
- [ ] **Step 2: Write `SKILL.md`**: locate this session's marker (match `session_id`, else list and ask); re-claim if expired; ensure `Task:` trailers on task commits (`git log <parent>..HEAD`; amend nothing already pushed, ask first); finish as one of complete (one-sentence result), block `awaiting_approval`, block `needs_input`, release with progress reply, fail; delete marker; update cache; worktree rule (all committed → `git worktree remove`, keep branch; else leave and tell user); follow-ups → `/board:add`; closing: one recommended next task + one-line reason, up to 2 other ready titles, or one line if none; claim nothing; short "Merging" section (Open Decision 3).
- [ ] **Step 3: GREEN verify** with the baseline scenarios.
- [ ] **Step 4: Manual board test** with a throwaway task the user approves; confirm marker deleted and cache refreshed.
- [ ] **Step 5:** After user confirms, close Vercel Board task 3 (`agents/skills wrap-up`).

### Task 7: `/board:add` skill

**Files:**
- Create: `plugins/board/skills/add/SKILL.md`

- [ ] **Step 1: Baseline** scenarios: user asks to add a task; agent finds a tiny fix (must do it directly, not create a task); agent finds a separate-session task (must propose, not create).
- [ ] **Step 2: Write `SKILL.md`**: create-direct on user's ask; propose-then-confirm for agent-found; the three create criteria; text `Title: description`; channel from project/area rule; label `repo=owner/name`; `needs` links; idempotency key (hash of repo + title) on `create_board_task`.
- [ ] **Step 3: GREEN verify**, then manual test creating one task with user approval.

### Task 8: SessionStart hook

**Files:**
- Create: `plugins/board/scripts/session_start.py`, `plugins/board/scripts/tests/test_session_start.py`, `plugins/board/hooks/hooks.json`

**Interfaces:**
- Consumes: `board_state` functions (Task 4). Entry: `main(stdin_text: str, env: dict) -> str` returns the context text (empty string = print nothing); `__main__` wraps it in try/except and prints `{"hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext": ...}}`.
- Produces: `hooks.json` with SessionStart matcher `startup|resume|clear|compact`.

- [ ] **Step 1: Failing tests** with fixture dirs and a temp git repo: `test_outputs_nothing_outside_git_repo`, `test_includes_project_and_cache_age`, `test_lists_held_claims_for_this_repo_only`, `test_expired_claim_offers_reclaim`, `test_ambiguous_marker_lists_and_asks`, `test_unmerged_line_from_worktree_and_task_trailers`, `test_nudge_only_without_active_marker_in_folder`, `test_no_skill_body_in_output`.
- [ ] **Step 2:** Run; expected FAIL.
- [ ] **Step 3:** Implement per spec §4; nudge text: "If the user asks for work, use /board:next" (Open Decision 1).
- [ ] **Step 4:** Run tests; expected PASS. Smoke: pipe sample JSON into the script, expect valid JSON on stdout and exit 0; pipe garbage, expect empty stdout and exit 0.
- [ ] **Step 5:** Manual: install board in a throwaway config, start a session in a repo with a seeded marker, confirm the context appears (and whether the user sees it, per Task 1).
- [ ] **Step 6:** After user confirms, close Vercel Board task 1 (`agents/hooks SessionStart`).

### Task 9: PostToolUse hook

**Files:**
- Create: `plugins/board/scripts/post_tool_use.py`, `plugins/board/scripts/tests/test_post_tool_use.py`; Modify: `hooks/hooks.json`

- [ ] **Step 1: Failing tests**: `test_reminds_when_lease_under_15_minutes`, `test_silent_when_lease_over_15_minutes`, `test_reminds_once_per_lease` (second call silent; renewing resets via new `lease_until`), `test_ignores_other_sessions_marker`.
- [ ] **Step 2:** Run (FAIL); implement: match marker by `session_id`; if `0 < lease_until - now < 900` and `reminded_at < lease_until - 900`, emit `additionalContext` telling the agent to call `update_board_task_claim` (renew, lease 3600) and then run `board_marker.py renew`; set `reminded_at = now`.
- [ ] **Step 3:** Matcher from Task 1 probe (spec list minus missing names). Run tests; expected PASS.

### Task 10: Stop hook

**Files:**
- Create: `plugins/board/scripts/stop.py`, `plugins/board/scripts/tests/test_stop.py`; Modify: `hooks/hooks.json`

- [ ] **Step 1: Failing tests**: `test_blocks_once_when_worktree_changed`, `test_no_block_when_clean_and_head_unmoved`, `test_no_block_when_stop_hook_active`, `test_no_block_when_already_reminded`, `test_no_block_without_active_marker`. Block output: `{"decision":"block","reason":"If this task looks finished, ask the user whether to run /board:done; otherwise carry on."}`.
- [ ] **Step 2:** Run (FAIL); implement using `worktree_changed`; set `wrap_up_reminded = true`; PASS.

### Task 11: SessionEnd hook

**Files:**
- Create: `plugins/board/scripts/session_end.py`, `plugins/board/scripts/tests/test_session_end.py`; Modify: `hooks/hooks.json`

- [ ] **Step 1: Failing tests** (release command injected as a function argument so no network): `test_skips_on_clear_reason`, `test_releases_only_this_sessions_active_claims`, `test_keeps_markers`, `test_does_not_release_expired_claim`, `test_cli_failure_is_silent`.
- [ ] **Step 2:** Run (FAIL); implement with the CLI command found in Task 1 Step 5. If none exists, the script exits 0 doing nothing and the README states lease expiry is the only release path; tell the user.
- [ ] **Step 3:** Run tests (PASS); one live check with the user's approval against a throwaway claim.

### Task 12: Final verification (no commit)

- [ ] **Step 1:** `python3 -m unittest discover plugins/board/scripts/tests -v` all pass.
- [ ] **Step 2:** `claude plugin validate .`, `./plugins/hibatillah`, `./plugins/board` pass; throwaway-config install lists exactly the expected skills and hooks (`claude plugin details board@hibatillah-agents`: 3 skills, 4 hook events).
- [ ] **Step 3:** Privacy sweep: `grep -rniE "bib|hibat|vercel team|<private project names>" plugins/board` returns nothing except Vercel product names; `grep` for personal names in `skills/tone` corrections log untouched.
- [ ] **Step 4:** Confirm README "What's inside" tables match what exists; `git status` shows changes uncommitted; report Vercel Board tasks closed and which are still open.
