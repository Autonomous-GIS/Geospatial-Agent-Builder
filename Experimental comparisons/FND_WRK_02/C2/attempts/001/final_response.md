I treated **estimated poverty** as the tract poverty rate—`below_poverty_est / poverty_universe_est`—so tracts are compared by prevalence rather than raw counts. On that basis, **14 of 41** tracts are strictly above both medians: **8.6606%** for poverty rate and **36.8657%** for developed-land share.

Selected GEOIDs: `42027010300`, `42027011101`, `42027011301`, `42027011302`, `42027011401`, `42027011503`, `42027011504`, `42027012000`, `42027012100`, `42027012300`, `42027012400`, `42027012500`, `42027012600`, `42027012800`.

- [tract_joint_screen.csv](sandbox:/tmp/gis_run_3f21567y/workspace/tract_joint_screen.csv)
- [tract_joint_screen.gpkg](sandbox:/tmp/gis_run_3f21567y/workspace/tract_joint_screen.gpkg)
- [methods.md](sandbox:/tmp/gis_run_3f21567y/workspace/methods.md)

Both data files contain all 41 tracts, with measures and screening flags. One tract has a zero poverty-universe denominator and is marked indeterminate for poverty. The supplied files lack the ACS vintage and land-cover date/legend; the methods note documents these limitations and the land-cover class-code assumption.
