---
name: council
description: Use when the user wants a real decision, plan, or draft pressure-tested from several angles before committing. Triggers include "council this", "run the council", "pressure-test this", "I'm torn between X and Y", and "should I X or Y" when the options carry real cost or risk. Not for factual lookups, questions with one correct answer, or pure writing and summarizing tasks.
---

# Council

Put one hard question in front of five advisors who each think in a different way, let them judge each other's answers without knowing who wrote what, then hand the user one clear recommendation that shows where the advisors agree and where they split.

The process follows the Delphi method: an independent first round, anonymous feedback, a chance to revise, a group score, and a neutral facilitator. The advisors are sub-agents of one model with different lenses, not independent human experts, so treat the result as a structured second opinion, not as a Delphi study.

## When to run it

| Situation | Action |
|---|---|
| Two or more options, a wrong call is costly, no single source settles it | Run the council |
| Factual question, one correct answer, or a writing or summarizing task | Answer directly. Do not run the council |
| "Should I" with no real tradeoff | Answer directly |
| Unsure whether it is worth it | Ask the user once. A session starts 11 sub-agents |

If this environment cannot run sub-agents in parallel, say so and answer directly. Do not play five advisors in one turn: the isolation is the point.

## The five lenses

Lenses are ways of thinking, not characters. They are paired to pull against each other: Skeptic against Upside, First-principles against Doer, and the Newcomer as a reader with no background.

| Lens | What it chases |
|---|---|
| Skeptic | The part most likely to fail, and the assumptions that have no evidence behind them |
| First-principles | The real goal underneath, and whether this is even the right question |
| Upside | What is being missed if this works better than expected |
| Newcomer | Reads only the brief, no background. Flags what is unclear or sounds like jargon |
| Doer | Whether it can be done, what it costs, and the smallest step that can happen this week |

## Workflow

### 1. Gate

Check the question against "When to run it". If it does not qualify, answer it directly and stop.

### 2. Gather context

Read at most three relevant files: the project's `CLAUDE.md`, files the user named, and earlier decision notes if they exist. Never read secrets such as `.env`.

### 3. Write the brief

Write one neutral brief that every advisor receives:

- The decision and the options on the table
- Constraints (budget, time, skills, existing commitments)
- What is at stake
- What a good outcome looks like

Add no opinion of your own. If the question is too vague to brief, ask the user one question, then continue.

### 4. Round 1: independent answers

Start five sub-agents in parallel, in one message, one per lens. Each receives only its lens and the brief, never another advisor's answer.

```
You are the {LENS} advisor on a council.
Your lens: {LENS DESCRIPTION}

The question:
---
{BRIEF}
---

Answer from your lens only. Commit to a position; do not balance it, the other
advisors cover the other angles. 150-250 words, no preamble. Use this shape:
Position: one sentence
Reasoning: why
Key risk or opportunity: the single most important one
Confidence: low / medium / high
```

### 5. Anonymize

Shuffle the five answers, label them A to E, and remove lens names and any line that reveals the lens. Keep the label-to-lens map yourself. Never send it to an advisor.

### 6. Round 2: review and revise

Start five sub-agents in parallel again, same lenses. Each receives the brief, its own Round 1 answer (without a letter), and the other four answers with their letters. Do not say which position is the majority.

```
You are the {LENS} advisor on a council. This is the review round.

The question:
---
{BRIEF}
---

Your Round 1 answer:
{OWN ANSWER}

The other advisors' answers:
{FOUR ANONYMIZED ANSWERS, LABELED}

Do four things, under 200 words in total:
1. Rank the four answers above from most to least useful for this decision.
   Give the letters in order.
2. Name the biggest blind spot among them.
3. Name one thing every answer, yours included, missed.
4. Keep or revise your own position, with one sentence of reasoning.
   If you revise, state the new position in one sentence.
```

### 7. Tally

Compute this yourself, not in a sub-agent:

- **Borda score** per answer: rank 1 = 3 points, rank 2 = 2, rank 3 = 1, rank 4 = 0. Each answer is ranked by four reviewers, so the maximum is 12.
- **Revisions**: which lenses changed position in Round 2.
- **Agreement**: "agree" when at least 4 of the 5 final positions point to the same option. Otherwise "split".

### 8. Synthesize

Start one facilitator sub-agent. It receives the brief, both rounds with lens names restored, and the tally. The facilitator argues for no lens. It may side with a minority when that reasoning is the strongest, and then must say why. It must never smooth a real disagreement into a fake consensus.

### 9. Present in chat

Show the verdict in chat using the format below. Save a transcript file only when the user asks.

## Output format

```markdown
## Council: {short topic}

**Recommendation:** {a clear answer in 2-3 sentences, never "it depends"}
**Confidence:** {high / medium / low}, because {4-5 of 5 agree, or the council split}

### Where the council agrees
- {point}

### Where the council splits
- {each side, and why both are reasonable}

### Blind spots found in review
- {what surfaced only in Round 2}

### Scores
| Lens | Borda score | Changed position? |
|---|---|---|

### First step
{one concrete action, not a list}
```

## Rules

| Rule | Why |
|---|---|
| Round 1 always parallel and isolated | Seeing others' answers early shrinks the range of ideas without making them more accurate |
| Round 2 always anonymous, with no majority hint | Stops reviewers deferring to a lens or to the crowd |
| Disagreement stays visible in the output | Feedback rounds can push people toward a view; the user should see the split |
| At most two rounds | Delphi stops once positions stabilize; a third round costs tokens for little change |
| Recommendation first, details after | The user needs the answer before the reasoning |

## References

This skill follows the core principles of the Delphi method: anonymous input, an independent first round, iteration with controlled feedback, a statistical group response, and a neutral facilitator. The advisors are sub-agents of one model with different lenses, not independent human experts. The two-round limit, Borda scoring, and the 4-of-5 agreement rule are design choices of this skill, not taken from the sources.

- Dalkey, N., & Helmer, O. (1963). An experimental application of the Delphi method to the use of experts. *Management Science*, 9(3), 458-467. https://doi.org/10.1287/mnsc.9.3.458
- Hsu, C.-C., & Sandford, B. A. (2007). The Delphi technique: Making sense of consensus. *Practical Assessment, Research & Evaluation*, 12(10). https://doi.org/10.7275/pdz9-th90
- Okoli, C., & Pawlowski, S. D. (2004). The Delphi method as a research tool: An example, design considerations and applications. *Information & Management*, 42(1), 15-29. https://doi.org/10.1016/j.im.2003.11.002
- Lorenz, J., Rauhut, H., Schweitzer, F., & Helbing, D. (2011). How social influence can undermine the wisdom of crowd effect. *PNAS*, 108(22), 9020-9025. https://doi.org/10.1073/pnas.1008636108
- The idea of a model council with anonymous peer review and a chairman comes from Andrej Karpathy's llm-council project.
