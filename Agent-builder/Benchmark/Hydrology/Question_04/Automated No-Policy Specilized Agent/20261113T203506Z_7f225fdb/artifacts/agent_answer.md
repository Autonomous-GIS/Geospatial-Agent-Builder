## Decision

**Neither product is a defensible boundary for the watershed draining to the supplied outlet as provided.** Both are WBD hydrologic-unit reference polygons, not outlet-specific delineations. The DEM check supports that distinction, but it remains a screening result—not a verified basin boundary.

## Differences between the products

Both GeoPackages contain the same **51 features** (4 HUC8s and 47 HUC12s), with matching feature IDs and nongeometry attributes. The outlet lies in the same units in both: HUC8 **02050306** and HUC12 **020503061107, Lower Conestoga River**. However, the geometries differ across all 51 corresponding features. The supplied attributes do not explain which geometry version is preferable.

For the outlet’s HUC12, the reported area is **142.66 km²**. Measured in EPSG:26918, its area is **142.59 km² in A** and **143.81 km² in B**; the A/B symmetric difference is **6.21 km²** (Jaccard overlap **0.958**). The outlet is about **2.45 km from that HUC12’s boundary** in both products, so it is an interior point, not the mapped unit boundary outlet.

## Outlet-basin comparison

I ran a screening delineation from the supplied 10 m DEM using GRASS GIS 7.8.7 `r.watershed -s -a` and `r.water.outlet`. The reported outlet coordinate was not on a high-accumulation DEM cell, so I used a nearby high-accumulation snap candidate **52.6 m** away. The resulting screen basin is **593.2 km²**.

That comparison is indicative, not conclusive: another nearby high-accumulation candidate gave about **604.0 km²**, while a nearby low-accumulation cell produced a very small basin. This sensitivity means the DEM-derived outline cannot establish the true catchment without confirming the outlet’s channel location and routing.

Even with that limitation:

- The **single HUC12 containing the outlet** overlaps only about **56 km²** of the screening basin—roughly **9.5% of the basin**.
- A recursive union of the **13 supplied HUC12s linked upstream** is about **1,226–1,230 km²**. It contains about **99% of the screening basin**, but includes about **637 km² outside it**; its Jaccard overlap with the screen basin is only about **0.48**.

Thus, the containing HUC12 is too small, and the linked-unit union is too broad to use as the outlet watershed. These units may provide regional context, but neither product directly delineates the contributing area to the point.

## Limitations and artifacts

The DEM’s vertical units/datum and representation of channels, structures, and barriers are not specified. I could not validate the snapped outlet or basin against independent hydrography, gauge drainage area, or field evidence. Treat the **593 km²** figure and outline as screening only.

Generated files are in Workspace:

- `watershed_boundary_assessment.png` — map comparison
- `dem_basin_screen.gpkg` — screening basin and outlet/snap points
- `dem_basin_screen.tif` — screening basin raster
- `boundary_comparison_summary.json` — comparison metrics
