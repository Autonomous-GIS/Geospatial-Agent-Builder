# Method note: Centre County tract-to-hospital proximity

## Deliverables and indicator

`tract_proximity.csv` contains one record for each of the **41 Centre County (FIPS 42027) census tracts** in the supplied Pennsylvania tract layer. Its proximity indicator is the straight-line distance, in kilometres, from the Census-provided tract internal point (`INTPTLAT`/`INTPTLON`) to the nearest qualifying hospital in the supplied inventory. It is a tract-location measure, **not** a population-weighted measure or a measure of travel time.

The qualifying destinations are inventory records with `state = PA`, `status = OPEN`, and `type = GENERAL ACUTE CARE`. Using this explicit acute-care definition avoids treating psychiatric, rehabilitation, long-term-care, military, or other specialty facilities as interchangeable general hospitals. All qualifying Pennsylvania records are considered, not just facilities inside Centre County, so nearby cross-county hospitals can be nearest. Hospital IDs are retained as supplied (including leading zeros).

## Distance method

Both tract internal points and qualifying hospital coordinates were projected from WGS 84 (EPSG:4326) to UTM zone 18N (EPSG:32618); Euclidean point-to-point distances were calculated in metres and converted to kilometres. This is a local projected CRS appropriate for Centre County. The output records the nearest hospital ID, its type and county, and the distance. Distances are non-negative; every tract had a nearest qualifying inventory point.

## County count comparison

`county_context.csv` reports the inventory counts for Centre County and a summary of the tract distances. The inventory has **3 facility records** in Centre County, all marked open: **1 open general acute-care hospital** (the analytical county hospital count) and **2 open non-acute facilities** (one rehabilitation and one psychiatric). Thus, the overall count of 3 inventory facilities should not be confused with the count of qualifying general acute-care hospitals (1). The tract distance distribution has a minimum of 0.7591 km, median of 7.2688 km, and maximum of 31.5642 km.

## Limitations

These are straight-line distances, not road-network distance or travel time; barriers, road access, traffic, service availability, capacity, quality, affordability, and eligibility are not represented. Tract internal points do not locate each resident, and the tract layer contains no population values, so neither population coverage nor a population-weighted average is estimated. Results depend on the supplied inventory's status, facility classification, coordinates, and geographic completeness. The county count is an inventory count under the stated filter, not an independently verified census of operating hospitals. No external data or network routing was used.
