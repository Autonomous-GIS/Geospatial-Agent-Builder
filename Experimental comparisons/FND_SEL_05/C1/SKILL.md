# Hospital accessibility and service-capacity indicators

Reusable knowledge for a Python GIS agent. This skill covers a general specialty, not a particular question, dataset or location. Select methods according to the objective, available evidence and uncertainty.

## Domain knowledge
Hospital location, facility count and recorded bed capacity represent different dimensions of service provision. Nearby does not necessarily mean affordable, eligible or reachable. Unknown capacity is distinct from zero capacity.

## Geographic reasoning
Consider whether the objective concerns closeness, number of choices or potential supply relative to demand. Origins are approximations of residents, and administrative borders do not normally block travel.

## Method selection
Nearest-facility distance is useful for basic proximity; nearby counts describe choices; capacity-weighted indicators are appropriate only if recorded capacities are meaningful. Compare plausible definitions before interpreting rankings.

## Python tools and resources
GeoPandas and Shapely for spatial matching; PyProj for distance in suitable units; pandas for capacity and population rates. Use network routing only with an appropriate network.

## Domain safeguards
Do not count a repeated coordinate as proof of a duplicate hospital, replace missing beds with zero or describe a radius as a measured travel time.

## Adaptive validation and interpretation
Check facility eligibility, distance units, missing capacity and origin-to-site multiplicity. Describe what each indicator supports and test sensitivity to a different measure.

Use relevant sections flexibly; disclose assumptions and explain why the result answers the geographic question. This skill was authored from internal model knowledge only, without external research or citations.
