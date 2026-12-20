## Finding: comparison is blocked

I can’t determine which tracts truly have the greatest asthma burden—or explain the specific disagreement—from the available evidence. The two summaries contain only `tractfips` and `asthma_burden_value`; both are marked **unverified**, with no measure definition, period, source, or boundary vintage. Each has 2,231 rows, but that does not establish that they cover the same tracts or measure the same thing.

The summaries’ geography fields passed a structural validation check, but that check does not establish their meaning or comparability. The separate file `places_nyc_tracts.csv` includes fields that look like asthma prevalence and confidence intervals, but its source is also unverified. A CDC PLACES validation attempt was **blocked** because the file was not identified as CDC PLACES output. I therefore cannot treat it as a verified modeled estimate or use it to resolve the disagreement.

**So the exact reason for the disagreement remains unknown.** Plausible explanations to check—not findings—include different measures (for example, estimated prevalence versus asthma-related hospital or emergency visits), counts versus rates, different periods or populations, different age adjustment, or different tract vintages. Counts and rates can rank places differently because counts reflect population size as well as burden.

## Defensible comparison

Before comparing tract rankings, establish for each summary:

- What the value measures and its case definition.
- Whether it is observed events or a modeled estimate.
- Numerator, population-at-risk denominator, and period.
- Crude or age-adjusted measure, and any uncertainty interval.
- Tract boundary vintage and tract coverage.

Then compare only matched tracts under a common definition, period, and geography. Keep modeled prevalence separate from observed event rates, and do not treat missing or suppressed values as zero. If either summary is based on observed counts, a rate comparison also requires an approved privacy-disclosure check; those checks and calculations could not be performed here.

**Status: DRAFT / partial; no tract ranking or numeric finding is supportable.** To explain the discrepancy, I need the source and measure documentation for each summary (especially its period, numerator/denominator or modeled-measure definition, and geography vintage). The local files are `asthma_summary_a.csv` (SHA-256 `6170d3b0…ee0892d`) and `asthma_summary_b.csv` (SHA-256 `4c7f436a…f9172a3`).
