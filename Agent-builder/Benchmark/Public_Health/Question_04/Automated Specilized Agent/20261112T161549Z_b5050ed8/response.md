The summaries rank different tracts because they measure different things. **Summary A is a prevalence percentage**: all 2,231 tract values match the supplied `casthma_crudeprev` field. **Summary B is that percentage multiplied by the tract’s all-age population and divided by 100.** It is therefore an implied count-like estimate, not a count of observed cases; larger tracts can rank high even when their prevalence is lower.

If `casthma` is the adult asthma measure, a more appropriate count approximation uses the **18+ population**, not total population. The supplied files do not include a date or codebook, so that interpretation and the compatibility of population vintages should be confirmed before formal use.

| Comparison | Leading tract | What it says |
|---|---|---|
| Highest crude prevalence point estimate | **36005031900, Bronx:** 16.6% (95% CI 14.7–18.4); 441 adults 18+ | Highest estimated prevalence; small tract |
| Largest approximate adult count* | **36061004400, New York County:** about **1,347** (8.7% × 15,478 adults 18+) | Largest estimated number; lower prevalence but much larger adult population |

\*Prevalence × adult population ÷ 100. This is a population-scaled estimate, not an observed case count.

For the New York County tract, Summary B gives **1,498.314** by applying 8.7% to its all-age population of 17,222; applying it to the 18+ population gives about **1,347**. Across tracts, those calculations sum to about 895,653 and 713,560, respectively. Neither sum should be treated as a verified count of people with asthma.

The Bronx tract has the highest **point estimate**, but its confidence interval overlaps the next-highest tract’s; the supplied data do not establish a definitive ranking of underlying prevalence. A defensible report should distinguish prevalence from estimated count, disclose the denominator and time period, and avoid a single unqualified “greatest burden” claim.

I saved the tract-level values and ranks in `Workspace/asthma_tract_comparison.csv`.
