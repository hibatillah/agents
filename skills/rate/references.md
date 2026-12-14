# References

Where each part of the `rate` formula comes from, and which numbers are our own design choices.

## Quality score

- **Bayesian average (shrinkage toward a prior mean).** Pulling a small-sample average toward the overall mean gives more accurate estimates than the raw average. Efron, B. & Morris, C. (1975). Data Analysis Using Stein's Estimator and Its Generalizations. *Journal of the American Statistical Association*, 70(350), 311-319.
- **IMDb weighted rating.** IMDb uses the same form, `WR = (vR + mC) / (v + m)`, for its Top 250 list. IMDb Help: Top 250 FAQ.
- **Why Rotten Tomatoes is a filter, not an average.** The Tomatometer is the share of positive critic reviews, not how good the reviews say a title is. Rotten Tomatoes: About.
- **Why the mean alone can mislead.** Online ratings are often J-shaped (many 5s, some 1s, few in between), so a mean hides polarization. Hu, N., Zhang, J. & Pavlou, P. (2009). Overcoming the J-shaped Distribution of Product Reviews. *Communications of the ACM*, 52(10), 144-147.
- **Self-selection of raters.** People with extreme experiences are more likely to rate. Schoenmueller, V., Netzer, O. & Stahl, F. (2020). The Polarity of Online Reviews. *Journal of Marketing Research*.
- **Fan inflation (herding).** One early positive vote raised later positive ratings by 32% in a randomized experiment. Muchnik, L., Aral, S. & Taylor, S. J. (2013). Social Influence Bias: A Randomized Experiment. *Science*, 341(6146), 647-651.

## Taste fit (personal mode)

- **Content-based filtering.** Matching a profile of the user's preferences against features of each item (here, genres and setting tags) is the standard content-based recommendation method. TODO before publishing: confirm and cite the survey sources, for example Pazzani & Billsus, "Content-Based Recommendation Systems" (The Adaptive Web, 2007) and Lops, de Gemmis & Semeraro, "Content-based Recommender Systems: State of the Art and Trends" (Recommender Systems Handbook, 2011). Not yet checked.

## Design choices (not from research)

These numbers are starting points chosen for this skill, to be tuned against titles the user has already rated:

- m = 1,000 and C = 6.5 in the Bayesian average.
- Verdict thresholds 8.0 and 6.5, tie margin 0.2.
- Warning cut-offs: 1.5 points, 20 points, 15% one-star votes.
- Taste weights on a -1 to +1 scale, taste fit capped at 1 point.
- Genre 70% and setting 30% in the taste fit.

Full research notes: "Cara memberi skor drama, film, dan series" (Claude Doc, Dec 13, 2026).
