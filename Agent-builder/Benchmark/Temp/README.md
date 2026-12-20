# GIS Agent Benchmark — Dataset Downloader

## Corrected ACS age-65+ neighborhood map inputs (critical validation)

**First live Cartography run was appropriately blocked:** the prior
`nta_population_brooklyn.gpkg` had invalid percentages (including >100%)
and fractional population denominators. Earlier 50/50 file verification
did **not** establish scientific validity. Discard the prior generated
age-65+ map inputs and any conclusions based on them.

The revised `finish_50_benchmark.py` now:

- Recalculates every age-65+ count from the twelve **original 2020–2024
  ACS B01001** age-bin estimates, not from potentially stale derived fields.
- Checks that source numerator <= source total and fails closed when
  inconsistent positive-population tract records exceed the audit threshold.
- Assigns each 2024 TIGER census tract exactly once to its highest-overlap
  2020 NTA, as NTAs are defined as tract aggregations. This replaces
  fractional uniform-area population allocation; it's still an approximate
  vintage crosswalk, not officially published NTA ACS statistics.
- Suppresses shares for NTAs without at least 100 estimated residents,
  retains missing values, and enforces `0 <= age65_share_pct <= 100`.
- Writes a local provenance sidecar `.gpkg.metadata.json` containing
  verified source links, custodians, reference times, usage terms and
  important caveats. Copies it into each original-agent input package.
- Rejects a package at verification if its age-65+ percentage/counts are
  invalid or if the source metadata sidecar is missing. Fails the full
  build if ACS demographics fail; it cannot silently repackage stale outputs.

After pulling, rebuild and inspect this new fixture **before** rerunning
Cartography; all 50 input packages are reassembled from the current source.

```bash
git pull origin main
python 'Agent-builder/Benchmark/finish_50_benchmark.py' self-test
python 'Agent-builder/Benchmark/finish_50_benchmark.py' build --force \
  --questions 'Agent-builder/Benchmark/data/bench50/private/questions.json'
python 'Agent-builder/Benchmark/finish_50_benchmark.py' verify
```

Review `Agent-builder/Benchmark/data/bench50/private/acs_nta_source_integrity.json`
and `demographic_geography.json`. If ACS source integrity fails,
**do not bypass the guard or run the cartography agent**; inspect source
2024 ACS tract values and NTA geometry/tract vintage instead.

Sources: https://api.census.gov/data/2024/acs/acs5,
https://data.cityofnewyork.us/d/9nt8-h7nd,
https://data.cityofnewyork.us/stories/s/Terms-of-Use/k9k7-3cje.

---

## Fast-track 50-question benchmark (November 2026; CURRENT DEFAULT)

To finish the 50 benchmark input packages without waiting for the NYC PLUTO/DTM
condominium reconciliation or inaccessible Landsat/NLCD imagery, the current
`finish_50_benchmark.py` **revises the five URB and five ENV questions**.
These ten questions still evaluate the original, unchanged Urban Planning
and Environmental Science manual agents, across the five reasoning types.
**Do not silently use the former housing-capacity/vegetation-change prompts.**

- **URB (5):** Bronx neighborhood-level *hypothetical 12,000-unit housing
  allocation*, compared under population-proportional versus equal-per-NTA
  assumptions. Sources: prepared Bronx NTA demographics and school locations.
  Both scenarios allocate the SAME borough total. These are NOT parcel-level
  development capacity, zoning entitlement, construction forecast, or actual
  school capacity. A deliberately overstated draft supports the diagnostic.
- **ENV (5):** 2024 PA/NJ/NY EPA PM2.5 station observations. Source records
  are divided into training sites and genuinely measured withheld sites;
  reproducible IDW surfaces (four versus eight neighbors, power two) are
  generated in EPSG:5070 and limited to the training convex hull. A controlled
  biased candidate supports diagnosis. Held-out site validation is not
  spatial-block cross-validation, and interpolation is not an observation.
- **DIS (4 event-footprint tasks):** use the exact USGS Ida Conestoga event
  extent; drop empty features, repair invalid polygonal components with
  Shapely `make_valid`, and write `bench50/derived/ida_flood_geometry_audit.csv`.
  Original USGS archives are unchanged. Review repair area changes and exclusions.
  The fifth DIS task uses already acquired regulatory FEMA D02 data and must
  not imply that a current hazard polygon is observed Ida flooding.

**The legacy parcel-join and Landsat/NLCD functions remain in the code for a
future extended benchmark but are NOT dependencies of these 50 updated prompts.**
An older private question file must be replaced with the revised private
50-question JSON provided separately; do not commit it to GitHub.

Run in Codespaces from repo root (no new downloads or agents required):

```bash
git pull origin main
python 'Agent-builder/Benchmark/finish_50_benchmark.py' self-test
python 'Agent-builder/Benchmark/finish_50_benchmark.py' build --force
python 'Agent-builder/Benchmark/finish_50_benchmark.py' verify
python 'Agent-builder/Benchmark/finish_50_benchmark.py' manual-preflight
```

To include the revised question text in each package, privately place
`manual_gis_50_questions_final_fasttrack_private.json` at
`Agent-builder/Benchmark/data/bench50/private/questions.json`, then execute:

```bash
python 'Agent-builder/Benchmark/finish_50_benchmark.py' build --force \
  --questions 'Agent-builder/Benchmark/data/bench50/private/questions.json'
```

For later manual agent execution, use `print-run --task TASK_ID --model AVAILABLE_MODEL_ID --questions PATH` (or set `OPENAI_MODEL`). It only prints a command; it never calls the LLM.

All outputs remain **unreviewed candidates**. A 50/50 structural verification
does not certify geographic inference, source suitability, independent gold
answers, or the executable performance of the ten original manual agents.

---


A **single Python script** to acquire candidate public data for the **10 specialties / 50 questions** benchmark. It reuses source datasets across agents and records file checksums and provenance. **No data are committed to GitHub.** Python 3.11+ and the standard library are sufficient.

> **Important:** These are raw **candidate sources**, **not** 50 completed, analysis-ready input packages. Download success does not establish geographic validity, matched vintages, a reference answer, or a ready benchmark.

## Run in GitHub Codespaces

Open the `Autonomous-GIS/Agent-Maker` repository in Codespaces. In its terminal, from the **repository root**:

```bash
python 'Agent-builder/Benchmark/download_datasets.py' self-test
python 'Agent-builder/Benchmark/download_datasets.py' list
python 'Agent-builder/Benchmark/download_datasets.py' fetch --all
python 'Agent-builder/Benchmark/download_datasets.py' verify
python 'Agent-builder/Benchmark/download_datasets.py' status
```

The script stores inputs under `Agent-builder/Benchmark/data/` (ignored by Git), with:

```text
data/
  manifest.json        # URL, source/publisher, timestamp, size, SHA-256, file checks
  raw/N01/...          # original or selectively queried source data
  raw/M01/...
  discovery/H01.json   # selected catalog candidates; NOT an acquired DEM
```

If your connection is unreliable, rerun `fetch`: already completed, checksum-matching files are reused. A file with the same name but a different checksum is **never overwritten**.

To download only one specialty or source:

```bash
python 'Agent-builder/Benchmark/download_datasets.py' fetch --pack PHL
python 'Agent-builder/Benchmark/download_datasets.py' fetch --pack CART --pack SPA
python 'Agent-builder/Benchmark/download_datasets.py' fetch --source M01
```

To permit potentially large Brooklyn/Bronx PLUTO and tax-lot extracts (may consume substantial Codespaces disk/memory):

```bash
python 'Agent-builder/Benchmark/download_datasets.py' fetch --source N05 --allow-large --max-mb 500
python 'Agent-builder/Benchmark/download_datasets.py' fetch --source N06 --allow-large --max-mb 800
```

`--max-mb` limits **each final file**, not the combined download. By default, large extracts are skipped; remote scene/DEM/flood **catalog discovery** runs without the flag but does **not** download its raster/vector assets.

The Census Data API **requires an API key** for F02 and F03. Obtain one from the [Census API key signup](https://api.census.gov/data/key_signup.html), then set it in your Codespaces terminal (or use a Codespaces secret):

```bash
export CENSUS_API_KEY="YOUR_ACTUAL_KEY"
```

Never paste the key into the script or a committed file. The downloader strips it from stored source URLs.

## Source coverage

| Acquisition | Sources | What happens |
|---|---|---|
| Direct public downloads | N01, N02, N04, F01, M01, H03, L01 | Downloads GeoJSON/CSV/ZIP/RDB using published public endpoints |
| Public API queries | N03, N05, N06, F02, F03, P01 | Queries ArcGIS, Socrata or Census for bounded/selected records; large parcels need `--allow-large` |
| Candidate discovery **only** | H01, E01, D01 | Lists possible 3DEP tiles, 2020/2024 Landsat scenes, or USGS flood attachments for human selection |
| Human-controlled acquisition | O01, H02, H04, E02, P02, D02 | Prints official portal and required selection; **no invented download URL**, no false success |

The 10 pack identifiers are `CART`, `DPM`, `SPA`, `MOD`, `WEB`, `URB`, `HYD`, `ENV`, `PHL`, and `DIS`. `list` shows all 22 source identifiers and their assigned packs.

For manually acquired files, download the specific geography/vintage yourself, then register the unchanged file:

```bash
python 'Agent-builder/Benchmark/download_datasets.py' import \
  --source P02 \
  --file /workspaces/Agent-Maker/my-downloads/svi_2022_ny_tract.csv \
  --version 'CDC/ATSDR 2022 tract, NY ranking; original download URL and acquisition date: ...'
```

Replace the file path and provenance note with your **actual** download; the example path is not a supplied file. The importer validates basic structure and stores a checksum. The source is still `imported_unreviewed` until scientifically checked.

## Essential checks before using any dataset in the 50-question experiment

1. Check CRS, geometry, shape/rows, coverage, geographic identifiers, missingness, duplicate entities, and the actual measurement time/vintage. A successful ZIP CRC or GeoJSON parse alone is insufficient.
2. Align 2024 ACS **tract** data with 2020 NTA boundaries using a defensible crosswalk or independently constructed geography. Never treat tract values as NTA values without reconciliation.
3. Do not automatically join DOF tax-lot polygons to PLUTO or combine different monthly releases without checking condominium/base-lot identities and dates.
4. Distinguish CDC PLACES **modeled prevalence** from observed cases; preserve the CDC SVI ranking universe.
5. For Hydrology/Disaster/Environment, verify that downloaded DEM/imagery/flood extent really covers the intended study area and event; source-catalog discoveries are **not** downloadable benchmark data.
6. Create any scenario tables, comparison layers, diagnostics, independent numerical reference calculations, and input-package metadata **after** these raw sources are accepted. Preserve the evaluation questions and reference answers away from the Agent Builder during construction.
7. Review each publisher's licensing/reuse conditions independently before redistributing a local data pack. NYC portal rows may list licensing as unspecified.

**No network-dependent tests were executed by the authoring environment.** `self-test` uses local fixtures. Errors from a live provider remain visible, and a failed or skipped source is never marked benchmark-ready.

## GIS data preflight (after download verification)

Run the separate offline validator from the repository root. It **does not**
download files, change source data, create gold answers, or declare the data
scientifically accepted. Install the GIS inspection dependencies in Codespaces:

```bash
python -m pip install pandas geopandas pyogrio shapely pyproj rasterio
python 'Agent-builder/Benchmark/validate_datasets.py' self-test
python 'Agent-builder/Benchmark/validate_datasets.py'
```

Or screen only a small selection when first diagnosing source problems:

```bash
python 'Agent-builder/Benchmark/validate_datasets.py' --source N01 --source F02
```

Output reports are kept in the ignored local `Benchmark/data/` folder:
`validation_report.md` (review findings and pack gaps) and
`validation_report.json` (inspectable file and schema metadata). The validator
rechecks manifest checksums, examines vector schemas/CRS/extent/geometry,
checks selected tabular identifiers, counts candidate PM2.5 monitoring sites,
and reports source-specific geographic/temporal concerns. Large spatial layers
are **sampled** (up to 25,000 features), and tabular data generally up to
50,000 rows; sampling does **not** prove whole-dataset validity. It never marks
anything benchmark-ready; geographic relationships, eligibility, rights, and
reference tasks need separate verification.

## Prepare the available data into candidate GIS inputs

Once `download_datasets.py verify` and `validate_datasets.py` have completed,
run the **non-destructive** input preparer. It uses only downloaded local files,
so no new API key or network connection is required:

```bash
python 'Agent-builder/Benchmark/prepare_inputs.py' self-test
python 'Agent-builder/Benchmark/prepare_inputs.py' prepare
```

This prepares documented **candidate** layers and tables from N01, N02, N03,
N04, F01, F02, F03, M01, H03, P01, and L01. Work includes:

- Repairing invalid NYC Parks geometries **in a separate copy** and writing a
  per-feature repair/area-change audit. The script does not determine whether
  individual park properties are publicly accessible or represent unique parks.
- Separating NYC neighborhood polygons, school points, and facilities into
  Brooklyn, Queens, and/or Bronx study-area inputs.
- Joining ACS demographic attributes to matching **tracts** (not NTAs), with
  65+ counts/shares and the original ACS estimates/MOEs retained. No assumed
  tract-to-NTA population allocation is performed.
- Preparing CDC PLACES modeled health indicator layers by tract; these are **not**
  observed case counts, and geography/join differences remain reportable.
- Extracting candidate EPA PM2.5 monitor records without claiming each row is
  an independent/eligible 2024 annual observation.
- Preparing Lancaster 2020 tract population, historical 2020–21 NCES school
  locations, and the 2021 Conestoga **daily mean** discharge table.

Output files are created only under the ignored directory
`Agent-builder/Benchmark/data/prepared/`. The original source data and source
manifest are not overwritten. The script prints completion/failure of each
step and produces:

- `data/prepared/preparation_report.md` — readable inventory, counts and
  outstanding work.
- `data/prepared/preparation_report.json` — output checksums, source checksums,
  data provenance and per-step errors.
- GeoPackages and CSVs for the successfully prepared inputs, including
  `parks_geometry_repair_audit.csv`.

If one step fails, other independent preparation steps still run; inspect the
report rather than assuming all datasets were prepared. Re-running overwrites
**only regenerated prepared outputs**; it never replaces raw downloads.

**These outputs are not yet the 50 final question packages.** Missing parcels,
terrain, hydrography, satellite imagery, land cover, social vulnerability,
and historical flood-extent sources must still be acquired, and the diagnostic
comparison fixtures and independent reference results must be created and
scientifically reviewed. The same frozen input package must be provided to
both agents in each comparison. Agent Builder requests should remain short,
e.g. `Build a GIS agent specializing in Spatial Analysis.`

For the existing large Bronx/Brooklyn parcel-source queries (N05 and N06),
allow large downloads explicitly if Codespaces disk quota permits:

```bash
python 'Agent-builder/Benchmark/download_datasets.py' fetch --source N05 --source N06 --allow-large --max-mb 500
```

This *attempts* the two source acquisitions; success is only established by
its result and subsequent verification. Downloading parcels does not establish
version-consistent parcel-to-geometry joins or planning-scenario suitability.

## Finish the 50 task input packages for the ten **existing manual** agents

**Do not run the Agent Builder.** The two scripts below prepare missing public
sources and deterministic diagnostic fixtures for the **original** ten Python
agents in `Specialized Agents/GIS Core Agents/` and
`Specialized Agents/GIS Application Agents/` (five tasks per agent). Neither
script creates a specialist or makes any OpenAI API calls.

The original 50-question staging report had 10 candidate input packages and 40
blocked tasks. The new scripts attempt to close those gaps using the already
prepared NYC/PA source files and additional, bounded external downloads.

### 1. Install the preparation/inspection dependencies

Run from the repository root in Codespaces:

```bash
python -m pip install pandas numpy geopandas pyogrio shapely pyproj rasterio scipy matplotlib
python 'Agent-builder/Benchmark/acquire_remaining_data.py' self-test
python 'Agent-builder/Benchmark/finish_50_benchmark.py' self-test
```

### 2. Acquire the missing **real** inputs

The script performs **bounded** acquisitions; it is not guaranteed that every
external service allows automatic download. It records each failure and never
substitutes a different geographic product or fabricates an observed event.

```bash
# Public health (SVI) and the USGS hydrology/flood-reference layers
python 'Agent-builder/Benchmark/acquire_remaining_data.py' fetch \
  --source P02 --source H01 --source H02 --source D02

# Bronx PLUTO and tax-lot polygons: large; only the Bronx subsets are requested
python 'Agent-builder/Benchmark/acquire_remaining_data.py' fetch \
  --source N05 --source N06

# Harrisburg: Landsat scene-band acquisition; E02 reports manual MRLC download
python 'Agent-builder/Benchmark/acquire_remaining_data.py' fetch \
  --source E01 --source E02

# USGS Hurricane Ida **2021 event-specific** Conestoga/Lancaster flood extent
python 'Agent-builder/Benchmark/acquire_remaining_data.py' fetch --source D01

python 'Agent-builder/Benchmark/acquire_remaining_data.py' verify
```

Sources are tracked under the ignored local
`data/additional/acquisition.json`. **Acquisition corrections (November 2026):**

- **N05/N06**: automatically resume or recover a Bronx parcel file left behind
  by the former `KeyError: 'files'` bug, but only after checking structure,
  provider row count, and SHA-256. If the existing file is inconsistent,
  the script refuses to adopt it. Brooklyn parcels are not requested for these
  Bronx planning scenarios.
- **P02**: query the original CDC 2022 U.S.-national SVI tract FeatureServer
  for New York State. `RPL_THEMES` is a **national**, not New York-state,
  percentile ranking; preserve that interpretation when preparing questions.
  The old state CSV URL returned 404.
- **D02**: use PASDA's Pennsylvania FEMA NFHL **2026 effective layer** instead
  of the failing FEMA endpoint. This is a current regulatory hazard layer,
  **not a historical September 2021 effective-map snapshot**, and never the
  observed Ida flood footprint. The historical question still requires
  scientific/wording review.
- **E01**: retrieve the same USGS Landsat Collection 2 Level-2 scenes through
  the Planetary Computer STAC mirror and temporary signed Azure URLs, keeping
  real red, NIR and `QA_PIXEL` bands and matching USGS product IDs. Never
  record temporary SAS tokens or signed asset URLs. Download success depends
  on service/network availability; QA and cloud screening still apply.
- **E02**: direct access to the former Stanford-hosted COG failed (403).
  The official MRLC viewer delivers AOI-clipped **Annual NLCD** GeoTIFFs.
  Select **land cover**, 2020 and 2024, same Harrisburg bounding box,
  same Collection 1 release, and import each file explicitly. This
  source is correctly marked `manual_required` until both are registered.
- **D01**: USGS data release files may have generic names; the script now
  inspects candidate archives for an unambiguous Lancaster/Conestoga 2021
  Ida extent. If no unique match is found, use the DOI release to choose
  the correct event extent and import it (do not substitute FEMA hazard data).

**Official portals for remaining manual sources:**
[MRLC NLCD Viewer](https://www.mrlc.gov/viewer/),
[USGS Ida event-specific release](https://doi.org/10.5066/P14NXKVR),
[CDC SVI documentation](https://atsdr.cdc.gov/place-health/php/svi/svi-data-documentation-download.html).

`H01` can use bounded USGS 3DEP ImageServer elevation exports as a fallback
(target resolution 10 m); source version and vertical datum require review.
`H04` soils and `O01` roads are conditional; not every question requires them.

If a provider fails, use the official producer portal and import the verified
correct file under the exact required name. Example, **not** an existing file:

```bash
python 'Agent-builder/Benchmark/acquire_remaining_data.py' import \
  --source P02 --file /path/to/real_svi_2022_new_york.csv \
  --name P02_svi_2022_new_york.csv \
  --url 'https://atsdr.cdc.gov/place-health/php/svi/svi-data-documentation-download.html'
```

The importer refuses unknown formats and destructive overwrites. It does not
certify source vintage, licensing, geographic coverage or independent truth.

**For E02, register both real MRLC GeoTIFFs separately with exact filenames:**

```bash
python 'Agent-builder/Benchmark/acquire_remaining_data.py' import \
  --source E02 --file /path/to/actual_2020_mrlc_clip.tif \
  --name E02_NLCD_2020_harrisburg.tif \
  --url 'https://www.mrlc.gov/viewer/'
python 'Agent-builder/Benchmark/acquire_remaining_data.py' import \
  --source E02 --file /path/to/actual_2024_mrlc_clip.tif \
  --name E02_NLCD_2024_harrisburg.tif \
  --url 'https://www.mrlc.gov/viewer/'
```

Those paths are examples, not existing files. Verify both tiles cover Harrisburg
and match temporal product, CRS, and 30-m pixel resolution. A service failure
or an unmatched collection is *not* grounds for generating fake land cover.
For Landsat, the selected input rasters must be named
`E01_<year>_<scene>_<SR_B4|SR_B5|QA_PIXEL>.tif` with years 2020/2024
and scene numbers 1/2, **and must contain the actual red, near-infrared and
pixel-QA bands**, irrespective of STAC's semantic asset key names. For
Environmental Science validation, `additional/independent_habitat_reference.gpkg`
is still required from genuinely independently labeled reference sites; it
cannot be derived from the classification being evaluated.

### Final 15-question acquisition and fixture repairs (November 2026)

The real-data verification reported **35/50 packages**; only Urban Planning, Environmental Science, and Disaster Management remain missing. This update repairs specific data-handling failures without creating or changing agents:

- **Urban Planning (N05/N06 already downloaded):** `finish_50_benchmark.py` audits duplicate Bronx BBLs. Multiple geometric parts for one BBL are dissolved; conflicting PLUTO attribute rows are excluded and recorded in `data/bench50/derived/bronx_parcel_bbl_audit.csv`. If unique-tax-lot join coverage falls below 85%, preparation blocks for researcher review instead of silently selecting an arbitrary record.
- **Disaster Management (D01 already downloaded):** The fixture builder uses exactly `2021_Conestoga_River_Lancaster_Flood_Extent.shp` from the USGS archive member recorded in `additional/acquisition.json`, with checksum and Lancaster geographic checks. Other flood-related polygons are not substituted.
- **D02 FEMA/PASDA:** Smaller feature batches and bounded recursive splitting reduce oversized service responses without simplifying regulatory boundaries. Large single features or a provider outage may still require manual selection. This current FEMA layer is not a historical 2021 effective map.
- **E01 Landsat:** USGS Collection 2 Level-2 scene IDs include a processing date, which Planetary Computer item IDs omit. The downloader now normalizes the item ID before requesting signed reflectance and QA assets; original IDs remain in source provenance.
- **E02 Annual NLCD:** Download *Land Cover* for 2020 and 2024 from the [official MRLC Viewer](https://www.mrlc.gov/viewer/) under the same collection/version, clipped to the same Harrisburg area, then import both GeoTIFFs with the commands below. The former Stanford-hosted GeoTIFF endpoint returned 403. MRLC may deliver the clipped raster through email.
- **ENV_VAL:** Independent, correctly dated reference labels are still required. Do not treat NLCD pixels as independent ground truth for evaluating their own classification.

**Retry without redownloading already acquired N05/N06/D01/H01/H02/P02:**

```bash
git pull origin main
python 'Agent-builder/Benchmark/acquire_remaining_data.py' self-test
python 'Agent-builder/Benchmark/finish_50_benchmark.py' self-test
python 'Agent-builder/Benchmark/acquire_remaining_data.py' fetch --source D02 --source E01
python 'Agent-builder/Benchmark/finish_50_benchmark.py' build --force
python 'Agent-builder/Benchmark/finish_50_benchmark.py' verify
```

Inspect `data/bench50/completion_report.md` and, if Urban Planning remains blocked, `data/bench50/derived/bronx_parcel_bbl_audit.csv`. After importing both E02 rasters and suitable reference labels, rerun `build --force`. Existing user-edited packages remain protected.

### 3. Prepare question-specific fixtures and **flat** GIS input folders

```bash
python 'Agent-builder/Benchmark/finish_50_benchmark.py' build
python 'Agent-builder/Benchmark/finish_50_benchmark.py' verify
```

Files created inside `data/bench50/`:

```text
bench50/
  derived/                 # real-data-derived, documented GIS files and controlled scenarios
  private/                 # provenance, exact diagnostic cause; NEVER visible to an agent
  tasks/
    CART_SEL_01/
      inputs/              # flat readable GeoPackages/CSV/GeoTIFF/GeoJSON/PNG
      input_manifest.json  # input checksums, no gold result
    ...                    # 50 task IDs in ten domains
  completion_report.md     # count and all missing source/fixture names per question
  completion_report.json   # machine-readable inventory
  package_verification.json # package SHA/format checks; not scientific acceptance
```

A source can be discovered but not downloaded, or source files can be present
without being fit for a task. Each task is labeled `blocked`,
`inputs_present_unreviewed`, or `inputs_present_with_semantic_gaps`.
**Neither script claims scientific acceptance.** These 50 folders are not
research gold answers; reference results remain separate and require an
independent review. Diagnostics intentionally contain controlled disagreements
such as counts versus rates, duplicated site/program counts, or omitted map
features. Their known causes are recorded only in `private/` and must not be
provided to the answering agent.

If new sources arrive after the initial build, rerun with `--force`. This may
replace **only pristine generated packages whose input files still match all
recorded SHA-256 checksums**; any edited question, added files or agent-produced
output protects the folder from deletion. Check the report for
`existing_package_protected` rather than overwriting user work:

```bash
python 'Agent-builder/Benchmark/finish_50_benchmark.py' build --force
python 'Agent-builder/Benchmark/finish_50_benchmark.py' verify
```

### 4. Preserve the 50 questions privately and check the original agents

The **original questions are not committed** to the builder repository. Keep a
private file containing exactly `{ "CART_SEL_01": "...", ... }` (50 keys) at
`Agent-builder/Benchmark/data/bench50/private/questions.json`. The question
file is supplied separately to the researcher, not shown to the builder. Some
question wordings are explicitly refined to correctly describe controlled
inventory versions, local map snapshots and illustrative hydrology scenarios;
never describe a controlled derivative as a genuine published release.

```bash
# Independently run only built-in offline self-tests of the original manual agents;
# do not call an LLM or build a new specialized agent.
python 'Agent-builder/Benchmark/finish_50_benchmark.py' manual-preflight

# After placing your private 50-question JSON, package question text if desired:
python 'Agent-builder/Benchmark/finish_50_benchmark.py' build --force \
  --questions 'Agent-builder/Benchmark/data/bench50/private/questions.json'

# Print (but DO NOT execute) the exact command for an original manual agent:
python 'Agent-builder/Benchmark/finish_50_benchmark.py' print-run \
  --task SPA_SEL_01 \
  --questions 'Agent-builder/Benchmark/data/bench50/private/questions.json'
```

Before actual manual-agent model calls, review `completion_report.md` to ensure
no required files are missing; check that task methods fit each original
agent's typed tool capabilities, and address scientific/wording gates. Map
`CART` inputs using the Cartography Agent, `DPM` using the Data Management Agent,
`SPA` using Spatial Analysis, `MOD` Spatial Modeling, `WEB` Web GIS, `URB` Urban
Planning, `HYD` Hydrology, `ENV` Environmental Science, `PHL` Public Health,
and `DIS` Disaster Management. All original agents remain **unmodified**.

### Limits that cannot be resolved by automatic file generation

- Park **property** polygons are not independently audited **public-access**
  locations; tasks claiming park access require that eligibility review.
- Controlled inventory versions are not **two official historical releases**.
- Simplified WBD polygons are not two independently delineated upstream
  watersheds, and a derived shifted flow series is not a calibrated hydraulic
  simulation. Both require careful question semantics and reference review.
- 2020/2024 Landsat scenes require cloud/season/sensor/registration checks;
  selected NLCD products are not independent habitat reference labels.
- A current FEMA hazard map is **not** the 2021 Ida flood footprint.
- SCIENTIFIC ACCEPTANCE and 50 independently grounded expected answers remain
  a subsequent researcher task; never infer readiness merely from the
  structural verification result.
