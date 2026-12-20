# Monitoring-Site Identity Management for Python GIS

## Purpose

Use this skill to establish, reconcile, and maintain identities for monitoring sites represented in multiple geospatial or tabular datasets. It applies to environmental, hydrological, air-quality, ecological, infrastructure, and other monitoring networks.

The goal is to determine whether records describe the **same real-world monitoring site**, preserve uncertainty when identity is unclear, and produce a traceable, reproducible crosswalk between source records and canonical identities.

## When to use this skill

Apply it when asked to:

- Find or resolve duplicate monitoring-site records.
- Reconcile site inventories from different agencies, vendors, or time periods.
- Assign stable canonical IDs to sites.
- Link observations or deployments to site records.
- Detect site relocations, renamed sites, or reused source IDs.
- Validate a site crosswalk, master inventory, or geospatial data product.
- Explain why records were matched, left unmatched, or sent for review.

Do not treat this as ordinary point deduplication. Two records with nearby coordinates are not necessarily the same site, and one site may have multiple names, coordinates, instruments, or historical records.

## Core concepts

### Identity is not a coordinate

A site is a managed real-world entity with an identity and a history. Its reported coordinate is an attribute that may be:

- Rounded, shifted, or recorded with different precision.
- A site entrance, parcel centroid, waterbody centroid, or approximate location.
- Updated after a survey or relocation.
- Incorrect because of datum, CRS, geocoding, or transcription errors.

Never assign or change identity solely because two coordinates match or differ.

### Separate sites, deployments, instruments, and observations

Model these concepts separately where the data supports it:

- **Site:** the enduring monitoring location or facility under the project’s identity policy.
- **Deployment or site visit:** a time-bounded occupation or monitoring period at a site.
- **Instrument or sensor:** equipment installed at a site, potentially replaced or moved.
- **Observation:** a measurement associated with a site, deployment, instrument, or time.

Decide whether a physical move remains the same site or creates a new site before matching. For example, a sensor moved within a large wetland may still belong to the same managed site; a station moved several kilometers may be a new site. The correct policy depends on the program and must be documented.

### Canonical IDs must be stable

A canonical site ID should:

- Be unique and persistent.
- Not encode mutable attributes such as name, county, coordinates, owner, or status.
- Not be reused after a site is retired.
- Be assigned by a controlled process.
- Be traceable to its source records through a crosswalk.

Prefer an existing authoritative ID if the data owner defines its scope and continuity. Otherwise, use an opaque ID such as a UUID. Deterministic IDs can be useful for repeatable ingestion, but only when based on a durable, authoritative key. Do not generate a “stable” ID from a normalized name or rounded coordinate unless the resulting instability and collision risks are explicitly acceptable.

### Match evidence has different strengths

Typical evidence, from stronger to weaker:

1. Authoritative, documented identifiers with compatible scope and lifecycle.
2. Explicit source crosswalks or documented aliases.
3. Agreement on multiple stable attributes, such as operator, network, local identifier, and site history.
4. Spatial proximity interpreted with coordinate accuracy, site type, and temporal context.
5. Similar names or addresses.
6. Visual or contextual clues requiring human interpretation.

A match should be supported by more than one kind of evidence when possible. Record the evidence and the policy used.

## Required inputs and assumptions

Before matching, establish or record:

- The meaning and scope of each source ID: unique per source, per network, per year, or globally?
- Whether an ID can be reused after retirement or relocation.
- The site identity policy, especially for relocations and clustered equipment.
- The CRS, coordinate axis order, units, datum, and coordinate accuracy for each source.
- Relevant dates: active start/end, survey date, observation period, or record creation date.
- Whether coordinates represent exact equipment locations, approximate locations, or some other geometry.
- Whether names and other fields are standardized or known to contain aliases.

If these facts are unknown, treat them as uncertainty. Do not silently assume that source IDs are globally unique, that coordinates are accurate, or that names are canonical.

## Recommended data model

Keep source records intact and maintain canonical identity separately.

### Canonical site table

At minimum, consider:

| Field | Purpose |
|---|---|
| `site_id` | Stable canonical identifier |
| `status` | Active, inactive, retired, disputed, or equivalent |
| `valid_from`, `valid_to` | Identity or site lifecycle dates, if known |
| `canonical_name` | Preferred display name |
| `geometry` | Selected or representative location; document its meaning |
| `location_method` | Surveyed, source-reported, geocoded, representative, etc. |
| `location_accuracy_m` | Estimated horizontal accuracy, if known |
| `identity_policy_version` | Policy used to create or revise identity |
| `created_at`, `updated_at` | Audit metadata |

### Source-record crosswalk

Use one row per source record or source-record version:

| Field | Purpose |
|---|---|
| `source_name` | Source system or dataset |
| `source_record_id` | Original identifier, preserved as a string |
| `source_version` | File, API version, or ingestion batch |
| `site_id` | Linked canonical identity; nullable when unresolved |
| `match_status` | Exact, accepted, reviewed, unresolved, rejected, etc. |
| `match_method` | Rule or process used |
| `match_score` | Optional calibrated score; define its meaning |
| `match_evidence` | Explainable evidence, preferably structured |
| `reviewer`, `reviewed_at` | Human-review audit fields |
| `valid_from`, `valid_to` | Period for which the link applies, when needed |

Do not overwrite source values with canonical values. Preserve original names, identifiers, coordinates, and dates for reproducibility.

### Aliases and history

When needed, maintain separate tables for:

- Name aliases and their validity periods.
- Source-ID changes and reuse.
- Site geometry versions and survey dates.
- Merge, split, retirement, and supersession events.

A single “current name” field is not enough to preserve historical identity evidence.

## Workflow

### 1. Profile and preserve the inputs

- Load source data without discarding original fields.
- Record source filenames, dataset versions, retrieval dates, and checksums where practical.
- Inspect row counts, nulls, duplicates, identifier types, date ranges, coordinate ranges, and declared CRS.
- Preserve source identifiers as strings; converting values such as `0012` to integers loses information.
- Do not remove duplicate rows before determining whether they are true duplicates or repeated observations.

Useful tools include `pandas`, `geopandas`, `pyarrow`, `shapely`, and database constraints in PostGIS or another spatial database.

### 2. Normalize for comparison, not replacement

Create temporary comparison fields while keeping original values.

Typical name normalization may include:

- Unicode normalization.
- Case folding and trimming whitespace.
- Standardizing repeated whitespace and punctuation.
- Expanding known, documented abbreviations.
- Separating name tokens from network codes or local IDs.

Do not indiscriminately remove meaningful words, numbers, or directional terms. “North Fork” and “South Fork” may be distinct sites. Keep both the raw and normalized forms.

For identifiers, normalize only according to the source’s documented conventions. Do not strip leading zeros or punctuation without confirming those characters are insignificant.

### 3. Validate coordinates and CRS

- Confirm the declared CRS and coordinate order from metadata, not from guesswork.
- Check for invalid, missing, swapped, or implausible coordinates.
- Use a projected CRS with appropriate units for regional distance calculations, or use geodesic distance for larger extents.
- Reproject data before planar measurements; never interpret degrees as meters.
- Preserve original coordinates and record any corrections.

For GeoPandas, explicitly set or verify the CRS before transforming:

```python
import geopandas as gpd

gdf = gpd.read_file("sites.gpkg")

if gdf.crs is None:
    raise ValueError("CRS is unknown; do not guess or calculate distances yet")

gdf_projected = gdf.to_crs("EPSG:26910")  # Example only: choose for the study area
```

The example CRS is not universal. Choose a suitable CRS for the area and purpose. For broad or cross-zone datasets, use geodesic distances, suitable local projections, or partition the work geographically.

### 4. Generate candidate pairs efficiently

Avoid comparing every record to every other record for large datasets. Generate candidates using one or more of:

- Shared authoritative IDs or crosswalk keys.
- Network or source-specific blocking keys.
- Spatial indexes, such as GeoPandas spatial indexing.
- Administrative area, watershed, or network membership.
- Name tokens or other stable attributes.
- Time-overlap or lifecycle constraints.

Blocking is a candidate-generation step, not proof of identity. Ensure it does not exclude plausible matches, especially when coordinates are missing or known to be inaccurate.

### 5. Evaluate evidence and classify matches

Use rules appropriate to the source and identity policy. A practical classification is:

- **Automatic match:** authoritative key or highly reliable, documented rule.
- **Probable match:** multiple independent signals agree and the match is unambiguous.
- **Review required:** evidence conflicts, candidates are close in score, or the result affects a consequential dataset.
- **Unmatched:** no adequate candidate.
- **Rejected match:** evidence supports that records refer to different sites.

For fuzzy matching, scores are ranking aids, not probabilities unless calibrated as probabilities. Define thresholds using reviewed examples and track performance. Prefer precision over forced coverage when a false merge would be costly.

A match decision should consider:

- Identifier scope and reuse.
- Name similarity and known aliases.
- Spatial separation and coordinate accuracy.
- Site type and network context.
- Time periods and possible relocations.
- Conflicting attributes.
- Whether the candidate is uniquely better than alternatives.

Do not allow a strong name similarity to override an incompatible authoritative identifier or clear temporal conflict without review.

### 6. Resolve decisions with an audit trail

For every accepted, rejected, or uncertain linkage, retain enough information to reproduce the decision:

- Candidate records considered.
- Rule or model version.
- Input attribute values used.
- Distance and CRS, if spatial evidence was used.
- Score components and threshold.
- Decision status and reviewer, when applicable.
- Date of decision and policy version.

Do not silently merge canonical entities. A merge should retain the retired or superseded ID and an explicit link to the surviving ID. A split should explain which records or time periods were reassigned.

### 7. Assign or update canonical IDs

- Reuse established canonical IDs when identity continuity is verified.
- Assign new opaque IDs only after unresolved candidates are checked.
- Make ID creation idempotent within an ingestion process: reprocessing the same source record should not create new canonical sites.
- Use database uniqueness constraints where possible.
- Keep unmatched records unresolved rather than inventing a linkage to achieve complete coverage.

### 8. Validate the outputs and publish

Produce at least:

- A canonical site inventory.
- A source-to-canonical crosswalk.
- An unresolved/review queue.
- A match-decision or change log.
- Summary counts and validation results.
- Metadata describing CRS, coordinate meaning, identity policy, and data versions.

## Matching methods and when to use them

### Exact identifier matching

Use when the identifier is authoritative, its scope is documented, and lifecycle semantics are compatible.

Before matching, test whether each ID is unique within its declared scope and whether it has been reused over time. A matching string is not necessarily a matching entity.

### Alias or crosswalk matching

Use when a reliable organization-provided mapping exists. Preserve the mapping’s source, version, and validity period. Investigate conflicts rather than choosing one mapping arbitrarily.

### Spatial proximity

Use to create candidates or support a decision, especially when records lack shared identifiers. Choose distance thresholds based on:

- Coordinate accuracy and rounding.
- Typical spacing between neighboring sites.
- Site type and physical setting.
- The stated identity policy.
- Whether the candidate coordinates represent the same kind of location.

A single global distance threshold is often inappropriate. A few meters might be significant for adjacent gauges, while a larger tolerance may be acceptable for approximate regional records. Proximity is not proof of identity.

### Name similarity

Use token-based or edit-distance methods to identify candidates, not to determine identity by itself. `rapidfuzz` can rank string matches efficiently. Review abbreviations, language variants, common names, and meaningful directional or numeric tokens.

### Multi-field record linkage

Use a rules-based or probabilistic linkage approach when datasets are large and contain multiple imperfect fields. Candidate generation, feature design, thresholds, and validation should be explicit. Validate on a representative, manually reviewed sample and report false-match and missed-match risks.

## Implementation guidance

### Spatial distance for point candidates

For data within a suitable local projected CRS, a spatial join or spatial index can find nearby points. The following sketch uses a buffer in the projected CRS; select the CRS and tolerance for the actual study.

```python
import geopandas as gpd

# Both layers must be in a suitable projected CRS with meter units.
left_m = left.to_crs("EPSG:26910")
right_m = right.to_crs("EPSG:26910")

if left_m.crs != right_m.crs:
    raise ValueError("Layers must use the same CRS")

tolerance_m = 50  # Example only; derive and document a suitable value.

candidates = gpd.sjoin(
    left_m.assign(search_geom=left_m.geometry.buffer(tolerance_m))
          .set_geometry("search_geom"),
    right_m[["source_record_id", "geometry"]],
    how="left",
    predicate="intersects",
    lsuffix="left",
    rsuffix="right",
)

# Recalculate exact point-to-point distance for each candidate.
# Do not treat buffer membership alone as a match.
```

The sketch is intended to illustrate candidate generation, not a complete matching procedure. Confirm that geometries are valid and in compatible CRSs, calculate exact distances for candidate pairs, and handle null geometries separately. For global datasets or when projection distortion matters, use geodesic calculations.

### Name normalization and fuzzy ranking

```python
import re
import unicodedata
from rapidfuzz import fuzz

def normalize_name(value):
    if value is None:
        return ""
    text = unicodedata.normalize("NFKC", str(value)).casefold().strip()
    text = re.sub(r"\s+", " ", text)
    return text

def name_similarity(a, b):
    a_norm = normalize_name(a)
    b_norm = normalize_name(b)
    if not a_norm or not b_norm:
        return None
    return fuzz.token_sort_ratio(a_norm, b_norm)
```

This score is not a match probability. Add domain-specific handling only when it is supported by documented conventions, and retain the raw values. Avoid using a universal score cutoff without testing it against reviewed matches and non-matches.

### Reproducible linkage records

A useful internal decision record might include:

```python
decision = {
    "left_source": "network_a",
    "left_record_id": "00123",
    "right_source": "network_b",
    "right_record_id": "B-0456",
    "site_id": "opaque-canonical-id",
    "match_status": "reviewed_match",
    "match_method": "shared_network_code_and_spatial_candidate",
    "distance_m": 8.4,
    "name_similarity": 91,
    "policy_version": "2025-01",
    "reviewer": "analyst_1",
}
```

Use a defined schema and types in production. Do not store sensitive reviewer details or restricted location data in an uncontrolled output.

## Common errors and safeguards

- **Treating identical coordinates as identical sites:** Rounded or representative coordinates can collapse nearby facilities. Check names, identifiers, network context, and site layout.
- **Treating nearby coordinates as a match:** Distinct stations may be adjacent. Use proximity only as evidence.
- **Calculating distance in latitude/longitude degrees:** Reproject appropriately or use geodesic distance.
- **Guessing a missing CRS:** Stop and obtain metadata or document a justified correction.
- **Ignoring coordinate order or datum:** Check axis order, source specifications, plausible bounds, and transformation history.
- **Using names as unique keys:** Names change, repeat, or differ by spelling. Maintain aliases and identifiers.
- **Dropping leading zeros or punctuation from IDs:** Preserve raw IDs as strings and normalize only with documented rules.
- **Merging relocated sites automatically:** Apply the program’s continuity policy and compare dates, distances, and monitoring purpose.
- **Ignoring dates:** A source ID may be reused, or the same site may have multiple time-bounded records.
- **Forcing all records to match:** Keep unresolved and conflicting records explicit.
- **Using uncalibrated fuzzy scores as probabilities:** Validate thresholds against reviewed data and describe scores as rankings unless calibrated.
- **Overwriting source data:** Preserve raw values and record transformations.
- **Creating IDs from mutable attributes:** Use controlled opaque IDs or verified durable keys.
- **Deleting merged IDs:** Preserve merge lineage so historical references remain interpretable.
- **Failing to account for one-to-many relationships:** A site may have several sensors or source records; do not force a one-to-one crosswalk unless the model requires it.

## Verification and quality control

Before accepting a result, verify:

### Structural checks

- Canonical `site_id` is non-null and unique in the canonical site table.
- Source-record keys are unique within their documented source scope.
- Crosswalk rows reference valid canonical IDs or are explicitly unresolved.
- No source record is linked to multiple canonical sites for the same validity period unless the model explicitly permits it.
- Required fields, types, and date formats are valid.

### Spatial checks

- Every geometry has a known CRS.
- Coordinates fall in plausible bounds for the study area.
- Distance calculations use appropriate units and a suitable method.
- Candidate matches have calculated distances and documented thresholds.
- Map samples show no obvious coordinate swaps, transpositions, or implausible outliers.
- Reported accuracy and geometry meaning are not overstated.

### Identity checks

- Strong identifier conflicts are investigated.
- Potential duplicate canonical sites are reviewed.
- Sites with similar names and close coordinates are checked for false merges.
- Sites with different names but shared authoritative identifiers are checked for aliases or ID reuse.
- Temporal conflicts and relocations are handled according to policy.
- Every automatic rule has a documented rationale and version.

### Quality metrics

Report, as applicable:

- Number of source records and canonical sites.
- Matched, unresolved, rejected, and review-required counts.
- Match rates by source and method.
- Number of canonical sites with multiple source records.
- Number of records with missing or invalid coordinates.
- Number of candidate pairs by distance band.
- Results from a manually reviewed sample, including estimated false-match and missed-match rates.

A high match rate is not inherently good. A conservative, auditable result with unresolved cases is preferable to unsupported merges.

### Reproducibility checks

- Re-running the process with the same inputs and policy does not create new IDs or change decisions unexpectedly.
- Outputs include source versions, code or policy version, and relevant parameters.
- Changes between runs are attributable to input changes or explicitly documented policy changes.
- Crosswalk and canonical inventory can be regenerated from retained source records and decision history.

## Expected outcomes

A successful identity-management process produces:

1. A canonical site inventory with stable IDs and clearly defined fields.
2. A traceable crosswalk from each source record to a canonical site, or an explicit unresolved status.
3. A review queue for ambiguous or conflicting cases.
4. A documented policy for relocations, aliases, source-ID scope, and merges or splits.
5. Validation evidence showing that spatial calculations, identifiers, and linkages are internally consistent.
6. Enough provenance to reproduce and explain each consequential identity decision.

When evidence is insufficient, the correct outcome is to preserve the uncertainty and request clarification—not to guess.