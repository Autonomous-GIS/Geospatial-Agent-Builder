Completed the estimates for **27 recorded OPEN hospitals** in Travis County.

- [hospital_road_context.csv](sandbox:/tmp/gis_run_g2q66f5d/workspace/hospital_road_context.csv)
- [methods.md](sandbox:/tmp/gis_run_g2q66f5d/workspace/methods.md)

Because neighborhood scales weren’t specified, I used **1 km and 5 km radius** circles. Median mapped road length was **37.54 km** at 1 km and **889.14 km** at 5 km. Median density was **11.95** and **11.32 km/km²**, respectively; 5-km density was lower for 17 hospitals. These describe mapped linework per area, not travel access or connectivity.

The calculation includes all road-layer line features, with no class filtering or deduplication. Exact coincident geometries were found and retained because the inputs don’t establish whether they are duplicates or distinct routes; this may affect some estimates. Source dates and completeness are also unspecified. These limitations and the QA details are in `methods.md`.
