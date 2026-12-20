**Defensible conclusion:** use the monitor values to describe conditions **at the supplied monitoring sites**. Map them and assess how close the regional screening locations are to a monitor. The supplied files do not support treating the screening locations as measurements or claiming a validated, continuous estimate of air quality across the region.

The eligible-monitor GeoPackage contains **87 point sites** in EPSG:4326: **47 in Pennsylvania, 22 in New York, and 18 in New Jersey**. Its PM2.5 values range from about **3.96 to 10.08 µg/m³**. The separate screening grid contains **163 locations**. These figures describe the supplied files; the site values should not be read as state-wide averages.

### Recommended analysis

- Map the monitor values and screening locations as distinct layers. Label the monitor metric, year, units, and source; identify screening locations as candidates, not observations.
- Summarize values by state only as **summaries of the monitored sites**. The unequal site counts and spatial distribution mean those summaries are not directly representative of entire states.
- Measure and map each screening location’s distance to its nearest monitor. Approximate great-circle distances calculated from the supplied coordinates have a median of **about 38 km**; the 90th percentile is **about 80 km**, and the maximum is **about 113 km**. **58 of 163** locations are more than 50 km from a monitor. These distances indicate spatial separation, not how well a monitor represents a location.

The supplied interpolation-methods table lists IDW options using 4 or 8 neighbors, with 69 training and 18 withheld sites, and describes their support as the training-site convex hull for screening only. An IDW surface could therefore be shown as **exploratory screening**, subject to that limited support—not as a validated estimate throughout Pennsylvania, New Jersey, and New York. The table does not establish how the withheld sites were selected or whether validation accounted for spatial dependence. Any predictive interpretation would require checking the validation design, reporting errors, and testing sensitivity to model choices. Do not extrapolate beyond the supported area.

### Spatial coverage limitations

- Coverage is uneven: Pennsylvania has more than twice as many supplied sites as New Jersey, and monitors do not form a uniform sample of land area or population. Areas farther from monitors have less direct observational support.
- Screening points do not fill those gaps: the supplied grid has locations but no PM2.5 measurements.
- The supplied files do not include state boundaries, daily observations, meteorology, emissions, terrain, or land-use data. They therefore cannot establish concentrations between sites, explain spatial patterns, or quantify population exposure.
- The candidate-row CSV contains multiple records per site across standards and sampling durations. Any analysis using it should define the target metric and apply consistent filters.

For distance or area analysis, use an appropriate projected CRS and document the transformation; the supplied spatial files are in EPSG:4326. This assessment uses the supplied files and metadata and does not independently verify EPA records or inspect interpolation rasters.
