# Decision note: Pima County tract poverty map

## Measure and mapping decision
The mapped measure is `below_poverty_est / poverty_universe_est × 100` for each census tract. The map uses the **unrounded ratio** and the requested fixed, lower-inclusive classes: below 10%; 10–under 20%; 20–under 30%; and 30% or higher. This avoids introducing a display-rounding artifact into threshold assignment. CRS for display is NAD83 / UTM zone 12N (EPSG:26912); no area calculations were performed.

The supplied files identify the data as ACS estimates but do not specify an ACS release/period or boundary vintage. No vintage is inferred. Tract GEOIDs were joined one-to-one; all 270 Pima tract keys matched uniquely. The denominator is the poverty universe, not total population. 6 tracts have a zero poverty-universe estimate and are shown as no data, not 0%.

## Whole-percent rounding sensitivity
For the audit, rates were rounded to the nearest whole percentage point (half up), then assigned to the same thresholds. Rounding changed class assignment for **10 of 264 classifiable tracts (3.8%)**. All shifts were upward across either the 10% or 20% boundary; no changes occurred at 30%:

- 04019004075: 9.76% → 10% (Below 10% → 10–<20%).
- 04019004077: 9.87% → 10% (Below 10% → 10–<20%).
- 04019004055: 9.93% → 10% (Below 10% → 10–<20%).
- 04019003304: 19.51% → 20% (10–<20% → 20–<30%).
- 04019002508: 19.54% → 20% (10–<20% → 20–<30%).
- 04019004037: 19.62% → 20% (10–<20% → 20–<30%).
- 04019002100: 19.62% → 20% (10–<20% → 20–<30%).
- 04019940900: 19.69% → 20% (10–<20% → 20–<30%).
- 04019004630: 19.73% → 20% (10–<20% → 20–<30%).
- 04019001100: 19.85% → 20% (10–<20% → 20–<30%).

Therefore, rounded rates are unsuitable for determining these threshold classes. `map_data.csv` contains both rates/classes and a per-tract change flag. These are tract-level estimates, not individual-level poverty classifications; ACS estimates also carry sampling uncertainty not represented by this map.
