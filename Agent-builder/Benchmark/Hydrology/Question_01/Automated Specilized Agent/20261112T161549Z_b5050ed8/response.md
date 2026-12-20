## Finding

The outlet point for **USGS station 01576500** is contained by **HUC8 02050306, Lower Susquehanna**, and by **HUC12 020503061107, Lower Conestoga River**. The HUC8 is broad regional context—not the station’s watershed. The other supplied HUC8s (**02050305 Lower Susquehanna-Swatara, 02040203 Schuylkill, and 02040205 Brandywine-Christina**) are not on the supplied HUC12 upstream path to this outlet.

Tracing the supplied HUC12 `TOHUC` links identifies these **13 relevant mapped units**:

| HUC12 | Name |
|---|---|
| 020503060901 | Little Cocalico Creek-Cocalico Creek |
| 020503060902 | Middle Creek |
| 020503060903 | Hammer Creek |
| 020503060904 | Indian Run-Cocalico Creek |
| 020503061001 | Millers Run-Little Conestoga Creek |
| 020503061002 | West Branch Little Conestoga Creek-Little Conestoga Creek |
| 020503061101 | Little Muddy Creek |
| 020503061102 | Muddy Creek |
| 020503061103 | Upper Conestoga River |
| 020503061104 | Middle Conestoga River |
| 020503061105 | Lititz Run |
| 020503061106 | Muddy Run-Mill Creek |
| 020503061107 | Lower Conestoga River — contains the outlet point |

Their WBD area attributes sum to **1,230.41 km² (475.1 mi²)**; their geometric union is about **1,229.76 km²**. This is the area of a **TOHUC-linked HUC12 aggregation**, not an independently delineated station watershed.

## Completeness

**The supplied boundaries do not establish a complete, outlet-specific contributing area.** The aggregation is a useful mapped-unit drainage approximation, but it joins whole HUC12 polygons; the outlet point being inside the Lower Conestoga unit does not prove that its boundary matches the station’s exact drainage boundary.

The available coverage also leaves completeness uncertain: the 39 supplied HUC12s under HUC8 02050306 sum to **3,551.32 km²**, about **55.2%** of that HUC8’s area. That does not prove a relevant Conestoga unit is missing, but this package cannot demonstrate exhaustive HUC12 coverage of its parent HUC8.

The supplied Lancaster DEM is approximately **10 m** resolution in **EPSG:26918**, but only **81.4%** of the 13-unit union lies within its footprint. It therefore cannot support a complete terrain-based watershed delineation here. No full outlet-specific watershed was supplied or delineated.

## Map

The dashed teal outline is the union of the linked HUC12 units—not an outlet-specific watershed boundary. The dotted orange outline marks the partial DEM footprint.

![Map showing HUC8 context, the linked HUC12 units, outlet point, and partial DEM footprint](sandbox:/workspace/conestoga_hydrologic_units_assessment.png)

**Files:** [Map PNG](sandbox:/workspace/conestoga_hydrologic_units_assessment.png) · [HUC12 list CSV](sandbox:/workspace/conestoga_wbd_upstream_units.csv) · [HUC12 units and unit-union GeoPackage](sandbox:/workspace/conestoga_wbd_upstream_units.gpkg)

**Data note:** The outlet file identifies its coordinate source as USGS NWIS. The HUC polygons are attributed to the Watershed Boundary Dataset, with NRCS and USGS listed as source originators; the `loaddate` fields decode to 2024-08-15 for the HUC12 features and 2024-08-16 for the HUC8 feature, which should be treated as load dates rather than verified effective dates. The DEM metadata does not provide an acquisition date or vertical units.
