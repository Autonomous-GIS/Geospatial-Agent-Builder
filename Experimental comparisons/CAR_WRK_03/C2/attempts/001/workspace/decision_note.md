# Decision note — simplified Centre County land cover

**Decision and support.** I clipped the supplied Pennsylvania categorical raster to Centre County (county GEOID 42027), selected by state/county identifier and name from `counties.geojson`. The source grid is 30 m in EPSG:5070; pixel-center masking (`all_touched=False`) assigns cells to the county. Mapped area is calculated as cell count × 900 m², appropriate for this projected equal-area grid.

**Class crosswalk.** Using the standard NLCD-style meanings of the observed codes, 21–24 are Developed; 41–43 Forest; 11 Water (open water); all remaining observed codes are Other: 31, 52, 71, 81, 82, 90, 95. Thus agricultural, barren, shrub/grass, and wetland categories are combined into Other; wetlands are not counted as open water. NoData is excluded, not treated as a class.

**Summary.** The clipped output contains 3,211,251 valid 30 m cells (2,890.1259 km²): Forest 72.39% (2,092.0671 km²), Other 18.28% (528.3369 km²), Developed 8.93% (258.1038 km²), and Water 0.40% (11.6181 km²). Counts reconcile to all valid cells.

**Limits.** The raster has no embedded legend, source date, or product provenance; code meanings are therefore an explicit standard-code interpretation, not independently confirmed metadata. The boundary file and raster were not accompanied by independent reference observations. This is a simplified descriptive map, not an accuracy assessment or a claim about current conditions. County-edge cells follow the pixel-center rule, so area and boundary detail are grid-dependent.
