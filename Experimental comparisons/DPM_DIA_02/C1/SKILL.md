---
name: environmental-observation-deduplication
description: Identify, review, and resolve duplicate environmental observations in Python GIS data while preserving provenance and avoiding accidental removal of valid repeated measurements.
---

# Environmental Observation Deduplication

## Purpose

Use this skill when working with environmental observation records that may describe the same measurement or event more than once. Typical inputs include water-quality samples, air-quality readings, biodiversity observations, sensor measurements, field surveys, and monitoring-station records.

The goal is not simply to remove records with nearby coordinates. It is to determine which records represent the **same observation**, distinguish them from valid repeated measurements, and retain enough evidence to reproduce and audit the decision.

## Core principles

1. **Define what counts as a duplicate before deduplicating.** Identical coordinates do not imply identical observations.
2. **Use the strongest evidence first.** Stable source IDs, event IDs, sample IDs, and provenance are generally stronger than spatial proximity.
3. **Treat spatial and temporal thresholds as domain-specific.** Choose them based on positional accuracy, sampling design, sensor cadence, and the environmental process.
4. **Separate candidate generation from duplicate resolution.** A nearby pair is a candidate, not automatically a duplicate.
5. **Preserve the original records.** Prefer flags, group IDs, and a documented canonical-record table over destructive deletion.
6. **Do not confuse duplicates with aggregation.** Combining values, averaging measurements, or selecting a representative is a separate decision that requires scientific justification.

## What may or may not be a duplicate

Potential duplicates include:

- The same source record imported more than once.
- The same sample or event recorded in multiple files.
- The same observation represented with small coordinate or timestamp differences.
- A record copied into a new system while retaining a source identifier.

Records that may look similar but are often **not** duplicates include:

- Repeated sensor readings at the same station.
- Replicate samples collected at the same location and time.
- Multiple species, analytes, or parameters observed at one site.
- Measurements taken at different depths, stations, sampling methods, or event phases.
- Nearby observations from distinct sites or events.

Before matching, identify fields that define the observational unit. Depending on the dataset, these may include `sample_id`, `event_id`, `station_id`, `parameter`, `species`, `depth`, `method`, `replicate`, `sensor_id`, `timestamp`, and `source`.

## Recommended workflow

### 1. Inspect and preserve the input

Record the input file, row count, CRS, schema, and relevant source metadata. Keep an untouched copy or immutable source file. Assign a stable row identifier before filtering or reordering:

```python
gdf = gdf.copy()
gdf["record_id"] = range(len(gdf))
```

If an existing record ID is trustworthy and unique, retain it rather than replacing it.

### 2. Validate geometry and CRS

Check for missing, empty, invalid, or non-point geometries if the workflow expects point observations. Do not silently repair or discard them; report their counts and decide how to handle them.

Distance calculations require an appropriate coordinate system:

- Do not calculate metre-based Euclidean distances directly in longitude/latitude.
- For a compact study area, reproject to a suitable local projected CRS with metre units.
- For regional, continental, polar, or dateline-crossing data, select an appropriate projection or use geodesic calculations. A single local projection may be unsuitable across a large area.
- Keep the original geometry and CRS available for output and audit.

For a compact area, GeoPandas can suggest a local UTM CRS:

```python
metric_crs = gdf.estimate_utm_crs()
if metric_crs is None:
    raise ValueError("Could not estimate a local projected CRS")

projected = gdf.to_crs(metric_crs)
```

Review the suggested CRS against the study extent; do not assume it is suitable for widely dispersed observations.

### 3. Normalize comparison fields

Before matching, standardize fields that should compare consistently:

- Parse timestamps into a consistent timezone, preferably UTC.
- Normalize units before comparing measurement values.
- Standardize categorical codes and whitespace where justified.
- Distinguish missing values from meaningful values such as `"unknown"` or `"not recorded"`.
- Preserve original values when normalization changes their representation.

Do not round coordinates, timestamps, or measurement values merely to make records match unless that precision reduction is explicitly justified and documented.

### 4. Detect exact duplicates

An exact duplicate is a repeated record under a chosen set of fields. The field set should reflect the data model: including provenance or an import timestamp may prevent identical observations from matching; excluding a parameter or sample ID may incorrectly merge distinct observations.

For point data, create coordinate columns in a consistent CRS if exact coordinate equality is part of the definition:

```python
work = gdf.copy()
work["_x"] = work.geometry.x
work["_y"] = work.geometry.y

exact_key = [
    "_x",
    "_y",
    "timestamp",
    "parameter",
    "value",
    "unit",
    "sample_id",
]

exact_dups = work.duplicated(subset=exact_key, keep=False)
```

`duplicated(..., keep=False)` marks every member of each duplicate set. It does not decide which row should be retained. Choose a retention policy only after considering source reliability and provenance.

Exact coordinate equality is often too strict for independently collected or transformed data. Conversely, coordinate rounding is not a safe general substitute for an explicit proximity rule.

### 5. Generate spatial-temporal candidates

Use a spatial index or tree to find nearby pairs efficiently. Then apply temporal and semantic constraints. For example, two records might be candidates only if they:

- Are within a justified spatial tolerance.
- Fall within a justified time window.
- Share the same analyte, species, sample type, or other required key fields.
- Have compatible units and measurement context.
- Do not conflict on identifiers that should be unique.

A distance threshold should reflect coordinate accuracy and the spatial meaning of the observation. A fixed threshold such as 10 m is not universally appropriate. A station observation may tolerate small coordinate variation; a habitat boundary or fine-scale field plot may not.

### 6. Review and resolve candidates

Candidate matches should be classified using evidence, not distance alone. Useful evidence includes:

- Matching stable IDs or source-system identifiers.
- Matching event, sample, station, and parameter fields.
- Compatible timestamps and measurement values.
- Shared provenance, file lineage, or import history.
- Conflicting attributes that indicate distinct observations.

For ambiguous cases, flag the pair or group for review rather than forcing a match. Keep the decision, rationale, and any reviewer information.

### 7. Produce an auditable output

Prefer outputs that retain:

- Original records and attributes.
- A duplicate flag.
- A duplicate-group ID.
- A canonical-record ID, if a representative is selected.
- Match evidence such as distance, time difference, and matched fields.
- The rule version, thresholds, CRS, and processing date.

If a downstream dataset must contain one row per observation, retain a separate decision or lineage table mapping every input record to its outcome.

## Python candidate-generation example

This example generates nearby point pairs in a projected CRS with metre units, optionally enforcing a timestamp window and exact agreement on selected key fields. It generates **candidates only**; it does not declare them duplicates.

```python
import numpy as np
import pandas as pd
from pyproj import CRS
from scipy.spatial import cKDTree


def spatial_temporal_candidates(
    gdf,
    *,
    max_distance_m,
    time_col=None,
    max_time_delta=None,
    key_cols=(),
):
    """
    Return spatially close candidate pairs.

    Requirements:
      - Point geometries in a projected CRS whose horizontal units are metres.
      - Scalar values in key_cols.
      - If max_time_delta is supplied, time_col must be supplied.

    Missing timestamps or missing key values do not match. This conservative
    default avoids treating unknown values as evidence of a match.
    """
    if gdf.crs is None:
        raise ValueError("Input GeoDataFrame has no CRS")
    if max_distance_m < 0:
        raise ValueError("max_distance_m must be non-negative")
    if max_time_delta is not None and time_col is None:
        raise ValueError("time_col is required when max_time_delta is set")

    crs = CRS.from_user_input(gdf.crs)
    if crs.is_geographic:
        raise ValueError(
            "Geographic CRS detected; reproject to an appropriate "
            "projected CRS in metres before calculating distances"
        )
    if not crs.axis_info or any(
        axis.unit_conversion_factor is None
        or not np.isclose(axis.unit_conversion_factor, 1.0)
        for axis in crs.axis_info[:2]
    ):
        raise ValueError("The CRS must use metre units on both horizontal axes")

    if any(col not in gdf.columns for col in key_cols):
        missing = [col for col in key_cols if col not in gdf.columns]
        raise KeyError(f"Missing key columns: {missing}")
    if time_col is not None and time_col not in gdf.columns:
        raise KeyError(f"Missing time column: {time_col}")

    geom = gdf.geometry
    bad = geom.isna() | geom.is_empty | (geom.geom_type != "Point")
    if bad.any():
        raise ValueError(
            f"{int(bad.sum())} geometries are missing, empty, or not Points; "
            "handle them explicitly before matching"
        )

    coords = np.column_stack((geom.x.to_numpy(), geom.y.to_numpy()))
    pairs = cKDTree(coords).query_pairs(
        r=float(max_distance_m),
        output_type="ndarray",
    )

    if len(pairs) == 0:
        return pd.DataFrame(
            columns=[
                "left_pos", "right_pos", "left_index", "right_index",
                "distance_m", "time_delta_seconds",
            ]
        )

    times = None
    max_delta_ns = None
    if time_col is not None:
        times = pd.to_datetime(gdf[time_col], utc=True, errors="coerce")
        if max_time_delta is not None:
            max_delta_ns = pd.Timedelta(max_time_delta).value

    output = []
    for i, j in pairs:
        # Required comparison keys must both be present and equal.
        compatible = True
        for col in key_cols:
            left = gdf[col].iloc[i]
            right = gdf[col].iloc[j]
            if pd.isna(left) or pd.isna(right) or left != right:
                compatible = False
                break
        if not compatible:
            continue

        delta_seconds = np.nan
        if times is not None:
            left_time = times.iloc[i]
            right_time = times.iloc[j]

            # Missing or unparseable times are not accepted as a match.
            if pd.isna(left_time) or pd.isna(right_time):
                continue

            delta_ns = abs(left_time.value - right_time.value)
            delta_seconds = delta_ns / 1e9
            if max_delta_ns is not None and delta_ns > max_delta_ns:
                continue

        distance_m = float(np.linalg.norm(coords[i] - coords[j]))
        output.append(
            {
                "left_pos": int(i),
                "right_pos": int(j),
                "left_index": gdf.index[i],
                "right_index": gdf.index[j],
                "distance_m": distance_m,
                "time_delta_seconds": delta_seconds,
            }
        )

    return pd.DataFrame(output)
```

Example use:

```python
projected = gdf.to_crs(gdf.estimate_utm_crs())

candidates = spatial_temporal_candidates(
    projected,
    max_distance_m=15,               # Example only; justify for the dataset.
    time_col="timestamp",
    max_time_delta="30min",          # Example only; justify for the sampling cadence.
    key_cols=["parameter", "unit"],
)
```

### Important interpretation of candidate pairs

The function returns pairs, not duplicate groups. If A matches B and B matches C, that does not necessarily mean A matches C. Connected-component clustering can create **transitive chaining**, merging observations whose end-to-end distance or time difference exceeds the intended threshold.

Use connected components only when the deduplication rule defines transitive identity and chaining is acceptable. Otherwise, use a stricter group rule, such as requiring every pair within a group to satisfy the constraints, or resolve pairs using a documented one-to-one or record-linkage procedure.

## Choosing a resolution policy

When a duplicate group is confirmed, select a canonical record according to an explicit policy, for example:

1. Prefer a verified source-system record over an inferred or manually transcribed record.
2. Prefer the record with a stable source ID and complete provenance.
3. Prefer a record with validated coordinates and a parseable timestamp.
4. If records are equivalent, retain a deterministic representative, such as the smallest stable ID.
5. Record non-identical values as conflicts; do not silently average or overwrite them.

Do not use “keep first” as a scientific resolution rule unless input order is meaningful and stable. Do not combine conflicting measurements without an approved aggregation rule.

## Assumptions to state explicitly

A deduplication result is only meaningful relative to its assumptions. Document:

- The observational unit: sample, event, station reading, sensor interval, or another entity.
- The fields that must match and how missing values are treated.
- The spatial tolerance and its relationship to coordinate accuracy and sampling design.
- The temporal tolerance and its relationship to collection times or sensor cadence.
- Whether coordinates refer to the sample location, a station centroid, or a generalized location.
- The CRS and distance method.
- Unit conversions and value-comparison tolerances.
- Whether repeated measurements and replicates are expected.
- The canonical-record policy and handling of conflicts.

When the observational unit or source provenance is unclear, report candidates and request clarification rather than deleting records.

## Common errors and how to avoid them

| Error | Why it is harmful | Better practice |
|---|---|---|
| Measuring distances in longitude/latitude as if coordinates were metres | Distances vary with latitude and are not in linear units | Reproject appropriately or use geodesic distance |
| Deduplicating on coordinates alone | Merges valid repeated readings, replicates, or distinct parameters | Include time, event, sample, and parameter context |
| Using one arbitrary distance threshold everywhere | Can over-merge some datasets and miss duplicates in others | Derive thresholds from uncertainty and study design; test sensitivity |
| Treating a nearby pair as a confirmed duplicate | Spatial proximity is only one piece of evidence | Generate candidates, then apply semantic and provenance checks |
| Ignoring temporal information | Distinct visits or sensor readings may be merged | Use a justified time window when time defines observation identity |
| Treating missing values as equal evidence | Two unknowns do not establish a match | Reject missing keys by default or define an explicit alternative |
| Clustering candidate pairs without considering chaining | A group may exceed the intended pairwise tolerance | Check group diameter or use a non-transitive resolution method |
| Averaging or choosing the first value automatically | Can hide real conflicts or bias measurements | Preserve conflicts and use an approved scientific policy |
| Dropping rows without a lineage record | Prevents audit and reproducibility | Retain original rows and record match decisions |
| Comparing measurements before unit normalization | Equivalent quantities may appear different | Convert to common units before value-based matching |
| Using rounded coordinates as the sole key | Can create boundary artifacts and false matches | Use explicit distance rules in a suitable CRS |
| Assuming a projected CRS is valid for the whole dataset | Large extents and unusual regions can distort distances | Check study extent, distortion, and CRS suitability |

## Verification and quality assurance

Before accepting the result:

1. **Check counts.** Record input rows, invalid or excluded geometries, exact duplicates, candidate pairs, confirmed duplicate groups, retained records, and unresolved cases.
2. **Check invariants.** Every input record should be accounted for as retained, linked to a canonical record, or explicitly excluded with a reason. No unexplained rows should disappear.
3. **Inspect match evidence.** Review distributions of spatial distances and time differences. Values concentrated near the configured thresholds may indicate a poorly chosen rule.
4. **Review conflicts.** Inspect duplicate groups with different IDs, values, units, methods, depths, or source systems.
5. **Sample both matches and non-matches.** Manually review confirmed matches for false positives and records just outside thresholds for likely false negatives. Include multiple regions, sources, and observation types.
6. **Test sensitivity.** Re-run candidate generation with plausible nearby thresholds and compare the change in candidate and confirmed-group counts.
7. **Check spatial patterns.** Map candidate pairs and duplicate groups to detect coordinate-system mistakes, station clusters, or unexpected regional behavior.
8. **Confirm idempotency.** Re-running the documented process on the same inputs and configuration should produce the same decisions.
9. **Keep an audit trail.** Save configuration, software versions, CRS, input identifiers, rule version, and output lineage.

Useful verification metrics include:

- Number and proportion of records marked as duplicates.
- Candidate-to-confirmed-match ratio.
- Distribution of within-group maximum distance and time difference.
- Number of unresolved or conflicting groups.
- Manually estimated false-positive and false-negative rates.

A high match count is not itself evidence of correctness. The expected outcome is a traceable, reproducible set of duplicate decisions that respects the dataset’s observational meaning and leaves uncertainty visible.