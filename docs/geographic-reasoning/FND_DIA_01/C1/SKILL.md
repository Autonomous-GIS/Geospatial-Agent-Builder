# Python GIS Skill: Ranking Demographic Estimates

## Purpose

Use this skill to rank geographic areas by demographic estimates and produce results that are statistically, geographically, and analytically defensible.

The task may involve ranking:

- Counts, such as population or households
- Rates or proportions, such as the share of residents under age 18
- Changes over time, such as population growth
- Composite measures built from multiple indicators
- Estimates accompanied by uncertainty, such as American Community Survey (ACS) estimates and margins of error

A ranking is only meaningful when the measure, geography, time period, denominator, uncertainty, and ranking direction are clear.

## Core principles

1. **Define the question before ranking.** “Largest population,” “highest percentage,” and “greatest increase” are different questions.
2. **Keep estimates comparable.** Confirm consistent definitions, time periods, geographic boundaries, and population universes.
3. **Use the right denominator.** A large count is not necessarily a high rate.
4. **Treat uncertainty as part of the result.** Do not present uncertain estimates as exact measurements.
5. **Prefer geographic identifiers to spatial overlays.** Join by stable geographic IDs when available.
6. **Document every ranking choice.** Include direction, tie policy, missing-data treatment, and any transformations.
7. **Do not imply more precision than the source supports.** A numeric rank is an ordering, not a measure of substantive difference.

---

## 1. Define the ranking question

Before processing data, establish:

- **Indicator:** What quantity is being ranked?
- **Geographic unit:** For example, counties, census tracts, school districts, or service areas.
- **Universe:** Which population or entities are included in the estimate?
- **Time:** Which year, release, or multi-year period does the estimate represent?
- **Direction:** Should the highest or lowest values rank first?
- **Metric:** Count, rate, change, standardized rate, or composite score?
- **Uncertainty:** Is a margin of error (MOE), standard error, confidence interval, or other uncertainty measure available?
- **Coverage:** Should areas with missing values be excluded, shown without a rank, or handled by a documented imputation method?
- **Purpose:** Is the ranking descriptive, operational, exploratory, or intended to support a consequential decision?

If the user’s question is ambiguous, clarify it or state the interpretation used.

### Translate questions into metrics

| Question | Suitable metric | Important qualification |
|---|---|---|
| Which areas have the most residents? | Population count | Favors large areas; not a per-capita comparison |
| Which areas have the highest share of residents in a group? | Group count / relevant population | Define the denominator and population universe |
| Which areas added the most residents? | Current count − baseline count | Measures absolute change |
| Which areas grew fastest? | Percentage change | Baseline must be positive and comparable |
| Which areas have the highest age-adjusted outcome rate? | Directly age-standardized rate | Requires age-specific rates and a common standard population |
| Which areas have the greatest combined need? | Explicitly designed composite measure | Requires defensible indicators, direction, scaling, and weights |

---

## 2. Understand the estimate and its geography

### Counts, rates, and proportions

- **Count:** An estimated number of people, households, or events. Counts are useful for workload and total service demand.
- **Rate or proportion:** A count divided by a relevant denominator, often multiplied by 100 or 1,000. Rates support comparisons between populations of different sizes.
- **Percentage-point change:** The difference between two percentages, such as 24% − 20% = 4 percentage points.
- **Percentage change:** Relative change between two counts or rates. For counts, calculate only when the baseline is positive and definitions are comparable.
- **Standardized rate:** A rate adjusted to a common population distribution, often needed when age structure differs substantially among areas.

A high count does not imply a high rate. Report both if the analysis needs to show total volume and relative prevalence.

### Geography and vintage

Confirm that the data and boundaries refer to compatible geographies and vintages. Census geographies and other administrative boundaries can change over time. A change in a geographic identifier or boundary can make apparent time-series change incomparable.

Useful checks:

- Record the source, release, estimate period, geography type, geographic identifiers, and boundary vintage.
- Check for geographic changes, splits, consolidations, or unmatched areas.
- Use an official crosswalk or a documented areal interpolation method if boundaries differ. Do not treat a crosswalk as exact when the underlying populations are not observed at the new boundaries.
- Preserve leading zeros in geographic identifiers. Treat codes such as `06001` as strings, not integers.

### Source-specific details

For ACS data, document whether estimates are from a one-year or five-year product. These products represent different periods and are not interchangeable. ACS estimates commonly include 90% margins of error; check the source metadata for the actual confidence level and definitions.

Do not assume that estimates with similar labels have the same universe, table definition, or reference period. Read the source documentation and table notes.

---

## 3. Prepare and validate the data

A useful working table has one row per geographic area and includes, where available:

- Geographic ID and name
- Estimate
- MOE or standard error
- Denominator estimate and its uncertainty
- Source and release
- Geography and boundary vintage
- Period or year
- Any quality or suppression flags

### Basic checks

- Confirm the geographic ID is unique at the intended reporting level.
- Check for nulls, suppressed values, special codes, and nonnumeric values.
- Check that counts and denominators are plausible and nonnegative where appropriate.
- Confirm that rate denominators are positive.
- Verify that the intended ranking field is numeric and has the expected units.
- Check row counts before and after joins.
- Review unmatched IDs rather than silently dropping them.
- Look for duplicated areas caused by joining a one-to-many table to a geographic layer.

Missing or suppressed estimates should not be converted to zero unless the source explicitly defines them as zero.

---

## 4. Calculate metrics correctly

### Rates and proportions

For numerator \(N\), denominator \(D\), and scale factor \(k\):

\[
R = \frac{N}{D} \times k
\]

Examples of \(k\) include 100 for a percentage or 1,000 for a rate per thousand.

Requirements:

- Use a denominator that corresponds to the numerator’s population universe.
- Do not divide by zero or a missing denominator.
- Keep the numerator and denominator geography, period, and definitions aligned.
- Label the output with its scale, such as “percent” or “per 1,000.”

### Changes over time

For comparable estimates \(E_0\) and \(E_1\):

\[
\text{Absolute change} = E_1 - E_0
\]

\[
\text{Percentage change} = \frac{E_1 - E_0}{E_0} \times 100
\]

Percentage change is undefined when \(E_0 = 0\), and can be misleading when the baseline is small. Clearly state the periods being compared. For rates, distinguish percentage-point change from percent change.

### Age adjustment

When age composition differs materially across areas and age strongly affects the outcome, consider direct age standardization:

\[
R_{\text{std}} = \sum_a w_a r_a
\]

where \(r_a\) is the area-specific rate for age group \(a\), and \(w_a\) is the share of a common standard population in that age group. The weights should sum to 1. Use the same standard population for all areas and document it.

Do not age-adjust without suitable age-specific numerator and denominator data. Standardization changes the interpretation: the result is a comparison under a common age distribution, not the observed crude rate.

---

## 5. Rank values

### Ranking direction and ties

For high-to-low ranking, the largest value should receive rank 1. For low-to-high ranking, the smallest value should receive rank 1.

Choose a tie method deliberately:

- **Competition (`min`):** tied values share the best rank; the next rank is skipped (1, 1, 3).
- **Dense (`dense`):** tied values share a rank; the next rank is consecutive (1, 1, 2).
- **Average (`average`):** tied values receive the average of the ranks they occupy.
- **Ordinal (`first`):** assigns unique ranks based on row order; generally avoid unless a deterministic secondary sort is part of the stated method.

Use unrounded estimates for ranking. Round only for display. Ranking rounded values can create or conceal ties.

### Reusable pandas implementation

```python
import pandas as pd

def add_rank(
    df: pd.DataFrame,
    value_col: str,
    rank_col: str = "rank",
    *,
    ascending: bool = False,
    tie_method: str = "min",
) -> pd.DataFrame:
    """Return a copy with rank 1 assigned to the first value in the chosen order."""
    if value_col not in df.columns:
        raise KeyError(f"Missing ranking column: {value_col}")

    result = df.copy()
    values = pd.to_numeric(result[value_col], errors="coerce")

    result[rank_col] = values.rank(
        ascending=ascending,
        method=tie_method,
        na_option="keep",
    )

    result[rank_col] = result[rank_col].astype("Int64") \
        if tie_method in {"min", "dense", "first"} else result[rank_col]
    return result
```

For a high-to-low ranking, use `ascending=False`. For a low-to-high ranking, use `ascending=True`. Average ranks may be fractional, so do not cast them to integers.

If a deterministic display order is needed for tied values, sort by a documented secondary key such as geographic ID. A secondary display sort should not be mistaken for a substantive distinction between tied estimates.

---

## 6. Account for uncertainty

### Margins of error

An MOE is not a standard error. For an estimate with a 90% MOE, a common approximation is:

\[
SE \approx \frac{MOE}{1.645}
\]

Use the confidence level associated with the source. For a different confidence level, use the appropriate normal critical value, or follow the source’s prescribed method.

An MOE describes uncertainty in an estimate; it does not say that the estimate is wrong by exactly that amount. Report it alongside the estimate when relevant.

### Comparing two estimates

For two independent estimates \(E_1\) and \(E_2\), an approximate MOE for their difference is:

\[
MOE_{\Delta} \approx \sqrt{MOE_1^2 + MOE_2^2}
\]

This approximation assumes independence and the same confidence level for both MOEs. It may be inappropriate when estimates share sampled respondents, overlap geographically, or otherwise have correlated errors. Use source-specific guidance when available.

Do not conclude that two areas are meaningfully different merely because their point estimates have different ranks. Overlapping individual confidence intervals are not, by themselves, a definitive test of whether the difference is significant. Use a method suited to the source and comparison.

### Ratios and rates with uncertainty

A rate’s uncertainty generally depends on both numerator and denominator uncertainty, as well as their covariance. Do not rank rates as if their denominators were exact when the uncertainty matters. Prefer source-provided rate estimates and uncertainty measures, or apply a documented method appropriate to the data and assumptions.

### Uncertainty-aware ranking

When uncertainty is central to the decision, report more than a single point-estimate rank. Options include:

- Estimate, MOE or confidence interval, and point-estimate rank
- Pairwise comparisons under an appropriate statistical method
- A simulation-based rank distribution or probability of being in the top \(k\)
- Groups or tiers where the data do not support a precise ordering

A simple Monte Carlo ranking may draw simulated estimates from approximate sampling distributions, rank each draw, then summarize each area’s rank distribution. This is an approximation, not an automatic correction for uncertainty.

If using simulation:

1. Convert MOEs to standard errors using the correct confidence level.
2. State the distributional assumption.
3. Address physical bounds, such as nonnegative counts or rates between 0 and 1, with a suitable model or explicitly justified approximation.
4. Account for correlations when possible. Independent simulations can misstate ranking uncertainty for related estimates.
5. Report simulation settings and summarize rank probabilities or intervals, not just one simulated rank.
6. Do not present a simulation as source-provided certainty.

---

## 7. Create composite rankings carefully

A composite score can summarize several indicators, but it introduces methodological choices that may dominate the result.

Before combining indicators:

1. Ensure indicators have compatible geographic coverage and periods.
2. Decide whether each indicator represents a need, resource, risk, or outcome.
3. Orient indicators consistently so that higher values have a consistent interpretation.
4. Choose and document a scaling method, such as z-scores or min-max scaling.
5. Choose and justify weights. Equal weights are still a weighting decision.
6. Decide how missing indicators are handled. Do not silently rescale weights for areas with different available inputs.
7. Test sensitivity to plausible alternative weights, scaling choices, and missing-data rules.

Avoid combining raw counts with percentages without a defensible normalization. Avoid treating rank positions themselves as equally spaced measurements unless that assumption is justified. Consider publishing component indicators alongside the composite score so users can understand what drives it.

A composite rank is not a direct measure of an underlying “true” quantity. It is the result of the chosen indicators, transformations, weights, and missing-data rules.

---

## 8. GIS joins and spatial handling

### Prefer identifier joins

When the data and boundaries share a reliable geographic ID, join on that ID rather than performing a spatial join. Before joining:

- Normalize IDs as strings.
- Preserve leading zeros.
- Confirm the geographic level and vintage.
- Check uniqueness on both sides.
- Compare unmatched IDs and row counts after the join.

### Use spatial joins only when appropriate

A spatial join is appropriate when the relationship is genuinely spatial and there is no authoritative matching ID, such as assigning points to polygons. It can produce ambiguous results for points on boundaries, overlapping polygons, or multiple matches.

For spatial workflows:

- Inspect and repair invalid geometries only with a documented method.
- Confirm the coordinate reference system (CRS).
- Use an appropriate projected CRS for area, distance, or area-weighted calculations.
- Check boundary alignment and overlay artifacts.
- Record the spatial assignment rule, such as `within`, `intersects`, nearest feature, or greatest overlap.

### Aggregate estimates across areas

Do not average area-level percentages to obtain a combined percentage unless the denominators are equal or a weighted mean is specifically intended.

For a combined rate, generally aggregate compatible numerators and denominators, then recompute:

\[
R_{\text{combined}} =
\frac{\sum_i N_i}{\sum_i D_i} \times k
\]

However, aggregating published estimates and MOEs can require source-specific variance methods. For ACS estimates, use the applicable Census Bureau guidance and account for covariance where required. Do not sum or average MOEs directly.

### Area-weighted interpolation

Area weighting assumes population or activity is distributed uniformly within each source polygon. This is often a poor assumption, especially for irregular or large polygons. Prefer population-weighted, dasymetric, or other appropriate methods when suitable ancillary data exist, and clearly state the assumptions and limitations.

---

## 9. Implementation outline

A robust workflow is:

1. **Clarify the metric and question.**
2. **Acquire estimates, uncertainty fields, metadata, and matching boundaries.**
3. **Record source, period, geography, universe, and vintage.**
4. **Normalize and validate geographic IDs.**
5. **Check duplicates, missing values, suppression codes, units, and plausible ranges.**
6. **Calculate rates, changes, or standardized metrics using aligned inputs.**
7. **Assess uncertainty and whether an exact ordering is supportable.**
8. **Rank using a declared direction and tie method.**
9. **Join results to geometry and verify the join.**
10. **Map and tabulate results, preserving estimates and uncertainty.**
11. **Document assumptions, exclusions, and limitations.**
12. **Run the verification checks below before delivery.**

### Example metric and ranking

```python
import numpy as np
import pandas as pd

# Expected columns: GEOID, group_est, population_est
work = df.copy()

for col in ["group_est", "population_est"]:
    work[col] = pd.to_numeric(work[col], errors="coerce")

# A rate is undefined when the denominator is missing or nonpositive.
valid_denominator = work["population_est"].gt(0)
work["group_percent"] = np.nan
work.loc[valid_denominator, "group_percent"] = (
    100 * work.loc[valid_denominator, "group_est"]
    / work.loc[valid_denominator, "population_est"]
)

# Rank unrounded estimates, high to low. Missing rates remain unranked.
work["rank"] = work["group_percent"].rank(
    ascending=False,
    method="min",
    na_option="keep",
).astype("Int64")
```

This example assumes numerator and denominator have compatible definitions, periods, geographies, and universes. It does not calculate uncertainty for the rate.

---

## 10. Common errors and how to avoid them

| Error | Why it matters | Prevention |
|---|---|---|
| Ranking counts when the question concerns prevalence | Large areas tend to dominate | Use an appropriate denominator and label counts separately |
| Using the wrong denominator | Produces an invalid rate | Confirm the numerator’s universe and use a matching denominator |
| Averaging percentages to calculate an overall percentage | Gives small and large areas equal weight | Sum compatible numerators and denominators, then recalculate |
| Treating an MOE as a standard error | Misstates uncertainty | Convert using the source’s confidence level |
| Ignoring MOEs or suppressions | Creates false precision or misleading ranks | Preserve quality fields and apply source guidance |
| Ranking rounded values | Creates artificial ties or changes order | Rank full-precision values; round only for display |
| Mixing estimate periods or boundary vintages | Makes areas or years incomparable | Align definitions, periods, and geographies |
| Losing leading zeros in IDs | Causes failed or incorrect joins | Store IDs as strings and validate joins |
| Joining on names alone | Names may be duplicated or inconsistent | Join using stable geographic IDs |
| Summing MOEs directly | MOEs do not generally add linearly | Apply the source’s variance or aggregation method |
| Using raw counts in a composite without normalization | Counts may overwhelm other indicators | Choose a defensible scaling and weighting method |
| Treating a point-estimate rank as proof of meaningful difference | Small differences may be within uncertainty | Show uncertainty and use appropriate comparisons |
| Silently dropping missing areas | Hides coverage problems | Report exclusions and missingness by area |
| Using a spatial join without checking multiple matches | Can duplicate or misassign records | Inspect match counts and define the spatial rule |
| Area-weighting counts without acknowledging assumptions | Assumes uniform distribution within polygons | Use better ancillary data or explain the limitation |

---

## 11. Verification and quality assurance

### Numerical verification

- Recalculate a sample of rates, changes, and ranks independently.
- Confirm the ranking direction: the first-ranked area has the largest or smallest value as intended.
- Confirm ranks are assigned from unrounded values.
- Check the stated tie rule against actual ties.
- Verify that missing values remain unranked.
- Check rates against plausible bounds; investigate values outside expected ranges.
- Confirm every rate uses the correct denominator and scale factor.
- Check that percentage change is not calculated for a zero or missing baseline.

### Table and join verification

- Confirm the geographic ID is unique in the final table at the intended level.
- Compare the expected, input, and output row counts.
- List unmatched IDs and investigate them.
- Check for duplicate geometries or repeated estimates after joins.
- Confirm CRS consistency and geometry validity for spatial operations.
- Ensure no identifier was converted to a number or stripped of leading zeros.

### Uncertainty verification

- Confirm the MOE confidence level and conversion factor.
- Ensure uncertainty fields correspond to the same estimates and periods.
- State independence or covariance assumptions in comparisons and simulations.
- Check that reported rank certainty is not stronger than the method supports.
- Where rankings are close or decisions are consequential, examine alternative methods or uncertainty-aware summaries.

### Map verification

- Confirm map colors reflect the intended ranking direction.
- Use a legend that identifies the mapped metric, units, and period.
- Distinguish missing or suppressed data from zero and from low values.
- Check that the map uses the intended geography and boundary vintage.
- Compare a few mapped areas with the ranking table to confirm the join and symbology.

### Reproducibility

Save or provide:

- Source citations and access dates
- Data release, periods, geography type, and boundary vintage
- Code or a clear calculation specification
- Join keys and spatial assignment rules
- Exclusions, missing-data rules, tie policy, and ranking direction
- Metric definitions and units
- Uncertainty method and assumptions
- Software and relevant package versions when reproducibility requires them

---

## 12. Expected deliverables

A useful demographic ranking output normally includes:

1. **A ranking table** with geographic ID, name, estimate, metric, rank, and uncertainty where available.
2. **A map** joined to the matching geographic boundaries, with missing or suppressed values shown distinctly.
3. **A methods note** stating the source, period, universe, geography, metric, rank direction, tie method, uncertainty treatment, and exclusions.
4. **A limitations note** addressing comparability, uncertainty, small populations, boundary changes, and any spatial allocation assumptions.
5. **Verification evidence** such as row-count checks, join diagnostics, and validation results.

The result should make clear whether it ranks estimated totals, rates, changes, or composite scores—and should not imply that small rank differences represent meaningful demographic differences unless the analysis supports that conclusion.