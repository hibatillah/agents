# Personal weights - DRAFT

Draft from the user's voice call, Dec 13-14, 2026. Read by the rate skill in personal mode.
Used only when the skill is called with the keyword `personal` as an argument; the default mode stays objective.

Skill name: rename `watch` to `rate` (decided Dec 14, 2026). The user names the title; the skill only scores it.

Scale: -1 strongly dislike, -0.5 dislike, 0 neutral, +0.5 like, +1 strongly like.
Combined genres (e.g. romcom) are scored from the share of each genre; no combo bonus for now.

| Weight | Genres |
|---|---|
| +1 | Romance, Sci-fi, Medical |
| +0.5 | Action, Thriller, Mystery, Crime, Fantasy, Horror, Life (slice of life), Adventure, Superhero, Disaster, Survival, Zombies, School, Parody/Satire, Reality show |
| 0 | Comedy, Drama, Supernatural, Psychological, Youth, Family, Law, Business, Military, War, Spy, Noir, Suspense, Tragedy, Friendship, Vampire, Tokusatsu, Animation, Variety show, Game show, Sports |
| -0.5 | Melodrama, Historical, Political, Music, Biography, Martial arts, Western, Cooking/Food, Talk show |
| -1 | Wuxia, Documentary, Sitcom |

## Setting weights (from tags, not genres)

Era and setting come from tags (e.g. MyDramaList tags such as "Republican Era" or a dynasty), not from the Historical genre.

| Weight | Era / time |
|---|---|
| +1 | Modern, Futuristic, Time travel |
| 0 | Early modern (about 1800s to 1900s, e.g. Republican Era) |
| -1 | Dynastic / kingdom era |

| Weight | World / place |
|---|---|
| +1 | Hospital / medical world |
| +0.5 | Crime / police world, Fantasy world (general), School / campus, Office / workplace, Entertainment world (idols, celebrities) |
| 0 | Military, Business / chaebol, Family life, Sports |
| -0.5 | Rural / village, Culinary |
| -1 | Xianxia (gods, immortals, cultivation) |

## Combining genre and setting (decided Dec 14, 2026)

- Overlapping genre and setting pairs now share one weight, so nothing is counted twice: Medical / Hospital +1, Crime / police world +0.5, Fantasy / fantasy world +0.5, Sports 0. School, Military, Business, Family and Cooking / Culinary already matched.
- Historical: use the era split (dynastic -1, early modern 0). Use the Historical genre weight -0.5 only when a title has no era tag.
- Genre fit and setting fit are scored separately, then combined at genre 70% and setting 30%. The 70:30 split is a design choice, not from research.

Not yet set: post-apocalyptic, alternate history, tropes (e.g. enemies to lovers).
