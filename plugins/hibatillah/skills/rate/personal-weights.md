# Personal weights (example template)

Read by the rate skill in personal mode. Used only when the skill is called with the keyword `personal` as an argument; the default mode stays objective.

The weights below are an example. Replace them with your own before relying on the taste-fit score. The skill only scores titles the user names.

Scale: -1 strongly dislike, -0.5 dislike, 0 neutral, +0.5 like, +1 strongly like.
Combined genres (for example romcom) are scored from the share of each genre; there is no combo bonus.

## Genre weights

| Weight | Genres (example) |
|---|---|
| +1 | Genre A, Genre B |
| +0.5 | Genre C, Genre D, Genre E |
| 0 | Genre F, Genre G, Genre H |
| -0.5 | Genre I, Genre J |
| -1 | Genre K |

List every genre you want scored. A genre missing from the table counts as 0.

## Setting weights (from tags, not genres)

Era and setting come from tags (for example MyDramaList tags such as an era name or a dynasty), not from the Historical genre.

| Weight | Era / time (example) |
|---|---|
| +1 | Era A |
| 0 | Era B |
| -1 | Era C |

| Weight | World / place (example) |
|---|---|
| +1 | World A |
| +0.5 | World B, World C |
| 0 | World D |
| -0.5 | World E |
| -1 | World F |

## Combining genre and setting

- Where a genre and a setting overlap (for example a Medical genre and a hospital world), give both the same weight so nothing is counted twice.
- Historical: use the era weights. Use the Historical genre weight only when a title has no era tag.
- Genre fit and setting fit are scored separately, then combined at genre 70% and setting 30%. The 70:30 split is a design choice, not from research.

Not set by default: post-apocalyptic, alternate history, tropes (for example enemies to lovers). Add them if they matter to you.
