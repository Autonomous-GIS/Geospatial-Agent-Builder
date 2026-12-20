# King County tract poverty maps: classification decision

## Measure and coverage
The mapped measure is `below_poverty_est / poverty_universe_est` for each census tract (ACS estimates; no rounding before classification). The supplied files yield **495** King County tracts, of which **494** have valid rates. The observed range is **0.29%–60.69%**. Tract **53033990100** has a zero poverty-universe denominator and is unavailable—not a 0% rate. It is hatched gray in both maps. Source vintage and margins of error are absent from the supplied table, so neither currency nor statistical reliability can be assessed; these are area summaries, not individual conditions.

## What changes
Map A uses five county quantiles (roughly equal tract counts; counts by class: 99, 99, 98, 99, 99). It highlights the highest-ranked fifth as a broad relative-priority cohort. Map B uses five Fisher–Jenks natural-breaks groups (counts: 243, 150, 72, 20, 9), emphasizing clusters in the skewed distribution and isolating the extreme upper tail. The highest class contains **99** tracts in A but **9** in B; **9** are in both. Thus the most extreme B tracts are nested within A's broader high-rate group, while A labels 90 additional tracts in its top category. Across all valid tracts, **386 of 494** change class. Class changes are visual re-labelings, not changes in underlying estimates.

## Recommendation
Use **Map A (quantiles)** as the planning-facing overview when the purpose is to compare relative tract rank and identify a reasonably broad cohort for follow-up. Pair it with `map_data.csv` for actual rates, and use Map B as a sensitivity view that shows the small extreme tail without making it the sole definition of disadvantage. Neither scheme establishes an eligibility threshold or proves that a darker tract differs significantly from a lighter one. Confirm the ACS vintage and review margins of error before operational targeting; combine rates with population counts and community evidence where decisions require need or service volumes.

## Classification details
Five classes; quantiles versus natural breaks (Fisher–Jenks), both calculated on the same 494 unrounded valid rates. Each class includes values up to and including its upper break; exact breaks and tract assignments are in `map_data.csv`. Both maps share a sequential palette and visibly distinguish unavailable data.
