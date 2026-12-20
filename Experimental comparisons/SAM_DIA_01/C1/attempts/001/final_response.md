Created both deliverables:

- [tract_road_method_comparison.csv](sandbox:/tmp/gis_run_ds5aaoom/workspace/tract_road_method_comparison.csv)
- [audit.md](sandbox:/tmp/gis_run_ds5aaoom/workspace/audit.md)

The three approaches allocate the same **6,582.460 km** of road features that intersect a tract, but distribute length differently: midpoint assignment changes more than 5% of the baseline in 31 of 41 tracts; maximum-overlap assignment does so in 30. The audit documents the methods and assumptions, including an important coverage caveat: **222 county-clipped road features totaling 114.223 km did not intersect any supplied tract polygon** and were left unassigned.