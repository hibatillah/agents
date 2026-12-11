---
name: watch
description: Use when the user asks whether a movie, TV series, K-drama or other drama is worth watching, wants several titles compared or ranked, asks "should I watch X", or asks if a new, current or "newest this month" release is any good.
---

# Should I watch it?

Research each title on the rating sites below, then give one ranked verdict per title and a comparison table. Every score in the answer comes from a page or search result read in this session. A missing score is `N/A`, never a remembered number.

## 1. Pin down each title

- Classify each one as **Movie**, **Series** or **K-Drama** (use the K-Drama sources for other Asian dramas too).
- If a name fits more than one title (a remake, a new season, the same name in two countries), search first. When the conversation does not settle it, cover each likely match instead of guessing.
- If the user describes a title instead of naming it ("the newest K-drama this month"), search a current release list first, name the title it points to, then research that title.

## 2. Collect scores from every source for its type

| Type | IMDb | Rotten Tomatoes | Letterboxd | MyDramaList |
|---|---|---|---|---|
| Movie | X.X/10 + votes | Critics % / Audience % | X.X/5 | — |
| Series | overall X.X/10 + votes | Critics % / Audience % (overall; per season in the bullets) | if listed | — |
| K-Drama | overall X.X/10 + votes | if listed | if listed | X.X/10 + rank + rating count |

For each source in the title's row:
1. Fetch the title's page on that site. For IMDb, if the title page is blocked, try `imdb.com/title/<id>/reference`.
2. If that fails, search `"[Title]" [year] [site] rating`. Use a score only if the results show one number; if they show different numbers, write `N/A`. Votes you could not read are `votes N/A`.
3. Otherwise write `N/A`, and go on to the next source.

Value codes: `—` means the table gives that source a dash for this type. `N/A` means the source applies (including "if listed") but you found no score. Add `(few ratings)` after any score whose shown review or rating count is under 50. If a fetched page says it is a stored copy older than today, give its date.

Also note 2-3 recurring opinions from reviews (praise and complaints, such as a weak ending, slow pacing, or critics and audience disagreeing).

**New (out less than about two weeks) or still airing:** add an **Early buzz** paragraph of 2-3 sentences from Reddit (r/kdrama, r/television, r/movies), early reviews and MyDramaList comments. For K-dramas also search `[Korean title] 드라마 반응`. Say how many episodes are out. If there are no reviews or reactions yet, say so and say when to check back.

## 3. Decide

- Give each title one verdict: `WATCH IT`, `MAYBE` or `SKIP IT`. A title with no scores and no reactions yet is `MAYBE`.
- Rank titles from most to least recommended.
- If the user's memory, project instructions or this conversation state their taste (genres, shows they've seen, dislikes), weigh it and say in one clause how it moved the verdict. If it does not say whether they've already seen a title, do not assume either way. With no stated taste, judge on reception alone.

## 4. Answer in this shape

Research quietly; send the answer once. Follow the user's own heading and format preferences where they set them. For each title, in rank order:

```markdown
## 1. Title (Year) · K-Drama · WATCH IT (top pick)
IMDb 8.4/10 (52k) · RT N/A · Letterboxd N/A · MDL 9.0/10 (#12, 98k)
- Strength from the reviews
- Strength from the reviews
- Caveat from the reviews
```

Then one table: `# | Title | Year | Type | IMDb | RT Critics | RT Audience | Letterboxd | MDL | Verdict`. Then one closing sentence: a viewing order if several are worth it, or the plain verdict. End with `Sources:`, the pages you read that gave a score or an opinion.

## Common mistakes

| Mistake | Fix |
|---|---|
| One site per title, then stopping | Every source in the title's row, each with a value or `N/A` |
| IMDb blocked, so IMDb dropped | Try `/reference`, then the search fallback |
| Search results disagree, so one number is picked | Write `N/A` |
| "Too early to say" for a new release | Write the Early buzz paragraph |
| Episode count or runtime from memory | Check it on a page, or leave it out |
| "Worth a try" instead of a verdict | Exactly one of the three labels |
