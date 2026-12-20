Created and validated the three deliverables:

- [Two-band intensity GeoTIFF](sandbox:/tmp/gis_run_9hy5xyt4/workspace/harris_hospital_intensity.tif) — 5 km and 15 km Gaussian KDE surfaces, in recorded hospital locations per km².
- [Scale sensitivity CSV](sandbox:/tmp/gis_run_9hy5xyt4/workspace/scale_sensitivity.csv)
- [Methods and interpretation](sandbox:/tmp/gis_run_9hy5xyt4/workspace/methods.md)

The analysis covers Harris County and its seven neighboring Texas counties, using 149 recorded locations, including records marked closed. The two surfaces show similar broad patterns (cell-value Pearson correlation 0.771), but their top-decile areas overlap only partially (Jaccard 0.383). These are descriptive KDE results, not a significance test; methods and limitations are detailed in `methods.md`.