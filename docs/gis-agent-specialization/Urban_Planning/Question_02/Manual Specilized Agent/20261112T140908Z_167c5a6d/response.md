## Bottom line

The supplied files appear to represent two Bronx allocation alternatives—**population-proportional** and **equal-per-neighborhood**—over the same 50 neighborhood-tabulation areas (NTAs). But I could not calculate the size or identify the specific locations of the shifts: the GIS comparison tool requires model-created capacity-scenario artifacts, and these supplied layers were not accepted as such. I therefore can describe the expected geographic difference, but not claim which Bronx neighborhoods gain or lose how many units.

## What the available data supports

- **Jurisdiction and geography:** Bronx, New York City, represented by 50 2020 NTA polygons.
- **Decision stage and objective:** Exploratory scenario comparison—testing how an allocation rule changes the neighborhood distribution of hypothetical units. This is not a finding about adopted policy or development entitlement.
- The two allocation layers each contain 50 multipolygons, use **EPSG:4326**, and share the same reported extent and fields, including `estimated_residents` and `hypothetical_new_units`. Geometry/key validation passed with no blocking issues.
- The layers and scenario-definition CSV have **no documented source, custodian, license, or valid-time metadata**. The demographic vintage is also not documented. Nine records have null `older_adult_share_pct`; that field is not needed for this comparison.

## Geographic implication of the allocation rules

If the supplied layers implement their stated rules:

- **Population-proportional allocation** directs more of the total to NTAs with more residents; the allocation per resident should be relatively similar across areas, subject to rounding and the exact method.
- **Equal-per-neighborhood allocation** gives each of the 50 NTAs the same nominal number of units. Relative to the population-proportional case, that generally shifts units toward less-populated NTAs and away from more-populated NTAs, and produces higher units per resident in smaller-population areas.

That is a rule-level implication, **not a verified description of the specific Bronx shifts**. The available results do not establish which NTAs change most, the unit totals, or the change in concentration.

## Needed for a quantified sensitivity result

Please provide the scenarios as accepted capacity-scenario artifacts, or a readable table keyed by `nta2020` with each scenario’s unit count and its total. Then the comparison can report per-NTA unit differences, rank changes, per-resident rates, and concentration changes. The effective policy date was not supplied; the scenario analysis should remain illustrative until the source vintages, allocation method, and relevant municipal policy are independently reviewed.
