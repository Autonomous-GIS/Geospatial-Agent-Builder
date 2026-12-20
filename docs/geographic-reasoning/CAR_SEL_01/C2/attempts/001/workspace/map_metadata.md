# Miami-Dade County tract income map — metadata

## Deliverables
- `miami_income_map.png` — static choropleth, 220 dpi.
- `mapped_values.csv` — one row per Miami-Dade tract in the boundary file, including tracts without an income estimate.

## Measure and geographic support
- **Mapped variable:** `median_household_income_usd_est`, the supplied estimate of median household income, in USD as encoded in the input. No inflation adjustment or rate calculation was made.
- **Geography:** census tracts in Miami-Dade County, Florida (state FIPS `12`, county FIPS `086`), keyed by 11-character `GEOID`.
- **Reference period:** not documented in the supplied table. No year is asserted.
- **Boundary vintage:** not documented in the supplied GeoPackage. Layer `tracts` is stored in EPSG:4326; display projection is EPSG:3086 (NAD83 / Florida GDL Albers).

## Inputs and provenance
- `acs_fl.csv` (read-only input): statewide table with tract identifiers and estimates including population and median household income. The input does not provide a release/vintage, reference period, margin of error, or source citation. The filename is not treated as proof of a particular ACS release.
- `tracts_fl.gpkg` (read-only input): statewide polygon layer `tracts`; boundary vintage is not documented in its layer metadata.
- These are the only data inputs used. The map depicts the supplied estimates and boundaries, not independently verified current official values.

## Join and validation
- Filtered both inputs to state `12` and county `086`; left one-to-one join on string `GEOID`.
- Table rows: 707; county polygons: 707; matched: 707; unmatched table IDs: 0; polygons without table records: 0. All 707 polygons were preserved.
- All 707 geometries are non-empty, valid MultiPolygons. Source CRS is EPSG:4326. Income values are finite where present.
- Income estimate missing: 17 tracts (gray hatch, not treated as zero); income available: 690. The table has 9 tracts with zero estimated total population; income was mapped as supplied, not normalized by population.
- Input income estimates range from $7,969 to $250,001. Values are unchanged in the CSV. As a value check, tract `12086004602` has the maximum estimate ($250,001; population estimate 4,513), and tract `12086980700` has the minimum ($7,969; population estimate 1,125); both were checked against the source table.

## Classification and visual encoding
- Five **quantile** classes computed from the 690 non-missing Miami-Dade tract estimates. This is for within-county relative ranking, not a set of policy thresholds; comparisons to other maps require common breaks and compatible data/geography.
- Interpolated quantile cut points (USD): $50,318.80, $65,778.60, $80,891.60, $105,788.00. Values supplied are whole-dollar estimates; displayed integer intervals are **≤ $50,318; $50,319–$65,778; $65,779–$80,891; $80,892–$105,788; $105,789–$250,001**.
- Counts: 138 in class 1, 138 in class 2, 138 in class 3, 138 in class 4, 138 in class 5; 138 tracts per class. No repeated value at a break was divided between classes.
- Ordered sequential blue palette; missing estimates have a distinct gray hatch. Shading represents tract-level areal estimates, not a uniform condition within tracts or locations of individual households.

## Interpretation and limitations
- No uncertainty/margin-of-error fields were supplied; precision and statistical significance cannot be assessed. Unknown estimate period and boundary vintage limit temporal and cross-geography comparability.
- Quantile classes show relative ordering only. Apparent pattern depends on tract boundaries and scale; visual area is not population: the largest mapped tract is about 2,458 km², so large rural/low-density polygons have prominent visual area. This map does not locate households, establish causality, or identify statistically significant hotspots.
- The input estimates and boundaries were not independently source-verified (offline analysis; no external evidence was available).

## Reproducibility
- Software: GeoPandas 1.2.0; pandas 2.3.3; NumPy 2.4.6; Matplotlib 3.11.2.
- Filter: `state == '12' and county == '086'`; join: `GEOID`; classification: five `pandas.qcut` quantiles; missing income excluded from breaks and retained as no-data; map projection EPSG:3086.
- CSV fields: `GEOID`, `estimate_name`, state/county/tract, supplied population and income estimates, `class_rank` (1=lowest) and `class_label`. Blank income/class fields denote missing estimates, not zero.
