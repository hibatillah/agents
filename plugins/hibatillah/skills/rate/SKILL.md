---
name: rate
description: Use when the user names one or more movies, TV series, K-dramas or other dramas and asks whether they are worth watching, wants them scored, compared or ranked, or asks "should I watch X". Add the argument `personal` to also score the titles against the user's own taste.
---

# Rate a movie, series or drama

Score each title the user names with one fixed formula, so the same data always gives the same verdict. Every rating in the answer comes from a page or search result read in this session. A missing rating is `N/A`, never a remembered number.

Two modes:

- **Default (objective):** quality score from public ratings only. No taste is applied.
- **Personal:** only when the call includes the argument `personal`. Adds a taste-fit score from `personal-weights.md` and shows it beside the quality score, never in place of it.

This skill scores titles the user names. It does not suggest new titles.

## 1. Pin down each title

- Classify each one as **Movie**, **Series** or **Drama** (Asian dramas, including K-dramas, C-dramas and J-dramas).
- If a name fits more than one title (a remake, a new season, the same name in two countries), search first. When the conversation does not settle it, cover each likely match instead of guessing.

## 2. Collect ratings from every source for its type

| Type | IMDb | Letterboxd | MyDramaList | Rotten Tomatoes |
|---|---|---|---|---|
| Movie | X.X/10 + votes | X.X/5 + ratings count | — | Critics % / Audience % |
| Series | X.X/10 + votes | if listed | — | Critics % / Audience % |
| Drama | X.X/10 + votes | if listed | X.X/10 + rating count | if listed |

For each source in the title's row:
1. Fetch the title's page. For IMDb, if the page is blocked, try `imdb.com/title/<id>/reference`.
2. If that fails, search `"[Title]" [year] [site] rating`. Use a number only if the results agree on one; if they differ, write `N/A`.
3. Otherwise write `N/A` and go on.

Also record:
- 2-3 recurring opinions from reviews (praise and complaints).
- In personal mode only: the title's genres and setting tags (era, place, world) from MyDramaList or IMDb, as listed on the page.
- If IMDb shows the rating histogram, the share of 1-star votes.

**New (out less than about two weeks) or still airing:** add an **Early buzz** bullet from Reddit, early reviews and MyDramaList comments, and say how many episodes are out. If there are no reactions yet, say so.

## 3. Quality score (both modes)

1. **Normalize to 0-10.** IMDb and MyDramaList as shown; Letterboxd x 2. Rotten Tomatoes is a percentage of positive reviews, not a level of quality, so it is never averaged in; it is only a filter (step 5).
2. **Bayesian average per source**, with m = 1,000 and C = 6.5 for every source. If the vote count is `N/A`, use v = 50.

   `S_s = (v_s x R_s + 1000 x 6.5) / (v_s + 1000)`
3. **Combine sources**, weighting each by its share of real votes:

   `w_s = v_s / (v_s + 1000)`, then `S = sum(w_s x S_s) / sum(w_s)`
4. **Confidence** from total votes V across sources: low if V < 1,000, medium if 1,000-10,000, high if > 10,000.
5. **Verdict:**

| Verdict | Rule |
|---|---|
| WATCH IT | S >= 8.0, confidence medium or high, and Tomatometer >= 60% when listed |
| SKIP IT | S < 6.5, or Tomatometer and audience score both < 60% |
| MAYBE | everything else, including every low-confidence title and titles with no ratings |

6. **Warnings** (written in the bullets, never change S): sources disagree when the highest and lowest normalized scores differ by more than 1.5; RT critics and audience differ by 20 points or more; polarized when 1-star votes are 15% or more of the IMDb histogram.

Rank by S. Titles within 0.2 of each other are a tie: break it by confidence, then (personal mode only) by taste fit.

## 4. Taste fit (personal mode only)

Read `personal-weights.md`. Each genre and setting has a weight from -1 to +1.

1. **Genre shares:** estimate each listed genre's share of the story from its tags, synopsis and reviews, adding up to 100% (for example romance 60%, comedy 25%, mystery 15%). A romcom is scored as its Romance and Comedy shares; there is no combo bonus.
2. **Genre fit** = sum of (share x weight). **Setting fit** = average weight of the setting tags found. Historical titles use the era weights; the Historical genre weight applies only when the title has no era tag.
3. **Taste fit** = 0.7 x genre fit + 0.3 x setting fit (from -1 to +1).
4. **Score for you** = S + taste fit. The verdict for the personal line uses the same thresholds on this score.

Always show the quality score beside the personal score, so a well-made title outside the user's taste stays visible.

## 5. Answer in this shape

Research quietly; send the answer once, with no narration before it ("I'll look up...", "Arithmetic checks out...") and no remarks about the user's wording. Follow the user's own heading and format preferences where they set them. Keep it compact: no full sentences where a label does the job.

Chat renders Markdown, not HTML, so a "chip" is an inline code span: `` `WATCH IT` ``. A source chip is a link around a code span: ``[`MDL`](url)``. Do not use image badges; they need an outside image host and may not render.

The answer has these parts, in this order:

1. **Ranking**, first, so the result shows without scrolling. One line per title, best first:

   ```markdown
   1. **Title A** `WATCH IT` `8.92` `For you 9.41`
   2. **Title B** `MAYBE` `7.40` `For you 7.10`
   ```
   `For you` appears in personal mode only.
2. **Source status**, one line, only for sources that gave nothing, with the reason in one or two words: `IMDb blocked · Letterboxd 404 · RT no score`. Skip the line when every source gave a value. Do not explain what a missing source means for the warnings.
3. **One block per title**, in rank order:

   ```markdown
   ### 1. Title A (2026) · Drama
   `WATCH IT` `Score 8.92` `For you 9.41` `High confidence`
   `IMDb 8.4 (52k)` `MDL 9.0 (99k)`
   - Praise: 3-6 words each, comma-separated
   - Caveat: one short line
   - ⚠ Warning: one short line, if any
   ```
   Rating chips list only sources with a value; write vote counts as 13k, 1.2M. Each bullet fits on one line. Put early buzz (step 2) in the same bullets, labelled `Early buzz:`.
4. **Table**: `# | Title | Year | Type | <sources> | Score | Confidence | Verdict`, plus `For you` in personal mode. Leave out any source column that is `N/A` for every title.
5. **Taste fit** (personal mode only), one line per title, shares as plain numbers:

   ```markdown
   - Title A: Romance 50 · Youth 25 · Drama 25 · campus +0.5 → fit +0.50
   ```
6. **Verdict line**: one sentence with the viewing order, naming any tie and how it was broken.
7. **Sources** as chips, grouped per title on one line each, labelled by site and page kind:

   ```markdown
   **Sources**
   - Title A: [`MDL`](url) [`Reviews`](url) [`News`](url)
   - Title B: [`MDL`](url) [`RT`](url)
   ```
   List only pages that gave a rating or an opinion.

## Common mistakes

| Mistake | Fix |
|---|---|
| One site per title, then stopping | Every source in the title's row, each with a value or `N/A` |
| Averaging RT into the score | RT is a filter only |
| Picking a verdict by feel | Use S and the threshold table |
| Applying taste without `personal` | Default mode is objective |
| Replacing the quality score with the personal score | Show both |
| Episode count or rating from memory | Read it on a page, or write `N/A` |
| Ranking only at the bottom in the table | Ranking list first, table after the title blocks |
| Sentences explaining missing sources, sources as a long list | One status line; sources as link chips |

## Why these formulas

See `references.md` for the research behind each step and which numbers are design choices.
