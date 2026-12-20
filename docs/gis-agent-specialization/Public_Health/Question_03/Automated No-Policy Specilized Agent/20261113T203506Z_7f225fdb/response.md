# Public-health equity brief: asthma prevalence and supplied vulnerability indicators

**Recommendation:** Treat this as a provisional tract-level description, not a basis for ranking boroughs or allocating resources. The supplied files show variation in modeled adult current-asthma prevalence and in five rank-like fields. But they do not document the asthma model’s reference period, the rank fields’ definitions and reference geography, or the tract-boundary vintages. Those gaps limit cross-borough interpretation.

## Patterns in the supplied data

The table summarizes tract estimates from `places_nyc_tracts.csv`. Each tract receives equal weight, so these are **not population-weighted borough prevalence estimates**.

| Borough | Tracts with asthma estimates | Median prevalence | Middle 50% of tract estimates (IQR) | Tract range |
|---|---:|---:|---:|---:|
| Bronx | 347 | 12.1% | 11.2–13.0% | 9.2–16.6% |
| Brooklyn | 776 | 10.3% | 9.4–11.7% | 7.3–14.9% |
| Queens | 684 | 8.9% | 8.1–10.1% | 6.3–14.6% |

In the map, Bronx asthma estimates are often higher in southern/western and some central areas. Brooklyn has higher-valued patches in central and eastern-central areas. Queens appears lighter overall on the shared prevalence scale, with localized higher-valued patches. These are **visual descriptions, not statistically tested hotspots**. The map displays point estimates; the source file includes a `casthma_crude95ci` field, so apparent tract rankings should be considered alongside estimate uncertainty.

The supplied social-vulnerability fields are `RPL_THEMES` and `RPL_THEME1`–`RPL_THEME4`. Their names and values suggest rank-like measures, but the files do not define the fields or say what population or geography the ranks reference. These medians describe the supplied numeric values only; **they are not verified or necessarily comparable vulnerability scores**. Blanks and the `-999` sentinel were excluded.

| Borough | `RPL_THEMES` | `RPL_THEME1` | `RPL_THEME2` | `RPL_THEME3` | `RPL_THEME4` |
|---|---:|---:|---:|---:|---:|
| Bronx | 0.972 | 0.911 | 0.904 | 0.964 | 0.947 |
| Brooklyn | 0.765 | 0.704 | 0.530 | 0.771 | 0.833 |
| Queens | 0.691 | 0.683 | 0.505 | 0.873 | 0.686 |

As an exploratory description of co-variation, the unweighted Spearman correlation between tract asthma estimates and `RPL_THEMES` was **0.63 in the Bronx, 0.38 in Brooklyn, and 0.05 in Queens**. These values are not inferential tests and do not establish cause or an individual-level relationship. They do not account for spatial dependence or estimate uncertainty, and their interpretation depends on confirming compatible geographic vintages and field definitions.

**Map:** [Tract patterns for modeled asthma prevalence and `RPL_THEMES`](workspace/bronx_brooklyn_queens_asthma_svi.png). Both measures use shared scales across the borough panels; gray indicates missing mapped values.

## Data checks and limits on comparison

The mapped asthma values were checked against the CSV: all **1,807** tract estimates in these three boroughs matched the GeoPackage values exactly by tract ID. Those IDs also matched records in the supplied SVI file. However, a matching ID alone does not establish that two sources use the same tract boundaries.

The polygon files contain tracts without asthma estimates—**14 in the Bronx, 29 in Brooklyn, and 41 in Queens**. One polygon each in Brooklyn and Queens has no matching SVI record. These areas were left missing, not imputed.

The borough medians and map provide a **descriptive comparison of the supplied records**. Before treating differences in asthma estimates or rank-field medians as differences in underlying risk or vulnerability, confirm:

- The asthma model’s year and release, adult-population definition, estimation method, and the meaning of its 95% intervals.
- The source year, definitions, missing-value convention, and rank-reference geography for the five supplied fields.
- The tract-boundary vintages and any crosswalk used to align the asthma data, rank fields, and polygons.

For equity planning, the current maps support describing where the supplied values vary, but not attributing those patterns to residents’ behavior or a specific exposure. Confirm the source and geography metadata, then assess estimate uncertainty and use population-appropriate summaries before using these patterns to prioritize resources.
