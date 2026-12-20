# Air-Quality Data Completeness in Python GIS

## Purpose

Assess, summarize, and map whether air-quality observations are present and usable across the expected times and places. This skill covers temporal completeness, spatial coverage, raster-data completeness, quality-control handling, implementation in Python, and validation of results.

Completeness describes whether expected data are available. It does **not** establish that measurements are accurate, representative, or suitable for a particular analysis.

## When to use this skill

Use it when asked to:

- Calculate completeness for monitoring stations, pollutants, time periods, or reporting intervals.
- Identify missing, invalid, duplicated, delayed, or off-schedule observations.
- Compare data availability among stations, regions, or years.
- Create maps of station coverage or raster-data completeness.
- Prepare observations for aggregation while preserving the distinction between missing and measured values.
- Check whether a dataset meets a specified completeness rule.

Before calculating, establish what counts as an expected observation. A dataset cannot be meaningfully described as “complete” without an expected schedule, time range, and validity rule.

## Core concepts

### Temporal completeness

For a defined period:

\[
\text{completeness} =
\frac{\text{number of expected observations that are valid}}
{\text{number of expected observations}}
\]

Report the numerator and denominator alongside the percentage. A percentage alone can conceal whether a result is based on a few observations or thousands.

Useful companion metrics include:

- **Observed slots:** expected time slots with at least one record, whether valid or not.
- **Valid slots:** expected time slots with at least one observation that passes the selected validity rules.
- **Invalid slots:** observed slots without a valid observation.
- **Missing slots:** expected slots with no record.
- **Off-schedule records:** records that do not match an expected time slot.
- **Duplicate records:** multiple records for the same station, pollutant, and expected time slot.

Calculate completeness separately by station, pollutant, and other relevant dimensions. A network-wide percentage can hide stations or pollutants with substantial gaps.

### Spatial coverage

Spatial coverage describes where measurements or valid raster cells exist. It is distinct from temporal completeness:

- A station can have excellent temporal completeness while the network has poor geographic coverage.
- A region can contain stations but still lack observations for a pollutant or time period.
- Interpolated surfaces describe modeled or estimated values, not direct-observation completeness.

State the spatial coverage method, such as station count by polygon, distance to nearest station, area within a buffer, or fraction of valid raster cells. These methods answer different questions.

### Data validity and missingness

Validity rules should be explicit and traceable. They may include:

- Numeric and finite concentration values.
- Instrument or provider quality-control flags.
- Instrument operating status.
- Plausible measurement ranges, if scientifically justified.
- Exclusion of calibration, maintenance, or known invalid periods.

Do not assume that a numeric value is valid simply because it is present. Conversely, do not discard a value solely because it is unusual without a documented quality rule.

Missingness is not zero concentration. Do not replace missing observations with zero when calculating completeness, averages, or exposure metrics.

### Expected schedules and denominators

Expected observations depend on the measurement program. They may be hourly, daily, every third day, seasonal, or irregular. The denominator must reflect the actual schedule, not a convenient assumption.

Define:

- Analysis start and end, preferably as a half-open interval `[start, end)`.
- Sampling frequency and timestamp convention.
- Whether the schedule is continuous or explicitly scheduled.
- Time zone and daylight-saving-time treatment.
- Rules for valid observations, duplicates, and revisions.
- Any required completeness threshold and its authoritative source.

A fixed hourly schedule in local time can have 23- or 25-hour days around daylight-saving transitions. A UTC schedule avoids this ambiguity but may not align with locally defined reporting periods. Choose deliberately and document the choice. For local-day reporting, construct local-day boundaries in the station’s time zone rather than assuming every day contains 24 expected hours.

Regulatory, programmatic, and study-specific completeness rules can differ by pollutant, averaging period, and reporting purpose. Do not invent or generalize a threshold. Find the governing rule, record its version and scope, and implement it as a separate decision from the underlying completeness calculation.

## Recommended workflow

1. **Inspect the data and metadata.** Identify station, pollutant, units, timestamps, time zone, sampling schedule, quality flags, coordinate reference system (CRS), and data version.
2. **Define the question.** Specify the time range, spatial units, pollutant, completeness metric, and intended reporting period.
3. **Build the expected schedule.** Use program metadata where possible. Do not infer a schedule from the observed timestamps if doing so would omit missing periods.
4. **Normalize timestamps and records.** Resolve time zones, revisions, duplicates, and timestamp conventions before scoring.
5. **Apply validity rules.** Keep the rules explicit and preserve raw values and flags.
6. **Calculate metrics.** Report counts and percentages at the requested grouping level.
7. **Assess spatial coverage separately.** Use an appropriate geometry-based or raster-based method.
8. **Validate the result.** Check denominators, edge cases, gaps, duplicates, time-zone transitions, and a hand-calculated subset.
9. **Publish methods and provenance.** Include inputs, schedule, rules, units, CRS, software versions, and output date.

## Python implementation: temporal completeness

The function below evaluates one station–pollutant series against an explicitly supplied expected schedule. Timestamps are parsed as UTC. Supply an expected index with a time zone; do not let the function guess the schedule.

```python
import numpy as np
import pandas as pd


def temporal_completeness(
    observations,
    expected_index,
    timestamp_col="timestamp",
    value_col="value",
    valid_col=None,
):
    """
    Score one station–pollutant series against an explicit schedule.

    Parameters
    ----------
    observations : pandas.DataFrame
        Records for one station and pollutant. Resolve revisions before use.
    expected_index : pandas.DatetimeIndex
        Expected observation times. Must be timezone-aware and represent the
        intended schedule. Its instants are converted to UTC for matching.
    timestamp_col : str
        Timestamp column in observations.
    value_col : str
        Measurement column. Values must be numeric and finite to count as valid.
    valid_col : str or None
        Optional Boolean column implementing the chosen QA rule. Normalize
        provider-specific flags to Boolean before passing this column.

    Returns
    -------
    slots : pandas.DataFrame
        One row per expected time, with observed and valid indicators.
    summary : dict
        Counts, percentages, duplicate count, and off-schedule count.
    """
    expected = pd.DatetimeIndex(expected_index)
    if expected.tz is None:
        raise ValueError("expected_index must be timezone-aware")

    expected = expected.tz_convert("UTC")

    if expected.has_duplicates:
        raise ValueError("expected_index contains duplicate times")
    if not expected.is_monotonic_increasing:
        expected = expected.sort_values()

    ts = pd.to_datetime(observations[timestamp_col], errors="coerce", utc=True)
    values = pd.to_numeric(observations[value_col], errors="coerce")

    observed_record = ts.notna()
    valid_record = (
        observed_record
        & values.notna()
        & np.isfinite(values.fillna(0).to_numpy())
    )

    if valid_col is not None:
        # The caller should normalize provider-specific flag values first.
        qa_valid = observations[valid_col].fillna(False).astype(bool)
        valid_record &= qa_valid.to_numpy()

    valid_times = pd.DatetimeIndex(ts[valid_record])
    observed_times = pd.DatetimeIndex(ts[observed_record])

    # Exact matching is intentional. Do not round timestamps silently.
    slots = pd.DataFrame(index=expected)
    slots.index.name = "expected_time_utc"
    slots["observed"] = expected.isin(observed_times)
    slots["valid"] = expected.isin(valid_times)

    expected_set = set(expected)
    valid_expected = valid_times[valid_times.isin(expected)]
    observed_expected = observed_times[observed_times.isin(expected)]

    expected_count = len(expected)
    valid_count = int(slots["valid"].sum())
    observed_count = int(slots["observed"].sum())

    summary = {
        "expected_slots": expected_count,
        "observed_slots": observed_count,
        "valid_slots": valid_count,
        "missing_slots": expected_count - observed_count,
        "invalid_slots": observed_count - valid_count,
        "completeness_fraction": (
            valid_count / expected_count if expected_count else np.nan
        ),
        "completeness_percent": (
            100 * valid_count / expected_count if expected_count else np.nan
        ),
        "duplicate_timestamp_records": int(
            observed_times.duplicated(keep=False).sum()
        ),
        "off_schedule_records": int(
            (~observed_times.isin(expected)).sum()
        ),
    }

    return slots, summary
```

### Implementation notes

- This function counts a slot as valid if **at least one** valid record exists at that expected time. It does not choose among conflicting duplicate measurements. Resolve duplicates according to documented provider rules before scoring.
- `duplicate_timestamp_records` counts records involved in duplicated timestamps, not the number of duplicate groups.
- The function reports off-schedule records among parseable timestamps. Review them; they may reflect a wrong schedule, a timestamp convention mismatch, or genuine extra records.
- A record at `12:05` will not match an expected `12:00` slot. Do not round it to `12:00` unless the measurement protocol explicitly supports that transformation.
- If QA flags are strings such as `"valid"`, `"invalid"`, or `"suspect"`, map them to documented Boolean rules before passing `valid_col`. Do not rely on Python truthiness for provider-specific flag codes.
- For naive timestamps known to be local time, localize them explicitly before converting to UTC. Ambiguous or nonexistent daylight-saving times require a documented resolution; do not silently guess.
- If observations contain multiple stations or pollutants, group by those dimensions and run the calculation with the appropriate expected schedule for each group.

### Building an expected schedule

For a continuous UTC schedule over a half-open interval:

```python
expected = pd.date_range(
    start="2024-01-01T00:00:00Z",
    end="2024-02-01T00:00:00Z",
    freq="1h",
    inclusive="left",
)
```

This creates an hourly schedule aligned to the hour in UTC. It does not establish that every hour was actually expected by the monitoring program. For irregular or scheduled sampling, construct the expected index from program metadata instead.

## Aggregation and reporting periods

Completeness should generally be assessed before calculating an average or other summary statistic.

A defensible pattern is:

1. Define the expected observations for each reporting period.
2. Determine which observations pass the validity rules.
3. Calculate each period’s valid count and completeness.
4. Apply the specified reporting threshold, if any.
5. Calculate the period’s statistic only when it satisfies that rule.
6. Retain and report periods that fail the rule as incomplete; do not substitute zero.

For example, a daily mean from hourly data should be based on valid expected hourly slots. The minimum number or fraction of hours required for a reportable daily mean must come from the governing method or study protocol. Do not assume that a fixed number applies to all pollutants or purposes.

Keep these concepts separate:

- **Measurement availability:** fraction of expected input observations that are valid.
- **Aggregate availability:** fraction of reporting periods with a reportable statistic.
- **Statistical validity:** whether the statistic is appropriate for the scientific or regulatory question.

## Spatial methods

### Station-based coverage

Use GeoPandas for point and polygon operations. Confirm the CRS before spatial analysis.

```python
import geopandas as gpd

stations = gpd.read_file("stations.gpkg")
regions = gpd.read_file("regions.gpkg")

if stations.crs is None or regions.crs is None:
    raise ValueError("Both layers need a defined CRS")

stations_projected = stations.to_crs(regions.crs)

# Count station locations in each region.
counts = gpd.sjoin(
    stations_projected[["station_id", "geometry"]],
    regions[["region_id", "geometry"]],
    how="right",
    predicate="within",
).groupby("region_id")["station_id"].nunique()
```

Validate the result against the geographic relationship intended by the task. A point exactly on a polygon boundary may not be assigned as expected by `within`; consider `intersects` or a documented boundary rule if needed.

Possible station coverage metrics include:

- Number of stations per region.
- Fraction of a region within a specified distance of a station.
- Distance to the nearest station.
- Number or fraction of stations meeting a temporal completeness threshold.

Use an appropriate projected CRS for distance and area calculations. Do not calculate areas or buffers in longitude/latitude degrees. A station-count map is not an area-coverage map, and neither proves that the station represents air quality everywhere in the region.

Do not use interpolation to fill observation gaps and then describe the interpolated surface as observed-data completeness. If modeled or interpolated coverage is useful, label it separately and document the model and uncertainty.

### Raster completeness

For gridded data, define the valid-data mask using the dataset’s NoData value, mask band, QA layer, and any additional validity rules. Do not treat zero as missing unless the data specification explicitly defines zero as NoData.

A common raster metric is:

\[
\text{valid-cell fraction} =
\frac{\text{number of valid cells in the analysis area}}
{\text{number of expected cells in the analysis area}}
\]

For temporal rasters, calculate this per time slice as well as across the requested period. For regional summaries, state whether cells are weighted equally or by area. Area weighting is important when cell areas vary substantially, such as in geographic-coordinate rasters. Mask the analysis area consistently and account for partial boundary cells according to the chosen rasterization or zonal-statistics method.

## Common errors to avoid

- **Using observed records as the denominator.** This can make a dataset appear complete because missing times are absent from the data.
- **Inferring the expected schedule from the observations.** This tends to omit outages or scheduled sampling dates.
- **Treating missing values as zero.** This biases averages and other statistics.
- **Counting duplicates as additional coverage.** Coverage is usually about expected time slots, not raw record count.
- **Silently rounding or resampling timestamps.** This can hide time-alignment problems or create artificial coverage.
- **Ignoring time zones or daylight saving.** This can shift observations, miscount daily hours, or create duplicate local times.
- **Ignoring quality flags.** Present but invalid measurements are not valid observations.
- **Applying one threshold to every purpose.** Completeness criteria may vary by pollutant, averaging period, program, and governing standard.
- **Combining stations or pollutants too early.** A network-level metric may conceal gaps in an individual series.
- **Using geographic degrees for distance or area.** Reproject appropriately before metric calculations.
- **Confusing station presence with regional representativeness.** Spatial coverage metrics describe geometry, not exposure or representativeness.
- **Comparing percentages without denominators.** Show valid and expected counts with the percentage.
- **Discarding failed periods.** Retain incomplete periods in output and identify them as such.

## Verification and quality checks

Before accepting results:

1. **Check the denominator.** Confirm expected-slot counts against the schedule, time range, and intended time zone.
2. **Inspect the boundaries.** Verify that the first and last expected timestamps follow the documented interval convention.
3. **Check time alignment.** Review a sample of raw and expected timestamps, including offsets and timestamp conventions.
4. **Check duplicates and off-schedule records.** Investigate unexpected counts instead of treating them as harmless.
5. **Check missing and invalid slots.** Map or list gap periods and confirm that the counts reconcile:
   `expected = missing + observed`, and `observed = valid + invalid` under the function’s slot definitions.
6. **Hand-calculate a small example.** Test known values, missing records, invalid records, duplicates, and off-schedule timestamps.
7. **Test edge cases.** Include an empty expected period, a completely missing series, complete data, and daylight-saving transitions where relevant.
8. **Review group results.** Check per-station and per-pollutant values before reporting network summaries.
9. **Validate spatial operations.** Confirm CRS, geometry validity, coordinate locations, boundary behavior, and plausible area or distance units.
10. **Compare against an independent implementation or provider summary** when available, accounting for differences in schedule and QA rules.

Expected output should make it possible to reproduce the calculation: include the expected count, valid count, missing and invalid counts, completeness percentage, schedule definition, validity rule, grouping fields, time zone, CRS where relevant, and source-data version.

## Assumptions and limits

- Completeness is meaningful only relative to a defensible expected schedule and a stated validity rule.
- A valid observation is not necessarily accurate or representative.
- Temporal completeness does not imply spatial coverage, and spatial coverage does not imply temporal completeness.
- Different schedule definitions, QA policies, timestamp conventions, or regulatory rules can produce different results from the same raw data.
- This skill provides methods for assessing availability; it does not replace pollutant-specific scientific guidance, monitoring-program documentation, or applicable regulatory requirements.