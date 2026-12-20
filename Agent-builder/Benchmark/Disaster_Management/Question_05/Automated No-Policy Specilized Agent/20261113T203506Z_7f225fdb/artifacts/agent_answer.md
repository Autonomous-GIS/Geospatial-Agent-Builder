## No—the supplied effective flood-hazard map cannot establish which properties actually flooded during Hurricane Ida.

It maps hazard zones, not the observed extent of flooding in September 2021. A property inside a mapped zone is not thereby confirmed flooded, and flooding outside mapped zones is also possible. The supplied files contain no Ida-specific inundation observations, property locations, or damage records.

### Geographic assessment

I overlaid the polygons in `D02_regional.gpkg` with the 116 tract boundaries in `lancaster_2020_population_tracts.gpkg` (Lancaster County, Pennsylvania). Within those tract boundaries:

- **A and AE zones cover about 214.58 km²**: 79.80 km² in A and 134.78 km² in AE. That is about **8.42% of the combined tract area**—not a share of properties, people, or Ida’s flood extent.
- **104 of 116 tracts** intersect an A or AE zone. The largest mapped A/AE areas are in Census Tracts **138** (28.90 km²), **145.02** (26.42 km²), and **145.01** (11.89 km²).
- The source’s **X** category includes distinct subtypes: about **12.18 km²** is labeled 0.2%-annual-chance hazard, while about **2,304.89 km²** is labeled minimal flood hazard.

Under standard FEMA zone coding, A and AE indicate 1%-annual-chance flood hazard. That describes a mapped hazard probability, not what happened in Ida. The tract population totals do not locate individual households or properties.

These are approximate geodesic area calculations from the supplied polygon layers; they are not parcel-level measurements. The map GeoPackage also lacks an effective date and source metadata, so I cannot verify from the file whether this was the map in effect at the time of Ida.

For property-level conclusions, the hazard map would need to be compared with validated Ida-specific inundation or field/damage evidence and parcel or building locations. The tract-level summary is saved as `Workspace/lancaster_effective_flood_zone_tract_summary.csv`.
