# Comparative geographic infrastructure and healthcare indicators

> C2 research-supported, reusable GIScience knowledge. Specialty: comparative geographic infrastructure and healthcare indicators. Apply only what the task and data justify; never assume any one dataset or study area.

## 1. Domain knowledge
Infrastructure inventories contain different types of supply: road centerline length measures mapped linear provision; facility count and known bed capacity reflect recorded healthcare infrastructure. None by itself measures travel reliability, care quality, traffic capacity, or public need. Different-sized administrative units make raw totals generally unsuitable for rankings of relative provision.

## 2. Geographic reasoning
Define the phenomenon behind each indicator before combining it with population or land area. Road density (length/land area), provision per resident, facility rate, and capacity rate answer different questions. Urban form, mountains, rural settlement patterns and survey/data completeness can explain contrasting ranks without implying a failure of service provision.

## 3. Method selection
Favor transparent parallel indicators over arbitrary composite indices. If a composite is justified, declare direction, normalization, weights and sensitivity; with unknown bed capacity, preserve observed count and an uncertainty indicator. Use geographically clipped road lengths for territorial stock; treat full lengths of intersecting features as a distinct estimand.

## 4. Tools and resources
GeoPandas overlay/clip with metric CRS, Pandas joins and denominator checks, Shapely geometry operations; use separate facility and road summaries before joining county geography.

## 5. Domain safeguards
Crossing roads must not contribute their entire length to multiple counties if territorial length is intended. Facility addresses may be misassigned to counties. Counts of OPEN sites cannot represent actual service hours or number of treatment beds.

## 6. Adaptive verification and interpretation
Check cross-boundary conservation of nonoverlapping road length, population reference dates, missing capacity, null denominators and unmatched regions; compare rankings by two meaningful indicators and report discordance rather than forcing agreement.

## Research provenance
- Peer-reviewed: [Boeing (2025), urban networks and amenities](https://doi.org/10.1111/gean.70009)
- Peer-reviewed: [Luo & Wang (2003), healthcare accessibility](https://doi.org/10.1068/b29120)
- GitHub implementation: [GeoPandas vector overlay](https://github.com/geopandas/geopandas)
- GIS Stack Exchange practice discussion (non-authoritative): [Intersecting lines versus lengths within polygons](https://gis.stackexchange.com/questions/460955/adding-up-line-length-for-lines-that-pass-through-polygon-in-qgis)

These references support general concepts and implementation choices. Community examples are not scientific validation. The skill must remain useful offline: do not require external calls during question solving.
