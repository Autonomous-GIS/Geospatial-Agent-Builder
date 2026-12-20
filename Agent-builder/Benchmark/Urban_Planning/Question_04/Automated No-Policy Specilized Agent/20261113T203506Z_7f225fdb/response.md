## Planning question and decision context

The scenario table specifies **12,000 hypothetical units** for the population-proportional scenario. The draft allocation does not match that total. I compared it with both the scenario specification and the supplied neighborhood layers.

## Data and key gaps

The scenario table specifies that the population-proportional allocation uses estimated population described as **area-weighted 2024 ACS**. The population layer has 50 features, including **49 BX-coded NTAs and QN0151, a Queens-coded NTA**. The layer’s `estimated_residents` field sums to 1,404,779 across all 50 features and 1,401,829 across the BX-coded features alone.

The files do not provide metadata to independently verify the population estimates’ source or processing. The recommendation below treats the scenario description and supplied estimates as the intended basis for allocation.

## Method and assumptions

I compared the table total against the draft and reference allocation totals; matched NTA identifiers one-to-one; and checked the population values and geometries across the two layers. The draft and reference layers have the same 50 identifiers and matching geometries. I then recalculated population-proportional shares for BX-coded NTAs only, and separately produced whole-unit counts using largest-remainder apportionment.

## Results or recommended analytical steps

- The draft sums to **14,400**, or **2,400 above** the stated total. Every positive allocation in the draft is exactly **1.2 times** its value in the reference layer. This establishes a uniform 20% excess; the supplied files do not establish how it was introduced.
- The reference layer sums to 12,000, but includes QN0151 with 2,950 estimated residents and about 25.2 allocated units. Excluding that feature without recalculating would leave about **11,974.8** units assigned to Bronx NTAs.
- **Recommended Bronx-only correction:** preserve the population-proportional rule, exclude QN0151, and renormalize shares across the 49 BX-coded NTAs. The corrected fractional shares sum to 12,000 within floating-point tolerance; the separate integer counts sum **exactly to 12,000**. For example, BX0901 receives 580.975 fractional units, or 581 in the integer apportionment.

The equal-per-NTA scenario should also use the Bronx NTAs only if it is applied to the Bronx. The supplied layer contains 49 BX-coded NTAs, not 50 Bronx NTAs.

Corrected deliverables in `Workspace/`:

- `bronx_housing_population_allocation_corrected.gpkg` — corrected Bronx-only layer. `hypothetical_new_units` contains the corrected fractional shares; `corrected_integer_units` contains whole-unit counts; `source_population_allocation_units` preserves the original reference-layer allocation.
- `bronx_housing_population_allocation_corrected.csv` — corresponding attribute table.

The corrected layer retains the source CRS (EPSG:4326) and geometries. Validation confirmed 49 unique BX-coded features, valid geometries, a corrected fractional total of 11,999.999999999998 due to floating-point representation, and an integer total of exactly 12,000.

## Sensitivity, equity, and uncertainty considerations

The integer apportionment preserves the proportional pattern but rounds individual neighborhood counts. The scenario is illustrative: proportional allocation by estimated population is not a measure of housing capacity, feasibility, or necessarily need or equity. If QN0151 was intentionally within the intended allocation area, a different scope should be documented; simply scaling the 50-feature draft by 5/6 would retain that broader geography, not produce a Bronx-only allocation.

## Planning interpretation and limitations

For a report explicitly about **Bronx NTAs**, the defensible correction is to remove the 1.2 inflation **and** calculate the 12,000-unit distribution over Bronx NTAs alone. The files establish the arithmetic discrepancy and the QN-coded feature; they do not explain the draft’s multiplier or independently validate the population data.
