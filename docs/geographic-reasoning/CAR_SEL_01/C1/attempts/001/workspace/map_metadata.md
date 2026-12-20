# Miami-Dade County tract-level estimated median household income map

## Deliverables
- `miami_income_map.png` — report-ready choropleth.
- `mapped_values.csv` — one record per Miami-Dade census tract, with the source estimate and assigned map class. Missing estimate cells are blank, not zero.

## Data and geography
- Attribute input: `acs_fl.csv` (provided). Mapped field: `median_household_income_usd_est`; unit: U.S. dollars per household, following the field name.
- Geometry input: `tracts_fl.gpkg` (provided); tract features filtered with state FIPS `12` and county FIPS `086`.
- Geographic identifier: 11-digit census tract GEOID, preserved as text. The key was checked for duplicates and joined one-to-one. All 707 geometry records matched to an attribute record; the GEOID sets match exactly.
- The supplied CSV is labeled ACS-derived by its filename, but the files do not specify estimate reference period, ACS release/table/line, uncertainty, or boundary vintage. No particular period or margin of error is inferred. The map flags the reference period as not stated.

## Measure, missingness, and classification
- Mapped quantity: the supplied estimated median household income. No rate, adjustment, inflation conversion, or other transformation was made.
- 707 tracts are mapped: 690 have numeric values and 17 have no estimate. Missing values are shown in gray and not interpreted as zero.
- Classification: five equal-count quantile classes calculated among nonmissing Miami-Dade values (n=690). There are [138, 138, 138, 138, 138] tracts in the five ascending classes. County-specific integer-dollar ranges and exact quantile cutoffs:
  1. ≤ $50,318 (cutoff $50,318.8)
  2. $50,319–$65,778 (cutoffs above $50,318.8 through $65,778.6)
  3. $65,779–$80,891 (cutoffs above $65,778.6 through $80,891.6)
  4. $80,892–$105,788 (cutoffs above $80,891.6 through $105,788.0)
  5. > $105,788
- Classes are based on this county's distribution; they are not fixed thresholds for comparisons with other places or years.

## Cartography and validation
- Source geometry CRS is EPSG:4326; display projection is NAD83 / Conus Albers (EPSG:5070). No area calculations were performed.
- The selected 707 source geometries are multipolygons, with no missing or empty geometries and no invalid geometries; no geometry repair was needed.
- The map uses a sequential five-color palette, white tract boundaries, and a distinct neutral fill for missing values. Class ranges, valid counts, missing count, source filenames, and projection are identified on the map.
- Processing used GeoPandas, pandas, NumPy, and Matplotlib with the provided local inputs.

## Interpretation
A choropleth displays tract-level area estimates; it does not show the distribution of income among households within a tract. Class colors emphasize relative rank, not statistical significance. The supplied files provide no uncertainty estimates, so statistical significance cannot be assessed.
