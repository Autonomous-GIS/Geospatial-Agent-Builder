# Public-health equity brief: modeled adult asthma and social-vulnerability fields

**Bottom line.** In the supplied tract data, the Bronx has the highest average modeled adult current-asthma prevalence and the highest median value in the supplied overall SVI rank field. Brooklyn is intermediate; Queens has a lower average asthma estimate but also contains higher-estimate pockets. These are **descriptive, tract-level patterns**. The extracts do not document data years, geographic vintages, or SVI indicator definitions, so cross-layer comparisons are provisional—not a basis for causal claims or definitive resource rankings.

## Asthma prevalence by borough

The asthma field, `casthma_crudeprev`, is a modeled **crude adult prevalence estimate**, expressed as a percentage. It is not a count of cases. The extract does not state the model release year, reference period, or outcome definition. Means below are unweighted averages of tract estimates, not population-wide borough prevalence.

| Borough | Tracts with estimates | Tract mean (median); range | Adult-population-weighted mean* | Median supplied `RPL_THEMES` | Spearman ρ: asthma vs. `RPL_THEMES`** | Mean asthma estimate in upper vs. lower within-borough SVI quartile |
|---|---:|---:|---:|---:|---:|---:|
| Bronx | 347 | 12.10% (12.1%); 9.2–16.6% | 12.14% | 0.972 | 0.631 (n=343) | 13.03% vs. 10.99% |
| Brooklyn (Kings County) | 776 | 10.60% (10.3%); 7.3–14.9% | 10.63% | 0.765 | 0.381 (n=775) | 11.34% vs. 9.81% |
| Queens | 684 | 9.13% (8.9%); 6.3–14.6% | 8.98% | 0.691 | 0.051 (n=682) | 9.23% vs. 9.07% |

\*Illustrative weighting using the supplied `totalpop18plus` field; denominator compatibility is undocumented, so this is not an official borough aggregate.  
\**Unadjusted, tract-level ecological rank correlations; no significance test or causal interpretation. Upper/lower quartiles are defined separately within each borough.

The map shows higher asthma estimates across many Bronx tracts, with localized high-value areas; higher-estimate pockets in central and eastern Brooklyn; and generally lower estimates in Queens, with localized higher areas. These are visual descriptions, not statistically tested clusters. The supplied 95% intervals are available for all selected asthma records; median interval widths are 2.6 percentage points in the Bronx, 2.2 in Brooklyn, and 1.4 in Queens. Tract rankings and small differences should not be treated as definitive.

## Supplied SVI fields

The SVI file contains `RPL_THEMES` and `RPL_THEME1`–`RPL_THEME4`. Their names and 0–1 values resemble relative-rank fields, but the extract does not document the release, rank reference population, or indicator definitions. The median theme-field values, in order Theme 1 / Theme 2 / Theme 3 / Theme 4, are:

- **Bronx:** 0.911 / 0.904 / 0.964 / 0.947
- **Brooklyn:** 0.704 / 0.530 / 0.771 / 0.833
- **Queens:** 0.683 / 0.505 / 0.873 / 0.686

Within these supplied values, the Bronx has the highest median in all four theme fields. Queens’ Theme 3 rank is high relative to its other theme ranks, illustrating that a composite rank can conceal different indicator profiles. **Do not interpret differences between theme scores as differences in absolute vulnerability** until the definitions and ranking method are verified. If standard CDC SVI coding is intended, the theme labels commonly refer to socioeconomic status; household composition/disability; minority status/language; and housing/transportation—but the supplied extract does not confirm that mapping.

The asthma-to-theme Spearman correlations (Themes 1–4) are approximately **0.57 / 0.53 / 0.60 / 0.38** in the Bronx; **0.33 / 0.24 / 0.52 / 0.14** in Brooklyn; and **0.11 / 0.14 / 0.39 / −0.22** in Queens. These are unadjusted area-level associations on matched tract codes, not individual-level relationships. In particular, the near-zero correlation between asthma and the overall rank in Queens does not establish that social conditions are unrelated to asthma.

The PLACES file also has fields that appear to represent other social-needs indicators—such as isolation, food insecurity, housing insecurity, utility shutoff, transportation, and emotional support—but **all seven corresponding prevalence fields are entirely null** in the supplied CSV. They cannot be assessed geographically from these data.

## What is descriptive, and what remains conditional

- **Supported as descriptions of the supplied files:** tract-level asthma distributions, the visual spatial variation in the map, supplied rank-field distributions, and exploratory correlations calculated on matched tract codes.
- **Cross-layer comparisons are provisional:** all 1,807 asthma records match SVI FIPS codes, but matching codes does not verify common tract boundaries, vintages, or time periods.
- **Coverage differs:** the SVI file contains 361 Bronx, 804 Brooklyn, and 724 Queens tract records. Of these, 14, 28, and 40, respectively, have no asthma estimate. The supplied polygon files contain 361 Bronx, 805 Brooklyn, and 725 Queens polygons, with asthma missing for 14, 29, and 41. Brooklyn and Queens each have one more polygon than the SVI file. Seven asthma-matched tracts lack the overall SVI rank. Missing values and `-999` sentinels were treated as missing, not zero.
- **Not established:** whether differences are comparable across time or boundary vintages; the precise meaning and reference population of each SVI field; or whether prevalence differences are statistically meaningful. The asthma measure is crude and modeled, and the extracts do not establish model-year alignment or population comparability. No case counts are provided, so prevalence should not be read as total asthma burden.

## Equity use and next steps

As a screening description, the supplied pattern supports closer validation and community-informed follow-up in Bronx areas with elevated asthma estimates, in central/eastern Brooklyn pockets, and in localized Queens areas. It does not explain why prevalence differs or justify tract-level resource rankings on its own.

Before making comparative allocation decisions, obtain the PLACES release and outcome documentation, the SVI release and indicator dictionary, and the boundary vintages for all layers. If vintages differ, harmonize geographies using a documented, population-aware crosswalk rather than relying on FIPS matches alone. Obtain populated, defined values for the null PLACES social-needs fields if they are intended to inform the assessment.

**Artifacts:** `Workspace/asthma_svi_bronx_brooklyn_queens.png` (map; both panels use tracts with nonmissing asthma and overall SVI values, with other polygons shown in gray); `Workspace/borough_summary.csv`; `Workspace/skill_task_state.json`.
