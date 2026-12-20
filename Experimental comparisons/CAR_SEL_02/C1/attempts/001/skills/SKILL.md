---
name: healthcare-facility-cartography
description: A reusable workflow for building, analyzing, validating, and communicating Python-based maps of healthcare facilities, services, and access.
---

# Healthcare Facility Cartography

## Purpose

Use this skill to create accurate, reproducible, and appropriately qualified maps and spatial analyses of healthcare facilities. It covers facility inventories, service coverage, proximity and travel-time access, population context, and publication-ready maps.

A facility map is not, by itself, a measure of healthcare availability or quality. A mapped point may represent a campus, an outdated listing, or a facility that does not provide the service people need. Preserve that distinction throughout analysis and communication.

## When to use this skill

Apply this workflow when asked to:

- Map hospitals, clinics, pharmacies, urgent-care centers, or other health facilities.
- Compare facility locations with population, need, or administrative areas.
- Estimate geographic proximity, travel times, service areas, or potential coverage.
- Produce maps for planning, reporting, research, or public communication.
- Clean, combine, geocode, or validate healthcare facility datasets.

Clarify the intended audience, geography, time period, facility definition, care type, and meaning of “access” before analysis.

## Core principles

1. **Define the facility and service.** A facility’s presence does not establish that a particular service is available, open, affordable, or accepting patients.
2. **Preserve provenance.** Record source, retrieval date, licensing, update date, and transformations.
3. **Represent uncertainty.** Distinguish verified coordinates from geocoded or inferred locations; disclose incomplete coverage and temporal limitations.
4. **Choose the spatial model deliberately.** Straight-line distance, road distance, travel time, and service capacity answer different questions.
5. **Use suitable denominators.** Counts of facilities are not population access measures. Rates and coverage estimates require appropriate population data and definitions.
6. **Protect sensitive information.** Do not expose patient-level locations or other protected health information. Avoid sending sensitive data to third-party geocoding services.
7. **Make maps interpretable.** Show geography, time period, units, source, and limitations; use symbols and scales that do not imply more precision than the data supports.

## Inputs and assumptions

Typical inputs include:

- Facility records with a stable identifier, name, type, address, coordinates, service attributes, status, and date.
- Boundary polygons for the study area and, where relevant, neighboring areas.
- Population or need estimates with a known geography, reference year, and denominator.
- Optional road networks, transit data, travel speeds, barriers, or service-capacity data.

Before analysis, state assumptions such as:

- Which facilities count, and whether inactive, temporary, mobile, or specialty sites are included.
- Whether a point represents a building, campus, entrance, or administrative address.
- Whether the analysis is limited to a jurisdiction or includes cross-border facilities.
- Whether population is assigned to facilities by nearest distance, travel time, or a capacity-based model.
- Whether boundary and population data are temporally compatible with facility data.

Do not silently treat missing values as zero, unknown facility status as active, or a facility’s name as proof of its services.

## Recommended workflow

### 1. Define the question and measurement

Translate the request into a measurable output.

Examples:

- “Where are active primary-care clinics?” → verified facility inventory map.
- “What share of residents is within 30 minutes of a hospital by car?” → travel-time coverage analysis with a defined population denominator.
- “Which districts have fewer clinics per resident?” → counts or rates by district, with a clear facility definition and population year.

Specify:

- Study area and date.
- Facility types and service criteria.
- Outcome and units.
- Spatial method and assumptions.
- Required level of detail and intended audience.

If the question cannot be answered with the available inputs, say what is missing and offer a defensible proxy rather than implying a complete result.

### 2. Inspect and normalize data

Inspect schemas, coordinate fields, coordinate ranges, duplicates, missing values, status fields, and dates before mapping.

```python
import pandas as pd

fac = pd.read_csv("facilities.csv")
print(fac.shape)
print(fac.dtypes)
print(fac.isna().sum())
print(fac.head())
```

Normalize names and categories using documented rules. Preserve original fields alongside cleaned fields. Use stable identifiers where available; names alone are often not unique.

Check for:

- Duplicate records and multiple records for one campus.
- Closed, planned, temporary, or unverified facilities.
- Missing or implausible coordinates.
- Inconsistent facility types and service labels.
- Address records that geocode to postal centroids or street intersections.
- Mismatched dates between facilities, boundaries, and population data.

Do not remove apparent duplicates automatically. Confirm whether records represent separate buildings, entrances, departments, or repeated source listings.

### 3. Create and verify spatial data

For longitude and latitude coordinates, the usual source CRS is WGS 84 (`EPSG:4326`). Confirm the source CRS rather than assuming it.

```python
import geopandas as gpd

fac = fac.dropna(subset=["longitude", "latitude"]).copy()

# Basic checks before geometry creation
assert fac["longitude"].between(-180, 180).all()
assert fac["latitude"].between(-90, 90).all()

fac_gdf = gpd.GeoDataFrame(
    fac,
    geometry=gpd.points_from_xy(fac["longitude"], fac["latitude"]),
    crs="EPSG:4326",
)
```

Coordinate-range checks cannot detect every swapped-coordinate or wrong-CRS error. Compare points with known locations, study-area bounds, and source documentation.

For distance, area, buffering, or most planar operations, reproject to an appropriate projected CRS for the study area. Do not calculate distances in degrees. For continental or global work, choose a suitable regional projection or use geodesic methods.

```python
# Example only: choose a CRS appropriate to the actual study area.
fac_projected = fac_gdf.to_crs("EPSG:XXXX")
```

Replace `EPSG:XXXX` with a justified local or regional CRS. Preserve the original geographic data when useful for exchange or web mapping.

### 4. Validate locations and facility attributes

Compare points with authoritative sources, address records, imagery, or known facility locations where available. Flag, rather than conceal, records that cannot be verified.

Useful checks include:

- Count of records with usable coordinates.
- Records inside and outside the intended study area.
- Distance to the supplied address or known site, if independently available.
- Coordinate clustering that may indicate a default or centroid location.
- Facility status and service attributes with missing or conflicting values.
- Temporal freshness and source-specific coverage limitations.

Use geocoding only when appropriate. Prefer authoritative geocoders for the relevant jurisdiction, retain the geocoding method and match quality, and manually review low-confidence or consequential matches. Do not present rooftop-level precision when only an approximate address or locality match is available.

### 5. Choose an analysis method

| Question | Appropriate method | Important caveat |
|---|---|---|
| Where are facilities? | Point map, optionally grouped or filtered by type | A point does not show service availability or capacity. |
| How many facilities are in each area? | Point-in-polygon count or documented administrative assignment | Results depend on boundaries, duplicate handling, and cross-boundary rules. |
| How close is the nearest facility? | Euclidean or geodesic distance | Straight-line proximity ignores roads, terrain, barriers, and transport mode. |
| How long does it take to reach a facility? | Network-based travel time or service area | Requires a suitable network, speeds, directionality, barriers, and a defined travel mode/time. |
| What population is covered? | Overlay travel-time areas with population data or use a population-weighted accessibility method | Coverage depends on population resolution and how people are allocated spatially. |
| How does potential access vary with capacity and competition? | Enhanced two-step floating catchment area (E2SFCA), gravity, or related model | Requires defensible supply, demand, impedance, and catchment assumptions. |

#### Facility counts by polygon

Use a spatial join for a straightforward count. Ensure both layers use the same CRS and decide how boundary points are handled. A point exactly on a boundary can match more than one polygon under some predicates; document and resolve that case.

```python
areas = gpd.read_file("areas.gpkg").to_crs(fac_gdf.crs)

joined = gpd.sjoin(
    fac_gdf,
    areas[["area_id", "geometry"]],
    how="left",
    predicate="within",
)

counts = joined.groupby("area_id").size().rename("facility_count")
areas = areas.join(counts, on="area_id")
areas["facility_count"] = areas["facility_count"].fillna(0).astype(int)
```

Validate that each facility is counted as intended. For boundary cases, use a deterministic assignment rule, such as authoritative administrative codes or nearest polygon representative point, rather than duplicating records silently.

#### Distance and nearest facility

Use a suitable projected CRS for local planar distances or a geodesic method when appropriate. Report units and the reference point used, such as a population-weighted centroid, address point, or grid-cell centroid. A polygon centroid may fall outside the populated portion of an area.

For access analysis, nearest straight-line distance is a proxy, not a travel-time estimate. Do not label it “minutes” or “road distance.”

#### Network travel time and service areas

Use a routable network and a routing engine or library appropriate to the study area. Define:

- Travel mode (walking, driving, public transit, or another mode).
- Time period, especially for transit and traffic-sensitive travel.
- Speeds or travel-time attributes.
- Access points and facility destinations.
- Barriers, turn restrictions, one-way roads, ferries, and network gaps.
- Thresholds and treatment of facilities outside the study area.

Inspect network coverage and routing failures. A shortest-path result is only as valid as the network and impedance data. Avoid presenting modeled travel time as observed travel time.

#### Population coverage and accessibility

For “share within X minutes,” calculate the numerator and denominator from a clearly defined population dataset. Prefer population-weighted grid or small-area data when available. Avoid assigning an entire large polygon to its centroid if that can create misleading coverage results.

For capacity-sensitive access, methods such as E2SFCA can account for the relationship between facility supply and competing demand. Specify facility capacity, demand population, distance-decay or travel-time zones, and any adjustment for service type. These models estimate potential geographic access; they do not measure appointment availability, affordability, quality, or realized use.

### 6. Design the map

Choose a map form that matches the question:

- **Point map:** inventory and distribution.
- **Proportional symbols:** counts or capacity, with a documented symbol scaling rule.
- **Choropleth:** rates, percentages, or other normalized area measures—not raw counts unless explicitly intended.
- **Bivariate or small-multiple maps:** comparisons across two measures or time periods, when legends remain understandable.
- **Travel-time areas or raster surfaces:** modeled access, with the method and threshold clearly identified.

Cartographic guidance:

- Use a clear title, geographic extent, legend, scale bar when appropriate, north arrow only when useful, data date, and sources.
- Use distinct, color-vision-accessible symbology and sufficient contrast.
- Avoid overlapping point symbols obscuring counts; consider clustering, aggregation, inset maps, or faceting.
- Do not use choropleth classes that imply meaningful differences unsupported by data precision.
- Show neighboring context when residents may use facilities across administrative boundaries.
- Label the map as modeled or approximate where applicable.
- Include a concise limitations note for incomplete records, geocoding uncertainty, or proxy measures.

For public-facing maps, avoid symbol sizes, precision, and labels that suggest exact capacity or availability when those attributes are unknown.

### 7. Export reproducible outputs

Prefer a spatial format that preserves geometry and coordinate reference metadata, such as GeoPackage, for analysis exchange. Use GeoJSON for interoperable web use when appropriate, and document any CRS conversion. Export a cleaned data dictionary and analysis metadata alongside map files.

```python
fac_gdf.to_file("health_facilities.gpkg", layer="facilities", driver="GPKG")
areas.to_file("health_facilities.gpkg", layer="area_summary", driver="GPKG")
```

For a quick exploratory plot:

```python
import matplotlib.pyplot as plt

ax = areas.plot(
    column="facility_count",
    cmap="Blues",
    legend=True,
    edgecolor="white",
    linewidth=0.4,
    figsize=(10, 8),
)
fac_gdf.plot(ax=ax, color="darkred", markersize=10, alpha=0.75)
ax.set_axis_off()
ax.set_title("Healthcare facilities and facility counts by area")
plt.tight_layout()
```

Treat this as a starting point, not a publication-ready map. Check legend labels, symbol visibility, map extent, scale, source notes, and output resolution.

## Common errors and remedies

- **Wrong or missing CRS:** points appear in the wrong location or spatial joins fail. Check metadata, coordinate ranges, known locations, and CRS before reprojection.
- **Reprojecting by assigning instead of transforming:** assigning a CRS changes its interpretation; `to_crs()` transforms coordinates. Use the correct operation.
- **Distance calculations in longitude/latitude:** distances are in angular units and vary in ground meaning. Reproject or use geodesic calculations.
- **Swapped latitude and longitude:** points may fall in another region or appear invalid. Inspect ranges and plot a sample against known geography.
- **Unreviewed geocoding:** postal centroids or poor matches can distort local access. Retain match quality and review uncertain locations.
- **Duplicate campuses counted as multiple independent facilities:** define the unit of analysis and deduplicate only with defensible evidence.
- **Treating missing records as absent facilities:** explain the source’s completeness and coverage.
- **Mapping raw counts as access:** use population denominators or an accessibility method when the question concerns residents’ access.
- **Using polygon centroids as population locations:** large or irregular areas may be misrepresented. Use population-weighted points or gridded data when feasible.
- **Ignoring out-of-area facilities:** residents may cross borders for care. Include a buffer or neighboring jurisdictions when relevant.
- **Interpreting proximity as availability:** qualify conclusions; service, capacity, affordability, opening hours, and eligibility may be unknown.
- **Overstating model precision:** report assumptions, network or data limitations, and meaningful precision only.
- **Misleading choropleths:** raw counts can primarily reflect population size. Map a suitable rate or clearly label the count.
- **Sensitive data exposure:** remove or aggregate identifiable patient information, apply disclosure controls, and review export metadata and map labels.

## Verification and quality assurance

Before delivery, verify both the data and the interpretation.

### Data checks

- Confirm source files, dates, licensing, field definitions, and CRS.
- Compare input and output record counts; explain every exclusion or aggregation.
- Check nulls, duplicate identifiers, valid coordinate ranges, and geometry validity.
- Plot all facility points against the study boundary and inspect outliers.
- Confirm study-area inclusion counts and review outside-area facilities.
- Reconcile spatial-join totals with expected totals, including boundary cases.
- Confirm population units, reference year, geography, and denominator.

### Analysis checks

- Recalculate a small sample manually or with an independent method.
- Test known locations and edge cases, including facilities near boundaries.
- For network models, inspect routes, disconnected areas, travel-mode settings, and routing failures.
- Check that units and thresholds match labels and legends.
- Compare results under reasonable alternative assumptions where they could materially change conclusions.
- Confirm that conclusions describe the metric actually calculated.

### Map checks

- Ensure the map title, legend, labels, time period, sources, and limitations agree with the data.
- Confirm that all symbols and classes are interpretable at the intended output size.
- Verify that visual hierarchy does not hide facilities or imply unsupported precision.
- Inspect exports at full resolution and confirm the output opens in the intended GIS or viewer.

## Expected outcomes

A completed task should produce, as appropriate:

- A cleaned and documented facility dataset with CRS and provenance preserved.
- A validated spatial layer and clear accounting of excluded, uncertain, or unmatched records.
- A map or spatial summary matched to the stated question.
- Explicit method and assumption notes, including the meaning of “access.”
- Reproducible outputs and a concise quality-assurance record.

If key inputs are unavailable, deliver a clearly labeled exploratory or proxy result and identify what additional data would be needed for a stronger conclusion.