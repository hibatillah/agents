---
name: run-issues
description: Implement tracker issues end to end, from spec check to one confirmed plan to PRs gated on acceptance checklists.
argument-hint: "[issue-ids... | project and status selector]"
disable-model-invocation: true
---

Fetch tracker issues, check each spec against current code, group them into PR batches, get the user's typed confirmation, then execute one batch at a time: plan, implement, tick the acceptance checklist, open the PR. An independent batch targets the base branch; a stacked batch targets the branch it builds on.

**The spec is the contract.** Issues from `add-issues` (`/hibatillah:add-issues`) carry Restatement, Decisions with rejected alternatives, Anchors, Contracts, Acceptance (`- [ ] A1 …`), and Execution. This run honours every decision, takes a rejected alternative only on the user's typed approval in Step 4, and opens a PR only when every acceptance line is verified.

The arguments are issue IDs or a selector such as a project plus a status.

## Preflight

Done when all three hold:
- **Base branch:** the one the project docs name, else the repository default. Below, `<base>` means this branch.
- **Git host CLI:** `gh` or `glab` (or the project's PR tooling) authenticates non-interactively through the environment's token (GitHub check: `gh api user`). Without working credentials, stop and tell the user.
- **Tracker:** resolved as in Step 1.

## Step 1 — Resolve the tracker and the issue set

**Tracker.** Read the project's agent docs (`AGENTS.md`, `CLAUDE.md`). With no answer there, detect a connected tracker MCP server or a CLI the repo already uses, and ask which when several fit. The operations needed: get an issue, list issues by project and status, read a project description, update an issue description, read relations. Map each to what the tracker offers.

**Issue set.** Explicit IDs: fetch each. A selector: resolve the project (ask on an ambiguous match) and the status, then list by both. An empty result ends the run with that report.

Then read each distinct parent project (or epic, or milestone) description in full. Projects carry conventions, constraints, and out-of-scope notes the issue lacks.

Done when every issue is fetched with its project context.

## Step 2 — Check each issue's restatement

Read the full description and the docs the project maps to every area it touches.

**With a Restatement** (from `add-issues`): verify it against today's code. Anchor paths and symbols exist, Contracts fit the code they touch, named convention docs say what the Restatement claims, Execution subagents exist in this session's agent listing, and Dependencies are merged. Record each mismatch as **drift**: one line, what the issue says versus what the code says now.

**Without a Restatement** (older or hand-written): write one in the same shape (Areas, Shape, Conventions, Dependencies) plus a Decisions list of the approach choices the spec leaves open, each marked **undecided** with your recommended option and the alternatives. Mark the issue **legacy spec**. Match subagents from this session's agent listing by the files touched and the project's routing docs; `general-purpose` when none fits; a task spanning areas lists each owner in dependency order.

Done when each issue has: ID and title, Restatement with drift lines, and a subagent per area.

## Step 3 — Group issues into PR batches

Group by topical relatedness (same feature area, files, flow, or a real dependency):
- All related: one batch. Unrelated topics: one batch per topic, never more groups than topics (5 issues over 2 topics is 3+2).
- **Independent by default:** the batch branch cuts from `<base>` and its PR targets `<base>`.
- **Stacked on a code dependency:** a batch that builds on an earlier batch's unmerged changes (it calls, extends, or migrates what that batch introduces, or the tracker blocks one on the other) cuts from that batch's pushed branch and targets it. Unrelated topics stay independent.
- Order batches by dependency, else as given; a stacked batch follows the batch it builds on.
- Inside a batch, **same PR** (topical) differs from **same plan** (one issue blocks another, or their Restatements name the same files or functions as their core change). Flag a sub-group as tightly coupled only on that evidence; it feeds Step 6.

Done when every issue sits in exactly one batch with an order, a base, and any tightly coupled sub-groups marked. This grouping is presented in Step 4.

## Step 4 — Confirm

Present every issue (ID, title, Restatement with drift, subagent per area) under its batch with order and base, plus the whole run's PR graph as one diagram, so the user confirms everything that will happen:

```
 <base>
     │
     ├────────────────────────────────────┐
     ▼                                    ▼
 ┌─ batch 1 ── PROJ-1, PROJ-2 ────────┐  ┌─ batch 3 ── PROJ-4 (1 plan) ──────┐
 │  1 combined plan · independent     │  │  independent                       │
 │  branch: fix/topic-a               │  │  branch: feature/topic-c           │
 │  commit → PR → <base>              │  │  commit → PR → <base>              │
 └─────────────────┬──────────────────┘  └────────────────────────────────────┘
                   ▼
     ┌─ batch 2 ── PROJ-3 (1 plan) ─────────┐
     │  stacked on batch 1 (uses its API)   │
     │  branch: feature/topic-b             │
     │  commit → PR → batch 1 branch        │
     └──────────────────────────────────────┘
```

A single-batch run collapses to one box. Each box names the batch's issues, shared or separate plans, independent or stacked-on, branch name, and the commit and PR action with the exact base it targets. Batches run in numbered order whatever the graph's shape.

Under each issue's Restatement, show its **decision table**, so the user confirms the approach before any code exists:

| Decision | Where the plan honours it | Status |
| --- | --- | --- |
| D1 <chosen> | <area / Shape line> | ✅ |
| D1 rejected: <alternative> | not used | ✅ |
| — | <anything the plan needs that no decision covers, or a drift line> | ⚠️ deviation: <what and why>, approve? |
| D2 <undecided, legacy spec> | recommended: <option> | ❓ choose |

One row per decision and per rejected alternative; a ⚠️ row for every drift line and every place the plan goes beyond or against the spec; a ❓ row for every undecided legacy decision. A detail the spec states but you could not confirm yet (an exact test id, a line range) goes under **Plan will confirm**. Then list each Acceptance line with its proving test (`A1 → <test kind and file>`).

Ask in plain chat text and wait for the user's own typed reply: approve as-is, or name changes (drop an issue, reassign a subagent, reshape, stack or unstack a batch, change commit or PR intent, answer each ⚠️ and ❓ row). A typed reply makes the gate deliberate, where a clickable option invites a reflexive click. An approved ⚠️ or ❓ row becomes a decision for this run. A user's earlier "skip confirming" is acknowledged, and the gate still waits for an actual reply.

**This one confirmation is the go-ahead for the whole chain,** commit and PR for every batch included. Run straight through to the last PR. Stop mid-run only for a genuine blocker: the Step 8 gate, a batch whose implementation failed or only partly completed, a merge conflict too ambiguous to resolve alone, or a confirmed plan that turns out wrong against real code. State the blocker plainly.

Done when the user's typed approval is in hand.

## Step 5 — Per batch: branch setup

Steps 5 to 9 run once per batch, in order. Batch N+1 starts after batch N reaches Step 9 (PR opened, or explicitly declined).

- Slug the branch by the batch's own topic (`feature/vendor-crud-views`), following the project's branch naming if it has one.
- First batch only: ask whether the run uses an isolated worktree (recommended) or the current checkout. This is a mechanical preference, so a clickable question is fine.
- **Worktree:** `EnterWorktree` on the new branch, cut from `origin/<base>` for an independent batch or from the pushed branch of the batch it stacks on. Steps 6 to 9 run inside it; exit it before entering the next batch's worktree.
- **Current checkout:** `git status` is clean first (stash, commit, or abort; ask when unsure), then `git fetch origin` and `git checkout -b <branch> <batch base>`.

Done when you are on the batch branch cut from its base.

## Step 6 — Full implementation plan per issue

Write plans deeper than Step 2's Restatement, for an implementer with zero codebase context: every file, the actual code, how to test it. An issue whose description is already a phased task breakdown keeps its own and skips this step.

One plan per issue by default; one combined plan per tightly coupled sub-group, covering all its issues, with each task tagged by the issue IDs it closes. Loosely batched issues (same PR, not tightly coupled) get separate plans that Step 7 dispatches together.

Every plan opens with a **header** copied from Step 4 as confirmed: the Restatement with drift resolved, the decision table with the user's answers, the Contracts verbatim, and the Acceptance lines.

1. **Explore** what Anchors and Contracts touch: exact paths, names, line ranges, with the pattern shown.
2. **Map files:** create versus modify, one responsibility each, per the conventions in the Restatement. Files that change together share a task.
3. **Break into tasks:** the smallest unit with its own test cycle, worth a fresh reviewer's gate. Tag decisions and acceptance lines it proves (`[D1, D2] → A3, A4`) and the Execution subagent for its area.
4. **Steps per task**, 2-5 minutes each, in this shape:

   ````markdown
   ### Task N: [Component Name]  [D1] → A1, A2  · subagent: `<name>`
   **Files:** Create: `path`. Modify: `path:123-145`. Test: `path`.
   **Interfaces:** Consumes: [from earlier tasks, exact signatures]. Produces: [exact names and types later tasks rely on].
   - [ ] Step 1: Write the failing test
   - [ ] Step 2: Run, confirm it fails
   - [ ] Step 3: Implement
   - [ ] Step 4: Run, confirm it passes
   ````

   Every step carries real code and real names: the test code with the test, the definition with the type. Commit and PR happen in Step 9.
5. **Self-review once** and fix inline: each decision tags at least one task; each acceptance line has a task whose test proves it; no task uses a rejected alternative; Contracts appear unchanged where produced; names and signatures agree across tasks. A task that works only by contradicting a confirmed decision is a blocker to surface to the user.
6. **Keep the plan in-session** as scratch scaffolding (conversation state, or a scratchpad file when large). Step 7 hands its full text inline, because a zero-context subagent needs the content. It enters the repo only on the user's explicit request.

Done when every decision is tagged on a task, every acceptance line has a proving task, and the self-review passes.

## Step 7 — Execute this batch

Dispatch via `Agent` with the subagent each task was assigned: one dispatch per issue or per combined plan, plus a separate dispatch for any task owned by a different subagent (run those in dependency order). Independent issues sharing a subagent run as parallel `Agent` calls in this batch's Step 5 location. An issue already done or in progress since Step 1 is skipped, with a note.

Inline in the prompt: the plan text with its header (a combined plan in full), every covered issue's Decisions with rejected alternatives and Acceptance lines verbatim, and any project-description instructions from Step 1, since the subagent has no tracker access.

Instruct the agent to: read the whole plan first and flag any gap or contradiction as a blocker; track each task as a todo and mark it `completed` once its own verification ran and passed; follow the steps in order; on a real blocker (missing dependency, a test that will not pass, a genuinely unclear instruction) note it, continue with independent tasks, and report every blocker; implement on the batch branch.

**Verification bar.** An item counts once verified:
- Logic, backend, and schema items: the project's real test command covering it (write one if absent), with pass or fail quoted. Type and lint commands verify type and lint items.
- UI items: the project's unit or component test coverage. Browser-based checks run when the issue's text or the project docs call for them.
- An item that cannot be verified here (missing seed data, an external dependency, needs a human eye) is reported **"implemented, unverified: reason"**.

Report format: which items are verified-done (what ran), implemented-unverified (why), and not-done or blocked. Before returning, run the project's lint and type checks on touched files and fix failures.

Done when every dispatched agent has reported in that format with lint and types clean.

## Step 8 — Acceptance gate: reconcile, tick, report

Classify each Acceptance line per issue as **verified done** (its named test ran and passed; quote test and result), **implemented, unverified** (with reason), or **not done**. Confirm no task used a rejected alternative.

Before showing the user anything, write it back to the tracker: fetch the current description, then change `- [ ]` to `- [x]` on verified-done lines only, using a partial patch where the tracker supports one and read-modify-write otherwise. The Acceptance wording stays the author's. Requirements found during implementation go in a separate `## Found during implementation` section appended to the description. Report a failed tracker update alongside the results.

Re-render each checklist fresh from the tracker, every line's status visible.

**The gate:** a batch with every Acceptance line ticked proceeds to Step 9. Any unticked line stops the run before Step 9: report which lines, why, and what would verify them, then wait for the user's typed decision (fix and re-verify, or open the PR with those lines listed as open in its body). A legacy spec with no Acceptance section: say so and ask before committing.

Done when the tracker shows the ticks and the user has the fresh checklist.

## Step 9 — Sync, commit, PR, then the next batch

In this batch's Step 5 location:

- **Sync with this batch's base** (`<base>`, or the branch it stacks on): `git status`, stash if dirty, `git fetch origin`, `git merge origin/<batch base>`, resolve conflicts yourself (ask when genuinely ambiguous), unstash. A no-op merge gets one plain line.
- **Run this batch's confirmed commit and PR intent from Step 4.** Step 4's approval covers every batch.
  - **Commit:** the project's commit skill or convention, else plain `git commit`, scoped to everything Step 7 touched.
  - **PR:** the project's PR skill or convention, else `gh pr create` or `glab mr create`. Base is `<base>` for an independent batch and the branch it stacks on for a stacked one. Pass this batch's issue IDs explicitly so the PR links them. Push the branch either way; a stacked batch builds on that push.
  - **Stack registration** for a stacked batch on GitHub: read [stacked-prs.md](stacked-prs.md) and register it.
- When Step 4 was scope-only and named no commit or PR intent, ask once here.

**More batches remain:** return to Step 5 with the next batch's base (`<base>`, or the pushed branch it stacks on), no pause beyond Steps 7 and 8.

**Last batch done** (or the user stops):
- Worktrees: ask per worktree, recommending removal. Remove is `ExitWorktree` with `action: "remove"` and `discard_changes: true` (expected for a feature branch); keep is `action: "keep"` with the path reported.
- Current checkout: report each batch's branch, base, and push or PR status.

Done when every confirmed batch has a PR (or an explicit decline) and the run's summary is reported.
