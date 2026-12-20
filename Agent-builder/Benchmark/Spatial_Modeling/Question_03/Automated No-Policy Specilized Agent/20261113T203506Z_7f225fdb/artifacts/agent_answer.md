## 2024 PM2.5 screening map

[Open or download the map](pm25_2024_screening_map.png) · [Download the GIS estimates and monitor points (GeoPackage)](pm25_2024_screening_estimates.gpkg)

![Screening map of estimated 2024 PM2.5](pm25_2024_screening_map.png)

The highest estimated grid values are in the southern part of the supplied grid: **9.20 µg/m³** at G0090 (about **40.08°N, 76.13°W**) and **8.99 µg/m³** at G0126 (about **40.08°N, 74.97°W**). Other elevated estimates occur near 40.1–40.4°N and 76.5–76.9°W. Across the 163 grid locations, estimated values range from **4.40 to 9.20 µg/m³**.

Estimates use inverse-distance weighting (power 2, eight nearest monitors), with distances calculated in a projected CRS. They are screening estimates at the supplied grid points—not direct measurements or a validated continuous exposure surface. The two highest locations remained highest under the alternative IDW settings tested, but no independent holdout validation or uncertainty intervals were produced. Monitor support varies: the nearest station is a median **38 km** away, and up to **113 km** away for some grid locations, so estimates there are especially uncertain. The input files do not document temporal aggregation or QA details; confirm that the monitor values are comparable 2024 concentrations before decision use. The map covers the supplied grid only; no study-region boundary was provided.
