---
name: journal-research
description: Use when the user says "journal research", "jurnal research", "riset jurnal", "lakukan jurnal research untuk X" or "do journal research on X", or wants a guess, number, threshold, claim or design decision validated, proven or disproven with high-ranked journals only (Scopus Q1-Q2, SINTA 1-3). Triggers include "validasi pakai jurnal", "ada jurnalnya nggak", "is there a journal that proves this" and "cari di Scopus/SINTA". Not for ordinary research that may use any web source, news, documentation or product comparisons; use deep-research or a plain search for those.
---

# Journal Research

Take a guess, number or claim and check it against high-ranked journals. The result is a verdict the user can act on: what is proven directly, what is only borrowed from another setting, and what nobody has shown.

**Core rule:** the job ends at one of the three endings in the Stop check, not when the answer feels settled. Taking long is fine. Finishing early is fine too, if the checks pass. If the user is waiting and you can message them, send one line marked "not final yet" and keep going.

## 1. Write down the claim

Split the request into claims that can be checked one by one, and keep the exact number and setting: "5 users find 85% of problems, for any web app" is two claims, the number and the "any". An open question becomes the two or three claims that would answer it. Ask the user only if two readings would lead to different searches.

Start a ledger file in a scratch folder, outside anything tracked by git. After every paper, write its row, its findings and its rank there. The ledger survives a full context; memory does not.

## 2. Search in this order

| Need | Start here | If it is out of reach |
|---|---|---|
| Find papers | OpenAlex `api.openalex.org/works?search=` and Semantic Scholar `api.semanticscholar.org/graph/v1/paper/search?query=` | Crossref `api.crossref.org/works?query=`, PubMed or ERIC for their fields, then web search |
| Find Indonesian papers | Garuda `garuda.kemdiktisaintek.go.id` | Web search in Indonesian, the journal's own site |
| Follow citations | Semantic Scholar `/paper/DOI:{doi}/references` and `/citations`; OpenAlex `filter=cites:{work id}` | The paper's own reference list; web search for its title in quotes |
| Confirm a paper exists | Its DOI on Crossref `api.crossref.org/works/{doi}` | The publisher's page for that DOI |
| Legal full text | `open_access` and `best_oa_location` in OpenAlex (the same data as Unpaywall), `openAccessPdf` in Semantic Scholar | The author's page, a university repository, a preprint of the same paper, ResearchGate or Academia when the author uploaded it |

- These work without a key, with shared limits. Spend page fetches on DOIs, rank pages and full texts, and use the search tool for discovery. On a rate limit, do another step, then retry once.
- Unpaywall's own API requires an email address, so use it only if the user gives one for that purpose.
- For the text itself rather than a tool's summary of it, prefer PubMed Central, arXiv HTML, or a PDF you download and extract.
- Never use Sci-Hub, LibGen or a mirror of unknown origin.

Run these four passes and log every query as you go:

1. **Wording:** at least 5 different wordings across at least 3 databases. Include the field's own terms, and Indonesian terms when SINTA could matter. General web search counts as one database.
2. **Backward:** the reference lists of the two most relevant papers that count.
3. **Forward:** papers that cite those two. Scan the titles of the 100 most cited and the 25 newest.
4. **Contrary:** at least 2 queries worded to find the opposite result ("no effect", "fails", "critique of", "replication").

## 3. Gate every paper

A paper enters the main table only when these cells are filled in this form.

**Identity:** first author, year, title linked to its DOI, confirmed on Crossref or the publisher's page. If you read a preprint or author copy of a journal paper, it counts; add `preprint copy` to the Read cell.

**Rank:** `Q1 · Software · SJR 2025 · checked on SCImago`, linked. Quartiles differ by subject category and by year, so name both.

- Scopus: open the journal's page on `scimagojr.com` (search the journal name, or web-search `[journal] scimagojr`). It passes when its best category is Q1 or Q2 in the latest year shown. Name that category. Add the quartile in the publication year when it differs (`Q3 in 2009`), and any fitting category that ranks lower. SJR starts in 1999. It fails when Scopus stopped covering the journal before the paper appeared. A renamed journal takes the record of its new title; write both titles.
- SINTA: look the journal up on `sinta.kemdiktisaintek.go.id/journals`. If that page refuses, use the ministry's accreditation decree (SK), or the certificate or accreditation page on the journal's own site; it passes when it names rank 1, 2 or 3 and its volume range covers the paper. Write `SINTA 2 · {SINTA site, SK or journal page}, Vol. 7 (2024) to Vol. 11 (2028)`, linked.
- Conference papers, preprints, books and magazines do not pass, whatever their quartile.
- A homepage claim, a CiteScore quartile or a site that republishes SJR data does not confirm a rank. Write `rank not confirmed` and put the paper under Background.

**Read:** what reached you, never what the tool called it.

| Write | When |
|---|---|
| `Full` | You read the text itself through its conclusion, with no cut. Name the last section you saw. Missing supplements or references do not change this |
| `Full, by extract` | A tool that answers questions had the whole document, reported no cut, and it gave you its method, results, and limitations or conclusion as three answers. One request that lists all three is fine if each came back |
| `Partial: method, results; not discussion` | Anything was cut or skipped, or you did not ask for it. Name what is missing |
| `Abstract` | Only the abstract or publisher page, however detailed the answer about it was |
| `Secondhand via X` | Another source described it. It goes under Background |

A paper **counts** when it is in the main table and is either kind of `Full`, or `Partial` with method and results seen. `Abstract` papers stay in the table but cannot carry a verdict. When a direct paper is `Abstract`, in the table or under Background, name it right under the verdict: "{Paper} tests exactly this, but I could only read the abstract, which says X."

**Fit:** `Direct` when the paper tested this claim in this setting. `Adapted from {setting}` when it tested something nearby.

**Weak point:** the one thing that limits the study most, such as no control group, groups that differed at the start, a small sample, or a sponsor with a stake. Check the numbers in its tables against its conclusion.

**Browser:** if the user has a connected browser and a paper or rank page is closed to you, open its own page there and read what their existing session already shows. If it asks for a login, payment or a human check, leave it, mark what you have, and list the paper under Limits. Working without the browser is fine.

## 4. Stop check

In the ledger, number the findings that bear on the verdict: a result for or against the claim, a condition that changes it, or another number or method to use instead. Leave side findings out. A second paper that repeats a finding with other figures is not new unless it changes the verdict, its condition or the number.

- **Base:** the 4 most relevant counted papers, and their numbered findings. Fix the base before you score any run, and score runs in the order you read them. Never reorder papers to get a pass.
- **Run:** the next 2 counted papers, at least one from the backward, forward or contrary pass. Mark each of their findings `same as F3` or `new`, against the base and every earlier run. When unsure, mark it `new`.
- **New share** = new findings in the run / findings in the base. It passes at 5% or less. With fewer than 20 findings in the base, that means zero new ones. If it fails, take the next 2 papers as the new run and keep the same base. The last run you read is the one that must pass.

| Check | Passes when |
|---|---|
| New share | 5% or less, so at least 6 counted papers |
| Read in full | At least 2 papers `Full` or `Full, by extract` |
| Independent | Counted papers come from at least 2 teams with no shared author |
| Wording | 5 wordings, 3 databases |
| Backward and forward | Done for the 2 most relevant papers that count |
| Contrary | 2 queries run, and what they found |

The last three rows must pass before any ending. If a database is out of reach, replace it. If you cannot reach 3, write `search incomplete` in that row and in the first lines of the report.

| Ending | When | Say in the report |
|---|---|---|
| **Settled** | All six rows pass | Nothing extra |
| **Thin** | One of the first three rows fails, and no paper that passes the rank gate is left that you can open | "The evidence is thin", which row failed, and the closed papers to open first |
| **Nothing direct** | No direct paper counts. Read the 6 most relevant adapted ones, then stop. New share is `n/a` | "I cannot confirm this", and what was searched |

A passing check means more searching would add little. It does not mean the claim is true.

## 5. Verdict

| Verdict | When |
|---|---|
| **Supported** | Direct, counted papers show it, and the contrary pass found nothing that outweighs them |
| **Partly supported** | True only under a condition. Name the condition |
| **Contradicted** | Direct, counted papers show otherwise |
| **No evidence yet** | No direct paper counts. Say "I cannot confirm this", then what adapted papers suggest. "No evidence found in Q1-Q2 or SINTA 1-3" is a valid result when the search log backs it |

Judge the exact number, not only the direction. If the user's number fails, give the number or method the papers do support, and label it `Direct`, `Adapted` or `my suggestion`.

## 6. Report

Write in the user's language, labels included, in Markdown from H1, with short sentences and no analogies. The user skims: keep the text outside the tables under 500 words. Paraphrase, quote at most one short sentence per paper, and link every claim to its paper.

```markdown
# {Topic, 2 to 5 words}

**{Verdict}: {the answer in one or two sentences, with the number to use}.**
{What is direct, what is adapted, what is unproven, and the ending if it is not Settled. Two or three sentences.}

| Claim | Verdict | Fit | Papers |
|---|---|---|---|

## Use this instead
{Only when the number or rule fails: the replacement, each line labelled `Direct`, `Adapted` or `my suggestion`.}

## Papers
| Paper | Rank | Method and size | Finding | Weak point | Fit | Read |
|---|---|---|---|---|---|---|

## Disputed
- {who disagrees with whom, and why}

## Background (does not count)
- {source}: {what it says} ({conference / preprint / Q3 / rank not confirmed / secondhand})

## Stop check: {Settled / Thin / Nothing direct}
| Check | Result | Pass? |
|---|---|---|

## Limits
- {papers you could not open, ranks you could not confirm, databases out of reach}

## Search log
| Pass | Database | Query | Kept |
|---|---|---|---|
```

Before you send it, open the ledger and compare every row: a paper marked `Full` has its last section named, every direct `Abstract` paper is named under the verdict, every rank has a category, a year and a link, and no Background source carries the verdict.

## Common mistakes

| Thought | Do this |
|---|---|
| "The last searches kept returning the same papers" | That is a feeling. Compute the new share and run the four passes |
| "The tool gave me the full text, some parts may be missing" | Then it is `Partial`. Say which parts, on that row, not in a general note |
| "This run added a side finding, so it fails" | Side findings are not counted. Only what could change the verdict, its condition or the number |
| "An aggregator says Q1" | Try SCImago's own page. If it stays closed, the paper is Background |
| "The best evidence is a preprint" | Say so under Background. It never decides the verdict |
| "Six papers agree, so it is proven" | Six is where searching may stop. The verdict rests on what they tested |
| "It was shown for interviews, so it holds here" | `Adapted from interviews`, and the verdict says so |

## Where the numbers come from

| Rule | Status |
|---|---|
| Base 4, run 2, 5% or less | Adapted, and only findings that bear on the verdict are counted, which is our change. Guest, Namey & Chen (2020), *PLoS ONE* (Q1), tested it on interview themes, not papers. There it stopped after a median of 6 to 9 interviews, with 62% to 79% of all themes found, and the authors say it does not guarantee saturation. https://doi.org/10.1371/journal.pone.0232076 |
| Backward and forward citations | Mourão et al. (2020), *Information and Software Technology* (Q2 in 2020, Q1 in 2025): database search alone found 43% to 80% of the papers in three software reviews. https://doi.org/10.1016/j.infsof.2020.106294 |
| "Nothing new lately" is not a stop rule | Callaghan & Müller-Hansen (2020), *Systematic Reviews* (Q1): stopping after 50 irrelevant records in a row missed the recall target in 39% of cases. https://doi.org/10.1186/s13643-020-01521-4 |
| Several databases | Kastner et al. (2009), *Journal of Clinical Epidemiology* (Q1), abstract only: overlap between databases can estimate what is missing, but it needs more study as a stop rule. https://doi.org/10.1016/j.jclinepi.2008.06.001 |
| 2 full reads, 2 teams, 5 wordings, 3 databases, 2 contrary queries, 6 adapted papers, 100 and 25 citing titles, the endings, the verdict labels, what counts as read | Design choices of this skill. No paper sets these numbers |
