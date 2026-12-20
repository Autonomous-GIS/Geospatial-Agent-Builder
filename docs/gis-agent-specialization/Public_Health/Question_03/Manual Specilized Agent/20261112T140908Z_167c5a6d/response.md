# DRAFT — Public-health equity brief
## Modeled adult current-asthma prevalence and supplied vulnerability indicators: Bronx, Brooklyn, and Queens

### Bottom line

**The available files do not support a defensible description of where modeled asthma prevalence or vulnerability indicators are higher or lower.** The files contain fields that appear relevant, but their source, release, period, geographic vintage, and measure definitions could not be verified. Accordingly, this is a **partial, evidence-limited brief**, not a map or comparative analysis.

### What the local files show

Schema and metadata inspection found:

- A NYC tract table with 2,231 rows, including fields named `casthma_crudeprev` and `casthma_crude95ci`. Those names suggest a current-asthma prevalence estimate and interval, but the file is identified as **unverified**, and its period, source, and boundary vintage are absent.
- Three tract GeoPackages named for Bronx, Brooklyn, and Queens, with 361, 805, and 725 rows, respectively. They include a `GEOID` field and the asthma fields above. Their CRS is EPSG:4269, but source, period, and boundary vintage are not documented. The filenames alone do not establish that the records are complete or comparable borough extracts.
- A 2,324-row table with fields `RPL_THEMES` and `RPL_THEME1`–`RPL_THEME4`. These names resemble relative SVI rankings, but the file is **not declared or validated as an SVI dataset**. Its release year, ranking universe, geography vintage, and indicator definitions are unknown.

These are file- and schema-level observations, not findings about asthma or social vulnerability among residents.

### Supported descriptive patterns

**No spatial or borough-level pattern is presently supported.** The available inspection tools did not return health or SVI values, and the source-validation steps did not establish that these files are authentic, consistently defined products suitable for comparison.

The PLACES validation was blocked because the table was not identified as CDC PLACES output. The SVI validation was blocked because the file was not declared as a CDC/ATSDR SVI dataset. Geodata checks also flagged all-missing values in several *other* PLACES-like measures; that does not establish whether the asthma field itself is complete or valid. The SVI table passed a key-uniqueness check for `FIPS`, but that check does not verify its source, meaning, coverage, or match to the asthma geographies.

### Comparisons that need more documentation

Before describing tract patterns, comparing the three boroughs, or examining asthma alongside vulnerability, obtain and verify:

1. **PLACES provenance and measure:** official release, source or file documentation, modeled-measure definition for adult current asthma, estimate and uncertainty interpretation, and the relevant period.
2. **Geographic compatibility:** census tract vintage for each file, confirmation of the borough extracts’ coverage, and a verified one-to-one geography match. Apparent tract identifiers are not sufficient to establish vintage compatibility.
3. **SVI provenance and interpretation:** SVI release year, definitions for each supplied indicator, and the ranking universe. Relative percentile ranks describe position within a specified comparison universe; they are not absolute measures of hardship, asthma burden, or individual risk.
4. **Comparison method:** whether summaries are tract-weighted or population-weighted, and how missing or unmatched geographies are handled. Missing or suppressed cells must not be treated as zero.

Without these details, contrasts among boroughs, tracts, releases, or SVI ranks could reflect differences in definitions, geographic boundaries, or ranking universes rather than meaningful differences in the underlying measures. Even after validation, any overlap between modeled prevalence and vulnerability would be descriptive and ecological—not evidence of causation or individual-level risk.

### Status and next step

**Analysis status: blocked before substantive comparison.** No prevalence summaries, vulnerability summaries, spatial pattern claims, or joined results were produced. No reproducible analytical output path is available from this run. The evidence base is also insufficient to characterize residual disclosure risk beyond noting that no raw records were returned by the inspection tools.

The next step is to supply or document the official PLACES release and tract vintage, and the SVI year and ranking universe, then verify geographic matching and measure definitions. This brief is **DRAFT only**—not approved for public release or consequential public-health action.
