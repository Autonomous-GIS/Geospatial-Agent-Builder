## Summary

I treated each **NTA neighborhood polygon** as the unit of analysis and counted school **records** whose points fall inside it. I then calculated records per 10,000 residents using `total_population_estimate`. This describes the geographic distribution of the supplied records—not the number of distinct campuses, school seats, or accessible services.

| Borough | School records in source | NTAs | NTAs with ≥1 assigned record | NTAs with none | NTAs missing population denominator |
|---|---:|---:|---:|---:|---:|
| Brooklyn | 600 | 69 | 56 (81.2%) | 13 | 14 |
| Queens | 408 | 82 | 59 (72.0%) | 23 | 19 |

The per-neighborhood rate maps show the geographic differences in records relative to estimated population. The rate is **not calculable** for neighborhoods with missing or invalid population denominators. The available tool results do not provide neighborhood rate ranges or a borough-wide population-weighted comparison, so I’m not assigning specific high/low clusters or quoting a borough-wide per-capita rate.

### Geographic previews and derived data

- **Brooklyn rate preview:** [preview PNG](/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Spatial_Analysis/Question_03/Manual%20Specilized%20Agent/20261112T142304Z_8ab56671/artifacts/spatial_run_08fb4487b261/preview_c72ed935.png)  
  Derived rate layer: D0007, `/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Spatial_Analysis/Question_03/Manual Specilized Agent/20261112T142304Z_8ab56671/artifacts/spatial_run_08fb4487b261/rate_0e377625.gpkg`
- **Queens rate preview:** [preview PNG](/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Spatial_Analysis/Question_03/Manual%20Specilized%20Agent/20261112T142304Z_8ab56671/artifacts/spatial_run_08fb4487b261/preview_43fceda3.png)  
  Derived rate layer: D0008, `/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Spatial_Analysis/Question_03/Manual Specilized Agent/20261112T142304Z_8ab56671/artifacts/spatial_run_08fb4487b261/rate_6443993a.gpkg`

The previews color NTA polygons by calculated records per 10,000 estimated residents. They are local analytical previews, not publication-ready maps or QA certificates.

## Interpretation and limits

- **Co-located records matter.** Geometry validation flagged 180 repeated school-point geometries in Brooklyn and 67 in Queens. These may include separate records at a shared location; they are not automatically errors. Because the analysis counts records, co-located records contribute multiple counts and can raise the neighborhood rate without representing multiple separate campuses. The spatial joins also flagged 54 Brooklyn and 57 Queens many-to-many matches; those flags warrant review rather than deduplication by assumption.
- **A record rate is not capacity.** There are no enrollment, seat, grade-level, utilization, or facility-capacity measures here. A higher rate therefore does not establish more places available to children.
- **A neighborhood count is not accessibility.** This is a point-in-polygon distribution, not a measure of routes, travel distance, travel time, barriers, or eligibility. It cannot show how easily residents can reach a school.
- **Population coverage is incomplete.** Population estimates are null in 14 Brooklyn and 19 Queens NTAs. Rates for those neighborhoods are unavailable, not zero. The point-in-polygon `contains` rule can also leave a point exactly on a polygon boundary unassigned.
- **Neighborhood rates have scale and interpretation limits.** NTA averages can mask within-neighborhood differences (MAUP), and neighborhood-level relationships should not be treated as individual-level conclusions (ecological fallacy). No causal claim follows from this comparison.
- **Time and provenance are unresolved.** The population layers use NTA2020 geography, but the records’ source date, population estimate reference period, positional accuracy, provenance, and licensing were not independently verified. Temporal mismatch could change the comparison.

For a stronger service-planning assessment, verify record dates and definitions, distinguish shared-site records from unique campuses, obtain enrollment or capacity data, and analyze access with an appropriate validated network and travel-cost model. The present results are provisional and should be reviewed before consequential decisions.
