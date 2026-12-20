## Result: **the strength of evidence is undetermined**

The available data are neighborhood-level polygon datasets for Brooklyn and Queens, with an `age65_share_pct` field. They contain 69 and 82 neighborhoods, respectively. The share field is missing for 15 Brooklyn and 22 Queens neighborhoods, leaving 54 and 60 non-null values. Geometry validation passed for both datasets, but provenance, licensing, date, and positional accuracy were not independently verified.

I could not calculate the spatial statistic needed to assess whether older-resident shares cluster. A global Moran’s I test using queen-contiguity weights and 999 permutations was blocked because the share field is incomplete. The datasets were reprojected to EPSG:26918, a meter-based CRS, but that did not resolve the missing values.

So this is **not evidence that no geographic pattern exists**; it is insufficient evidence to judge whether one exists or how strong it is. No statistical significance or effect size can be reported.

A defensible next step is to establish why those shares are missing, then test the complete, documented neighborhood data. Global Moran’s I would assess overall spatial similarity; it would not by itself identify specific high-share clusters. Any cluster-focused follow-up would need a suitable local-statistics method and attention to multiple testing. Results would also apply only to these neighborhood units and this data vintage—not necessarily other scales, dates, or all of New York City.
