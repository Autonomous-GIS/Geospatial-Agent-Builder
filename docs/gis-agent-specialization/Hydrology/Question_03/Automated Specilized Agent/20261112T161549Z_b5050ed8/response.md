## Screening hydrologic characterization

The supplied gauge record covers **August 1–November 30, 2021**: 122 consecutive daily values, with no date gaps. The CSV identifies site **01576500** and contains the `00060_00003` discharge series in cfs. All observations have the supplied qualifier `A`; I have not independently verified the qualifier’s meaning.

| Daily discharge statistic | Value |
|---|---:|
| Mean / median | 632 / 383 cfs (17.9 / 10.8 m³/s) |
| Minimum | 118 cfs |
| Maximum | **13,800 cfs** (about 391 m³/s), September 2 |
| 95th percentile within this record | 1,643 cfs |

### High flows in the record

The series shows several sharp, short-lived rises rather than a sustained high-flow period. The largest pulse climbed from **317 cfs on August 31** to **3,170 on September 1** and **13,800 on September 2**, then dropped to **1,850 on September 3**. Flow continued to recede, reaching 685 cfs on September 8, before rising again to 2,050 on September 9. Further pulses reached 1,660 cfs on September 23 and 2,120 cfs on October 30. September accounted for about **51% of the period’s integrated daily-mean flow**.

The early-September timing is consistent with the major regional rainfall associated with the remnants of Hurricane Ida, but rainfall observations were not supplied, so that is **plausible context, not an attribution demonstrated by this analysis**. The September 2 figure is a daily mean—not an instantaneous crest. The record has no flood-stage threshold, and the flow magnitudes alone do not classify flooding. Counts above 1,000, 2,000, or 5,000 cfs can describe this short record, but those cutoffs are not flood thresholds.

### Regional setting and limits of the hydrologic units

The supplied station point is inside **HUC-8 02050306, Lower Susquehanna** (reported area 6,439.24 km²), and **HUC-12 020503061107, Lower Conestoga River** (142.66 km²). These are useful regional and local spatial references. The HUC layer’s `tohuc` attributes also give unit-level drainage context, but they are not a gauge-specific record of contributing flow.

In particular, **the gauge’s location inside a HUC-12 does not establish that the station drains exactly that polygon’s area**. The polygons are reference units, not a delineated station basin; a gauge’s discharge integrates flow from its upstream drainage area. The supplied data do not show what fraction of each HUC-12 reaches the gauge, nor allocate the observed high-flow pulses among units. The HUC areas therefore should not be summed or used to calculate runoff at the gauge without a verified upstream-basin boundary and appropriate hydrologic inputs.

A supplied 10 m DEM covers the outlet, but I did not treat it as a basin delineation: no conditioned and routed catchment independently checked against hydrography was produced. Accordingly, this is a screening characterization of the observed discharge and mapped setting—not a long-term flow-regime or flood-frequency assessment, or a quantitative explanation of runoff contributions by HUC.

**Generated files:** `Workspace/conestoga_screening_hydrograph.png` and `Workspace/conestoga_screening_summary.csv`.
