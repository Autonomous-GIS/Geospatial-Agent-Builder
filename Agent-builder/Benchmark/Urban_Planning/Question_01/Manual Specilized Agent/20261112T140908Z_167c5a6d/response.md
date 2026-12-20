## What can be stated from the supplied data

**Study area:** Bronx, New York City, represented by 50 NTA2020 polygons.  
**Effective policy date:** Not supplied or verified; these figures should not be read as an allocation under an effective city policy.  
**Decision stage and objective:** Exploratory, pre-decisional comparison of hypothetical ways to distribute 12,000 units—not a capacity or zoning analysis.

The local files include two 50-neighborhood allocation layers, one labeled as an equal-NTA allocation and one as population-allocated. Their geometries and `nta2020` keys passed validation. **The available inspection returned schemas and row counts, but not the neighborhood-level allocation values**, so I cannot responsibly name the largest- or smallest-share neighborhoods in the population-based scenario.

- **Equal-NTA allocation:** If all 50 NTAs receive an equal portion of the stated 12,000 units, every NTA is tied: **240 units, or 2% of the total, each**. There is no single largest or smallest neighborhood under this rule.
- **Population-based allocation:** Its largest and smallest shares would depend on the neighborhood population weights used. The available results do not show those weights or allocation values, so the neighborhoods cannot be ranked here.

## Which rule fits which objective?

- **Equal units per NTA** is defensible if the explicit objective is *equal allocation to each statistical neighborhood*. It does not mean equal units per resident, equal need, or equal development opportunity.
- **Population-proportional allocation** is defensible if the explicit objective is *to distribute units in proportion to estimated current population*. It does not establish where housing is most needed or feasible, and it may carry forward existing population patterns.

Neither rule is inherently the right planning choice; the choice depends on the stated objective. A fuller comparison should make that objective explicit and consider additional scenarios and distributional tradeoffs.

## Data limits and interpretation

The allocation layers are in **EPSG:4326** and contain 50 multipolygons each. Source, custodian, license, and valid-time metadata are missing; the population estimates’ source and vintage are not documented. The boundary fields identify NTA2020 geography, but that does **not** establish the vintage of the population data or allocation assumptions. Nine records have null values for `older_adult_share_pct`.

These hypothetical estimates cannot establish legal zoning status, buildable capacity, entitlement, permit likelihood, financial feasibility, housing need, infrastructure readiness, or likely effects on rents, displacement, or communities. They are not a property valuation or an adopted policy. Neighborhood-level results also depend on using these NTA boundaries and should receive municipal and public review.

To name the largest and smallest neighborhoods in the population-based case, I would need the allocation values (or the population and rule values used to calculate them) for each `nta2020`.
