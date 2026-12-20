The comparison found **33 of 95** Pinal County tract locations with at least one recorded OPEN hospital within 5 km, and **56** within 10 km. **23 tracts change from zero to positive**; their 10 km counts are 1 for 20 tracts and 2 for 3 tracts. Counts summed across tract rows are 37 at 5 km and 71 at 10 km; those sums can count the same hospital near multiple tracts.

- [results.csv](sandbox:/tmp/gis_run_oc0z7qnm/workspace/results.csv)
- [decision_note.md](sandbox:/tmp/gis_run_oc0z7qnm/workspace/decision_note.md) — under 400 words
- [analysis.py](sandbox:/tmp/gis_run_oc0z7qnm/workspace/analysis.py)

The calculation uses WGS84 ellipsoidal straight-line distances from Census tract internal points, not road travel distances. The supplied hospital inventory covers multiple states; all OPEN records were considered, and the nearest non-Arizona record is about 392 km away. The input files do not establish an observation date, and the hospital coordinate datum is assumed to be WGS84.
