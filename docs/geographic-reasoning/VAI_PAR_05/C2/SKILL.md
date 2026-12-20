# Missing facility-capacity data and indicator uncertainty

> C2 research-supported, reusable GIScience knowledge. Specialty: missing facility-capacity data and indicator uncertainty. Apply only what the task and data justify; never assume any one dataset or study area.

## 1. Domain knowledge
Known bed counts, unknown counts, structural zeros, and facility operating-status attributes have different statistical meanings. A facility count rates sites per person; a recorded bed rate counts registered capacity per person; neither measures current open staffed beds, service eligibility, utilization or travel accessibility.

## 2. Geographic reasoning
Changing inclusion to only OPEN facilities or redefining unknown capacity alters both the numerators and the comparison universe. A sum of known beds divided by population describes recorded known capacity, not a defensible imputation of all beds. Cross-county patients and other service providers can weaken county-attribution interpretations.

## 3. Method selection
Separate facility eligibility scenarios from missing-capacity scenarios. Report counts of known-zero, positive and unknown capacities alongside recorded known-bed totals and population denominators. Where imputation is scientifically justified by an external registry or model, state its basis and uncertainty; otherwise use complete-case and known-coverage comparisons without assuming missing is zero.

## 4. Tools and resources
pandas nullable numeric types and explicit status grouping; GeoPandas for checking facility county assignment; authoritative provider data or licensing registries only if available and validated.

## 5. Domain safeguards
Avoid mixing unknown with zero or summing repeat facility records, assuming 'OPEN' encodes a time-specific operational license, or calling a population rate the probability of receiving care. Report missingness by geography rather than hiding its potential bias.

## 6. Adaptive verification and interpretation
Reconcile record counts and known-bed totals by scenario, audit bad capacities and ambiguous coordinates, compare rankings and explain sensitivity. Keep denominators and geographic vintage aligned, and distinguish policy relevance from verified service accessibility.

## Research provenance
- Peer-reviewed: [Luo & Wang (2003), supply and demand in healthcare access](https://doi.org/10.1068/b29120)
- Peer-reviewed: [Wickham (2014), explicit missingness and tabular grain](https://doi.org/10.18637/jss.v059.i10)
- GitHub implementation: [pandas nullable and grouping primitives](https://github.com/pandas-dev/pandas)
- GIS Stack Exchange practice discussion (non-authoritative): [Coincident facilities do not automatically imply duplicate entities](https://gis.stackexchange.com/questions/339770/qgis-duplicate-labels)

These references support general concepts and implementation choices. Community examples are not scientific validation. The skill must remain useful offline: do not require external calls during question solving.
