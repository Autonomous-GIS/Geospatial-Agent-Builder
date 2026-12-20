import os
ws=os.environ['AGENT_WORKSPACE']
text='''# Harris County hospital-location intensity and scale sensitivity

## Deliverables

- `harris_hospital_intensity.gpkg` — GeoPackage in **EPSG:26915** (NAD83 / UTM zone 15N), with layers:
  - `intensity_grid`: 6,887 square grid cells (2 km sides), with `kde_10km` and `kde_30km` Gaussian KDE estimates in recorded locations per km², plus `cell_id` and `grid_res_km`.
  - `harris_county`: Harris County outline (Census GEOID 48201).
  - `hospitals_within_50km`: 149 source hospital records within the study buffer, including their original attributes.
- `scale_sensitivity.csv` — scale-specific intensity summaries and direct comparison statistics.

## Data and study area

The supplied `hospitals.csv` contains 1,703 point records from five states. I selected the Harris County polygon by GEOID `48201` from `counties.geojson`, projected it to EPSG:26915, and defined the local study area as the county plus a 50 km planar buffer. The analysis grid covers that buffer; a square is retained when its center falls within the buffer. Grid cells are 2 km by 2 km, and the KDE is evaluated at each center. Boundary cells can extend slightly beyond the buffer.

Hospital records were selected spatially, not by county-name text, and all facility types and statuses were retained. There are 106 records whose points intersect the Harris County polygon and 149 within the 50 km buffer. The input's county attributes do not fully agree with locations (for Texas records labeled Harris, 108 have that county name, but 93 have county FIPS 48201); this is why spatial geometry defines study-area membership. The KDE uses 223 records within 120 km of the buffered study area so nearby points outside the displayed area contribute to local estimates.

## Intensity method

For each scale, I computed a two-dimensional, isotropic Gaussian kernel density estimate with unit weight per recorded hospital location. Bandwidth is the Gaussian standard deviation (not a hard search radius): **10 km** represents finer/local concentration and **30 km** a broader regional pattern. Values were converted from locations per m² to **recorded locations per km²**. The 120 km input cutoff is four 30 km bandwidths beyond the buffer; farther records have negligible Gaussian influence. No population, beds, staffing, operating status, or service-area weighting was applied, and no edge correction was used. These are smoothed densities of the supplied records, not measures of access, capacity, or population need.

## Sensitivity results

The two surfaces have a Spearman rank correlation of **0.738** over the same 6,887 grid centers. Of the top 10% of cells at either scale (689 cells), **552 overlap** (80.1% of either set; Jaccard = 0.668). The maximum-intensity cell shifts **8.25 km** between scales. Thus the broad concentration pattern is fairly consistent, while precise hotspot locations and peak magnitudes are scale-sensitive. The 10 km estimate is more locally peaked (maximum about 0.000278 recorded locations/km² versus 0.0000754 at 30 km). Consult the CSV for medians, 90th percentiles, and comparison measures.

## Limitations

The source covers only five states, not a verified complete hospital census; its geographic completeness and record currency are unknown. Point records may include closed facilities. Each record contributes equally, and duplicate or positional errors may affect local peaks. The findings describe concentrations in these recorded locations only; they should not be interpreted as hospital availability, access, or adequacy without validation and population/service data.
'''
path=os.path.join(ws,'methods.md')
with open(path,'w') as f:f.write(text)
print('methods written',os.path.getsize(path))
import pandas as pd
print(pd.read_csv(os.path.join(ws,'scale_sensitivity.csv')).to_string(index=False))