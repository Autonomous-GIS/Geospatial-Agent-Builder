## Assessment

The scenario table specifies **12,000 units** for both the population-proportional scenario and the separate equal-per-NTA scenario. The supplied population-allocation layer has **50 unique 2020 Bronx NTAs** and sums to **12,000**. Recomputing allocations from its `estimated_residents` values reproduces that layer exactly; those values sum to **1,404,779**.

The draft also has 50 unique NTAs. Matched by NTA ID, its population values and geometries agree with the supplied population-allocation layer, but **every draft allocation is exactly 1.2 times** the corresponding population-proportional allocation. Its total is **14,400**—2,400 units, or 20%, above the stated total. The mismatch is therefore a uniform scaling error, not a row-count, boundary, or population-join discrepancy.

## Correction

Keep the **population-proportional** scenario and correct each draft value by multiplying it by **5/6**. Equivalently, recompute:

\[
\text{allocation}_i = 12{,}000 \times
\frac{\text{estimated residents}_i}{1{,}404{,}779}
\]

This restores the stated total while retaining the scenario’s population-based distribution. For example, BX0901’s draft allocation of 695.706 becomes a proportional share of 579.755.

For a report requiring whole units, do not round every neighborhood independently. I also prepared a largest-remainder allocation: floor the proportional shares (totaling 11,981), then assign the remaining 19 units to the largest fractional remainders. That produces **exactly 12,000 whole units**.

The equal-per-NTA option is not a correction to the proportional scenario: it would assign **240 units to each of the 50 NTAs**, changing the distribution rule.

## Deliverables and limits

Corrected files are in `Workspace/`:

- `bronx_housing_allocation_corrected.gpkg` — includes the draft values, corrected proportional shares, and whole-unit allocations.
- `bronx_housing_allocation_correction.csv` — neighborhood-level audit table.

The eight NTAs whose supplied `estimated_residents` value is zero receive zero under this formula. The inputs do not establish whether those values represent true zero population or another source-data condition. Likewise, the supplied materials support the arithmetic correction but do not independently validate the underlying population-estimation or area-weighting process. The scenario table labels this as illustrative—not a forecast, zoning determination, or parcel-capacity estimate.
