**The summaries rank different quantities.** Summary A matches the supplied `casthma_crudeprev` field exactly and is a prevalence percentage. Summary B is not another prevalence measure: for every tract it equals `totalpopulation × Summary A ÷ 100`. That makes it a count-like score, so large tracts can rank highly even when their prevalence is lower.

| Measure and ranking | Five highest tracts |
|---|---|
| **Prevalence (Summary A)** | Bronx `36005031900`: **16.6%**; Bronx `36005014500`: **15.3%**; Bronx `36005005300`: **15.2%**; Kings `36047090800`: **14.9%**; Kings `36047094402`: **14.9%** |
| **Estimated adult burden**¹ | New York `36061004400`: **~1,347**; New York `36061018900`: **~1,100**; New York `36061024500`: **~1,071**; Queens `36081045500`: **~1,057**; New York `36061013800`: **~1,023** |

¹ Calculated as `totalpop18plus × prevalence ÷ 100`. This is a denominator-aligned **estimate**, not an observed case count, and is appropriate only if the prevalence measure is adult-specific and the population and prevalence refer to compatible periods.

The difference is consequential: tract `36005031900` has the highest prevalence but only 454 residents, giving an estimated adult burden of about 73. A more populous tract, `36061004400`, has 8.7% prevalence but an estimated adult burden of about 1,347. None of Summary A’s top five appear in Summary B’s top five.

**Recommendation:** use prevalence to compare the share of adults estimated to have asthma, and an adult-population-weighted estimate to compare potential service volume—provided the adult scope and data vintages match. The supplied files do not include a codebook or reference dates, so that denominator and time-period alignment could not be confirmed. The tract prevalence confidence intervals also caution against treating small differences in rank as definitive.

I checked all 2,231 tracts: the IDs join one-to-one, the comparison fields have no missing values, and both summary formulas match the supplied source data. The full tract-level comparison is saved as `Workspace/asthma_tract_comparison.csv`; methods and limitations are recorded in `Workspace/skill_task_state.json`.
