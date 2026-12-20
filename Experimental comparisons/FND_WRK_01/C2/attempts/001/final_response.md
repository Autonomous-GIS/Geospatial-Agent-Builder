**Pierce County ranked highest** by maximum recorded daily-mean PM2.5 in 2024: **76.92 µg/m³** on July 5. The comparison covers the 12 Washington counties with observations.

| Rank | County | Maximum daily mean (µg/m³) | Date |
|---:|---|---:|---|
| 1 | Pierce | 76.92 | 2024-07-05 |
| 2 | Yakima | 58.33 | 2024-07-25 |
| 3 | Okanogan | 35.92 | 2024-11-10 |
| 4 | Spokane | 35.29 | 2024-11-08 |
| 5 | Snohomish | 34.71 | 2024-07-05 |

The metric is the maximum source field `pm25_daily_mean` for each county—not an hourly peak, annual average, or regulatory design value. The top-five county order is unchanged using only `24-HR BLK AVG` records, although values differ slightly. These are monitor observations, not estimates of county-wide concentrations; the input also lacks quality flags and completeness metadata.

- [CSV comparison](sandbox:/tmp/gis_run_j3pqybuh/workspace/monitored_counties_2024.csv)
- [County polygons GeoPackage](sandbox:/tmp/gis_run_j3pqybuh/workspace/monitored_counties_2024.gpkg)
- [Methods and reproducible Python workflow](sandbox:/tmp/gis_run_j3pqybuh/workspace/methods.md)

The CSV and GeoPackage were read back and checked: both contain 12 counties in the same rank order, and the GeoPackage geometries are valid in EPSG:4326. The workflow embedded in `methods.md` was executed to reproduce the outputs.
