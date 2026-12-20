## Deliverables

- [Hospital intensity GeoTIFF](sandbox:/tmp/gis_run_3nd1jyz6/workspace/harris_hospital_intensity.tif) — two bands, for 5 km and 15 km Gaussian smoothing scales; projected in EPSG:26915 at 500 m cells.
- [Scale sensitivity results](sandbox:/tmp/gis_run_3nd1jyz6/workspace/scale_sensitivity.csv)
- [Methods, assumptions and limitations](sandbox:/tmp/gis_run_3nd1jyz6/workspace/methods.md)

## Findings

The 5 km surface has a sharper peak: **0.166 recorded locations/km²**, versus **0.0376 locations/km²** at 15 km. The peak shifts about **3.2 km** between scales; both peaks are inside Harris County. Across valid raster cells, the surfaces have Pearson correlation **0.755** and Spearman correlation **0.834**. Their top-decile areas overlap by a Jaccard index of **0.275**, indicating that the broad patterns are related but the highest-intensity areas depend on smoothing scale.

The mapped window is Harris County plus a 25 km buffer. There are **143 records** within that window; **163** nearby records contribute to the smoothed surfaces. All statuses were included, including closed facilities. The supplied data has no date or completeness information, so the map describes recorded locations—not necessarily currently operating hospitals, population-adjusted access, or service capacity. The methods file documents these limits and the checks performed on the raster and source selection.
