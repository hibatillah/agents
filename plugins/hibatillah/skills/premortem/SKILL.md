---
name: premortem
description: Use when the user asks for a premortem or pre-mortem, or wants to know why a project could fail while there is still time to change it, either before it is built (an idea, plan or spec) or when it is built but not yet in production. Triggers include "what could go wrong", "why would this fail", "is this ready to publish" and "sebelum launch". Not for a failure that already happened, reviewing a single diff, or choosing between options.
---

# Premortem

Treat the project as already failed and work out why, while changing it is still cheap. The user finds their own reasons first. Then you add yours as a second reader, tie every reason to evidence, and turn the serious ones into changes.

## Pick the moment

| Moment | Sign | What you read |
|---|---|---|
| **Before building** | An idea, plan or spec, little or no code | The plan, plus notes on earlier projects |
| **Before production** | It runs, but real users don't have it yet | All the code, build, deploy and settings files, plus issues, TODOs, test-user notes and any earlier premortem |

If the user doesn't say and the files don't show it, ask which one.

## Step 1: the user's own reasons

Your first message is only this, in the user's language:

1. One sentence that states the failure as a fact, at a date that fits the project, and nothing about how it failed. "It is April 2027, and {project} has failed."
2. The question: "What happened, step by step? Write every reason you can think of, rough is fine. Take about five minutes."
3. "When you run dry, try these:" and the three questions for this moment.

| Before building | Before production |
|---|---|
| What went wrong the last time you made something like this? | Which part do you hope nobody looks at closely? |
| If a colleague owned this plan, why would it fail? | If a colleague were launching this, what would you warn them about? |
| Why would a user say it failed? | Why would a user, or whoever keeps it running, say it failed? |

Your message ends there. If you already have reasons of your own, keep them for Step 2 and don't hint at them: a list shown early can narrow what the user looks for.

**Go straight to Step 2** when the user has already given reasons, says to skip their part, or launches within a day. If they gave none, say in one line that the list is only yours, and end the report by asking for the reason they would add.

## Step 2: your reasons

Read everything in the table above, then use each pattern for the moment. Use the user's reasons as they are, and go deeper on them before you add new ones.

| Pattern | Ask | Building | Production |
|---|---|---|---|
| Similar work | What stopped the user's earlier projects, and is it in this plan too? | yes | |
| Cause types | What fails in people, tasks, methods and environment? | yes | |
| Every step | For each step of the main flows: what if it doesn't happen, happens twice, or happens wrongly? | | yes |
| Threats | For each part that takes outside input or holds private data: spoofing, tampering, denied actions, leaks, overload, extra rights? | | yes |
| Known production failures | How are errors, settings, leftover placeholders, deploys, expiring certificates and failed dependencies handled? Does a pinned version have a known security hole? | | yes |
| Old records | Which past bug or complaint is still possible today? | | yes |
| Other viewpoints | Why would a user, or the person who runs it, say it failed? | yes | yes |
| Links | Which weak spot in one area causes trouble in another? | yes | yes |
| What is missing | Which whole area has no reason yet? Always last. | yes | yes |

## Step 3: evidence

Every reason has one of these in its evidence field:

- a file and line, a past bug or note, something the user said, or a small test you ran on a copy, that shows **this** problem;
- platform or library behavior, with a link to its documentation, read now. A Stop reason always gets this. For the other levels, "from memory, not checked" is enough;
- **"no evidence yet"**, followed by the cheapest way to find out.

A fact that only makes the reason plausible is not evidence for it. "Most patients are over 45" doesn't show that they will refuse the app, so that reason is "no evidence yet: ask ten patients".

## Step 4: level

| Level | Meaning |
|---|---|
| **Stop** | Don't build or launch until this is changed or tested. It would lose or leak people's data or money, keep everyone from finishing the main flow, or make the rest of the plan pointless |
| **Soon** | Go on, with a date to deal with it. The user would notice it, and could put it right by hand for the first users. A failure that hides itself isn't Soon |
| **Accept** | Live with it. Only the user can decide this, so write "accept?" until they do |

Order the reasons by judgment inside each level, so the first row is the first thing to change. If nearly every row is a Stop, check each one against the Soon line again. When the user asks for number scores, give these levels and say in one sentence that multiplied scores push a rare but fatal problem below a frequent small one.

## Step 5: the report

About 700 words, in this order. Every Stop gets a row, however many there are. Soon and Accept fill the table up to ten rows. Each cell holds one short sentence.

```markdown
**{Go, not yet, or not like this}:** {the one reason that matters most, in a sentence}

| # | Why it failed | From | Evidence | Level | Change |
|---|---|---|---|---|---|
| 1 | {what led to what, one sentence} | you / me / both | {Step 3} | Stop | {fix, test, or accept?} |

**Also seen:** {names of the Soon and Accept reasons left over}
**Not covered:** {areas with no reason yet, and what you couldn't see or run}. This list has gaps.

{One question: which changes do they agree with, and which do they accept?}
```

All of the user's reasons are in the table, including the ones that turn out small. Explanations, code and a new schedule come when the user asks.

After the user decides, offer to save the table with the date and their decisions to `docs/premortem.md`. Before production, go through that file first and say what became of each reason.

## What to promise

A premortem finds more reasons to look at. It doesn't show that the list is complete, and the research behind this skill found no study where projects that ran one failed less often. When the user asks if they are covered, say no and name what wasn't looked at.
