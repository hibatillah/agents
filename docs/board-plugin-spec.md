# Board plugin spec (design settled Dec 18)

**Goal:** plugin "board" uses Vercel Board as task tracker: pick and claim one task, ask before working, finish cleanly; keep the claim alive; release on session end; several sessions per repo via git worktrees only when needed; new tasks only via one skill.

**Out of scope:** auto-claim, autopilot, PR per task, custom MCP, enforcement hooks.

## 1. Repo layout: repo becomes a marketplace

- `.claude-plugin/marketplace.json` lists plugins "hibatillah" (source `./plugins/hibatillah`) and "board" (`./plugins/board`). Keep the marketplace name the repo uses today. Entry name must equal each `plugin.json` name; sources start with `./`, never `..`.
- Move the existing plugin into `plugins/hibatillah`. Add `plugins/hibatillah/external-skills/` for skills from other people, and `"skills": ["./external-skills/"]` in its `plugin.json` (adds to default `skills/` scan).
- `plugins/board`: `.claude-plugin/plugin.json` (name "board"), `skills/next`, `skills/done`, `skills/add` (`/board:next`, `/board:done`, `/board:add`), `hooks/hooks.json`, `scripts/` (stdlib Python, run via `${CLAUDE_PLUGIN_ROOT}/scripts/...`).
- First inspect the root today (`plugin.json`, `marketplace.json`, `hooks/hooks.json` with "modules"); report how the move affects my install. Leave add-issues/run-issues as they are.
- Root README short: how to add the marketplace, each plugin in one sentence + install command (hibatillah: mix of skills I use day to day; board: task tracking on Vercel Board). Details in each plugin's README. Plugin files in English, neutral (no project/company/person names; project from git remote at runtime).
- Validate: `claude plugin validate .` and `./plugins/board`.

## 2. Board conventions (tested on my board)

- Use Vercel MCP with `as: "claude"`.
- Task text "Title: description" (1-2 sentences, details in replies).
- Channels project/area (project from git remote; area = leaf dir under `apps/`, `packages/`, `crates/`; max 10).
- Label `repo=owner/name`.
- Claim with lease 3600 gives +1 h (tool description's "300 max" is wrong); keep epoch+token for renew/complete/release.
- Completed is final (reopen = 409); redo = new task.
- `needs` works across channels.
- Needs me = block `awaiting_approval` or `needs_input`.
- Hooks can't call MCP; any hook board action uses Vercel CLI (my vercel login).

## 3. Local state in `${CLAUDE_PLUGIN_DATA}` (missing files are normal)

- Marker per claimed task: `claims/<task_id>.json` with `task_id`, `channel`, `title`, `claim_token`, `epoch`, `claimed_at`, `lease_until`, `phase` (claimed|working), `session_id`, `repo`, `worktree_path`, `branch`, `reminded_at`, `wrap_up_reminded`. Written by next, deleted by done, kept by SessionEnd. Active = `lease_until` in future.
- Cache per repo: `cache/<repo-slug>.json` with `fetched_at`, counts (ready, held, needs you, done), `ready` (5 titles+ids), `needs_you`. Written after any board read and by done.
- Git: task branch parent in git config `branch.<task-branch>.parent`; every task commit ends with trailer `Task: <id>`.

## 4. Hooks (stdlib Python, read stdin JSON, exit 0 silently on error)

- **SessionStart** (startup, resume, clear, compact): inject project name; cached summary with age; held claims for this repo, offer resume in `worktree_path` (re-claim if expired; if unsure which marker is this session's, list and ask); unmerged line from `git worktree list` + `git log <parent>..<branch>` Task: trailers; only if no active marker in this folder, one nudge "If Bib asks for work, use /board:next". Never inject skill bodies.
- **PostToolUse** matcher `Edit|Write|Bash|NotebookEdit|Agent|Task|MultiEdit` (verify names; drop missing ones). If this session's marker lease < 15 min and not reminded this lease: tell agent to renew; set `reminded_at`.
- **Stop**: if active marker, not `wrap_up_reminded`, not `stop_hook_active`, and worktree changed since claim (dirty or HEAD moved): block once, reason "If this task looks finished, ask Bib whether to run /board:done; otherwise carry on." Set `wrap_up_reminded`.
- **SessionEnd**: skip on /clear; release this session's active claims via Vercel CLI (verify command), keep markers. Crash fallback is lease expiry.

## 5. Skills

- **/board:next**: list ready tasks (refresh cache); order: just unblocked by needs, then oldest; filter by area if I name one; prefer areas no session holds; skip tasks waiting on me. I pick. If an active marker exists in this same folder: create worktree + branch `task/<short>` from the main folder's current branch, store parent in git config; else main tree. Claim 3600 as claude (refused: stop and tell me). Write marker, reply on task with machine+session id. Read thread, write understanding, ask questions. Start only on any clear start word (go, lanjut, gas, oke kerjain, yes); unclear: ask once. Cancel: release, delete marker. When it judges the task finished, ask "Task ini udah selesai, jalanin /board:done?" and run it only on my yes.
- **/board:done**: re-claim if expired; ensure Task: trailers; finish as complete (one-sentence result), block `awaiting_approval`, block `needs_input`, release with progress reply, or fail. Delete marker, update cache. Worktree: if all committed, remove folder and keep branch; else leave it and tell me. Follow-ups go to /board:add. End with 1 recommended next task + one-line reason, then up to 2 other ready titles; none ready: one line. Claim nothing.
- **/board:add**: my asks create directly; agent-found tasks are proposed and created only after I confirm. Create only if it would be its own commit, needs more than one session, or needs someone else's decision; small edits are done directly. Idempotency key on create.

## 6. Merging

No PR per task. Merge task branch locally into its parent (e.g. preview), not main. After merge, delete branch (`git branch -d`) and worktree.

## 7. Verify while building

- Does /clear change `session_id`?
- Is SessionStart output visible to me?
- python3 in cloud sessions?
- Vercel MCP signed in locally (if not, say so and carry on)?
- CLI release command?
- PostToolUse tool names?
- How root `hooks/hooks.json` (modules) fits after the move?

## 8. Build order

Repo restructure + READMEs, validate; then the three skills (test by hand on the board); then hooks SessionStart, PostToolUse, Stop, SessionEnd. Board tasks 1-3 (agents/hooks SessionStart hook; agents/skills next-task and wrap-up) get closed as each piece is built, after I confirm.
