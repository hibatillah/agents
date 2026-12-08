---
name: add-issues
description: Turn the current discussion into decision-locked tracker issues that run-issues can execute.
argument-hint: "[what to spec; optionally a project, assignee, priority]"
disable-model-invocation: true
---

Turn what has been discussed into tracker issues an agent can execute cold with `run-issues` (`/hibatillah:run-issues`), without re-deciding the approach. The output of this skill is issues. Implementation and commits belong to `run-issues`, which plans fresh against the code as it is at execution time.

A loose spec lets the executing agent pick a reasonable approach the author already rejected. So every spec **locks** the approach (decisions plus rejected alternatives), **anchors** it in the repo's existing patterns, and defines done as an acceptance checklist `run-issues` must tick before it opens a PR.

The arguments are what to spec, and optionally a project, assignee, or priority.

## Step 0 — Resolve the tracker

Read the project's agent docs (`AGENTS.md`, `CLAUDE.md`) for the tracker, the team or project, and any labels. With no answer there, detect a connected tracker MCP server or a CLI the repo already uses, and ask which when several fit. The operations needed: search issues, create an issue, set blocked-by, set related. Map each to what the tracker offers; a missing relation type goes into the spec's Dependencies line and the report.

Done when a cheap read (list teams, projects, or recent issues) succeeds. With no working tracker, continue through Step 3 and deliver the specs unpublished: one issue in chat, several as one Markdown file each (title as H1), then stop.

## Step 1 — Gather context, decide the issue set

- Synthesize from the conversation and arguments. Interview the user only for what is missing. Fetch any referenced issue, PR, or file in full.
- Search the tracker for an existing match before drafting.
- Explore before drafting: the project's code-navigation tooling first, then every doc the project maps to the areas touched, then architecture decision records in the area (a decision that contradicts one names it and says why). A spec needs exact module, function, and component names and the convention each area follows.
- Look for a prefactor that makes the change easy; it becomes a decision.
- When the change alters a default that lives in stored state (a seeded row, a config table, a registry), decide how existing rows get it.

### Sizing gate: one issue is one PR

An issue is one reviewable, mergeable PR. Split when any signal holds:
- More than one area carries independent risk, so each could ship alone.
- A behaviour change is mixed with a mechanical refactor.
- A rollout order exists (migration before code, env var before its reader).
- The change passes about 40 files, 8 decisions, or 10 acceptance lines (defaults; project docs may set others).

Split by risk and independent shippability, not by code layer: foundation plus a lint ratchet; a behaviour-preserving mechanical migration; behaviour changes with a rollout note. Each issue merges alone into the base branch and carries its own tests. Restatement → Dependencies names the blocking issues.

Done when every planned issue has the verdict "fits one PR" with each signal checked against an estimate from the exploration.

## Step 2 — Draft each spec

Ask the user only for a decision that is theirs (a boundary they have not weighed in on). Make every other decision and record it.

<spec-template>

## Problem
The problem, from the user's side. 2-5 sentences.

## Solution
What changes for the user, from their side. 2-5 sentences.

## Restatement
The plan sketch `run-issues` compares its own against:
- **Areas:** layers or packages touched, in dependency order.
- **Shape:** the change per area, one line each, citing decisions (`D1`, `D2`…).
- **Conventions:** each convention doc that applies and the one thing it establishes here, e.g. "`<doc path>`: the server action returns `{ data } | { error }`".
- **Dependencies:** issues that must merge first (blocked-by), or "none".

## Decisions
One block per decision a planner could plausibly make differently:

**D1: <what is chosen, imperative>**
- Why: <the force that makes this right here>
- Rejected: <alternative>: <why it is wrong here>
- Rejected: <alternative>: <why> (every alternative a competent engineer might reach for)

## Anchors
Existing code to mirror or extend, by path and symbol: `<path/to/module>` (`<symbolName>`). A snippet only where no doc or file states the pattern cleanly.

## Contracts
Real code for every new or changed boundary: types and interfaces, table columns, API request and response, exported signatures, user-facing strings in every supported language. Signatures and shapes only.

## Acceptance
Checkable Given/When/Then lines, each naming its proving test:
- [ ] A1 Given <state>, when <action>, then <observable result>. Test: <test kind and file or case>
Cover the happy path, every denial (who cannot, with the exact response), edge cases, and every promise a decision makes.

## Execution
The subagent per area, from the agents the project defines (e.g. `.claude/agents/*.md` or the project's docs), one line each with the reason. `general-purpose` named explicitly when none fits.

## Out of scope
What a planner might add and must leave out.

## Notes (optional)
Links, prior incidents, follow-ups.

</spec-template>

Writing rules:
- One spec is one PR; a split replaces any decision that sequences PRs.
- Every decision states its choice, in the form "Use `<mechanism>` for pending state." A real guardrail (security boundary, destructive action) names what to do instead.
- Contracts carry code, because signatures and shapes stay true; patterns carry pointers, because bodies go stale.

Done when every section holds content (a section you cannot fill means Step 1 is unfinished).

## Step 3 — Self-review

Re-read every spec once and fix inline. Done when each check holds:
- **Coverage:** everything asked maps to a decision and an acceptance line.
- **Lock:** each decision lists the alternatives a planner would reach for, each with its reason.
- **Traceability:** every decision appears in Restatement → Shape and has an acceptance line; every acceptance line names its test.
- **Consistency:** names, types, and paths agree across Restatement, Anchors, Contracts, Acceptance, and across issues touching the same code.
- **Execution:** every area has a subagent that exists.
- **Size:** each spec still passes the sizing gate.

## Step 4 — Resolve fields

- **Team or project:** the one the project docs or user name; ask when several fit. Resolve by name.
- **Priority:** the tracker's default, changed only when the user names one.
- **Assignee:** set only on an explicit request ("assign to me" is the current user).
- **Labels:** the project's ready-for-agent label, when the docs name one and the tracker has it.

## Step 5 — Publish, then report

Create blocking issues first, then each dependent with its blocked-by set; mark siblings split from one piece of work as related. Each issue gets the full spec as its description plus the resolved fields. Invoking this skill is the go-ahead, so publish without a further approval prompt.

Done when every issue exists. Report each as a link built from the tracker's returned URL, e.g. `[PROJ-123](<url>)`.
