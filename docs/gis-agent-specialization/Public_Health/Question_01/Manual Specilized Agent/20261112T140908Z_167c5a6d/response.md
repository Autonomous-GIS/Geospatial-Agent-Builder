## DRAFT — blocked pending source verification

I can’t reliably identify the NYC tracts with the highest modeled current-asthma prevalence from the available files.

The local directory contains a 2,231-row CSV with fields named `casthma_crudeprev` and `casthma_crude95ci`, and an 805-polygon file named for Brooklyn. But both are marked **unverified**: neither has documented source, release, or geography vintage. The CDC PLACES validation check rejected the CSV as not identified as CDC PLACES modeled output. The Brooklyn file also does not provide a documented basis for a citywide tract summary. Validation checks reported blocking issues, including entirely missing fields, and did not establish a verified PLACES source or vintage.

**So I’m not reporting tract rankings, prevalence values, or a geographic pattern.** “Current” also cannot be tied to a specific PLACES release from the available metadata. Treating these candidate files as official PLACES estimates would risk a misleading summary.

To proceed, the analysis needs a verified CDC PLACES file and release, a matching NYC census-tract vintage and boundary layer, and confirmation of the intended meaning of “highest” (for example, ranking by point estimate and reporting uncertainty intervals). Once verified, the result should be described as **modeled prevalence**, not observed asthma cases or individual risk. No public-release approval is implied.
