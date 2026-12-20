The broad pattern is **robust**: global Moran’s I was positive under both Queen contiguity (0.3255) and the symmetrized 4-nearest-centroid definition (0.3718), with permutation p ≤ 0.0001 for each. The local pattern is **partly robust**: 16 of the 33 tracts significant under either definition were significant under both with the same quadrant. The low-low count was more sensitive to the neighborhood definition: 23 under Queen versus 10 under 4-nearest-centroid.

- [Download `travis_clustering_robustness.csv`](sandbox:/tmp/gis_run_xwxgt_9l/workspace/travis_clustering_robustness.csv)
- [Read `interpretation.md`](sandbox:/tmp/gis_run_xwxgt_9l/workspace/interpretation.md)

The analysis used poverty-universe counts to calculate tract poverty rates. One tract with a zero denominator was excluded from the spatial analysis and retained in the CSV with an exclusion flag. The input files do not specify the ACS estimate vintage, and ACS sampling uncertainty was not modeled.
