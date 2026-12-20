## Planning question and decision context

**No.** The two hypothetical allocations do not establish equitable access to public schools. They compare rules for distributing 12,000 modeled housing units—not rules for locating schools, assigning students, or measuring access. The data can support a coarse comparison of school-location counts and estimated neighborhood population, but not a conclusion about who can reach or enroll in a suitable school.

## Data and key gaps

The supplied files describe 50 Bronx NTAs, an area-weighted estimate of **1,404,779 residents** based on 2024 ACS estimates, and **484 school-location records**. NTA boundaries are 2020 vintage. The layers use EPSG:4326. The school inventory’s reference date and public-school status are not documented in its fields, so I treat these as the supplied school-location records, rather than independently verified active public schools.

The population estimate is all-age; the included older-adult share does not measure school-age children. The scenario file labels both allocations illustrative—not forecasts, zoning plans, or parcel-capacity analyses.

## Method and assumptions

I checked the school points against NTA polygons and compared the resulting counts with the supplied NTA school-count field. All 484 points were assigned without duplicates or unmatched records, and the counts agreed. I then compared school locations with estimated residents as a **descriptive proxy only**; it is not a measure of school seats or access.

The population-proportional scenario distributes units in proportion to estimated residents. The equal-per-NTA scenario assigns 240 modeled units to each of 50 NTAs. The proportional scenario’s NTA allocations include fractional modeled units, so neither scenario is a parcel-level or construction-ready allocation.

## Results

School-location counts per 10,000 estimated residents vary substantially. Among the 37 NTAs with at least 10,000 estimated residents, the rate ranges from about **1.05 to 8.73**. For example, Riverdale–Spuyten Duyvil has 5 recorded locations and 47,430 estimated residents; Mott Haven–Port Morris has 35 and 56,600. These differences may be useful for screening, but a point count cannot show whether residents have a nearby seat they are eligible to use.

The allocation rules produce different distributions:

- **Population-proportional:** About **8.54 modeled units per 1,000 existing estimated residents** in each NTA with a positive population estimate. More populous NTAs receive more units.
- **Equal per NTA:** **240 modeled units per NTA**, irrespective of population. Eight NTAs have zero estimated residents; this scenario still assigns each 240 units.

Neither allocation is based on school locations or school need. The proportional rule tracks current all-age population; the equal rule treats every NTA alike despite differences in population. Neither, on its own, demonstrates equitable school access.

## Sensitivity, equity, and uncertainty considerations

Important unmeasured factors include school-age population and projected enrollment from the new housing; household size, occupancy, and likely resident composition; available seats, current enrollment, grade levels, programs, and admissions eligibility; and actual walking or transit routes, travel times, barriers, and safety. The location of housing within each NTA also matters: an NTA-level allocation does not identify where residents or future students would live.

Boundaries can affect area-based comparisons. A school just outside an NTA may be more accessible than one inside it, while one inside may have no available seats or may not serve a particular grade. The school inventory’s date and status are not supplied, adding uncertainty to the location counts.

## Planning interpretation and limitations

Treat these findings as **screening evidence, not an equity determination**. A defensible assessment would first define the equity standard—such as equal travel access or access weighted by student need—then estimate student demand and school capacity and measure eligible access over realistic travel networks. It should also examine conditions within NTAs and test whether priorities change at other spatial scales.

The reproducibility record is saved at `Workspace/skill_task_state.json`.
