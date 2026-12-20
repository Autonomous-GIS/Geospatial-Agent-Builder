import os, pandas as pd, geopandas as gpd
out=os.environ['AGENT_WORKSPACE']
text='''# Harris County hospital-location intensity and scale sensitivity

## Deliverables

- `harris_hospital_intensity.gpkg`: clipped 500 m polygon grid in EPSG:32615 (WGS 84 / UTM zone 15N). Layer `hospital_intensity` has `area_km2`, `hospitals_2km_per_km2`, and `hospitals_5km_per_km2`. The intensity fields are estimated recorded locations per km², not utilization, capacity, or population-adjusted rates.
- `scale_sensitivity.csv`: one row per Gaussian bandwidth, with surface summaries and pairwise scale-comparison diagnostics.

## Data and study window

The analysis uses the supplied `hospitals.csv` and `counties.geojson` only. I selected records whose stated state and county are Texas and Harris, and used Census county GEOID 48201 as the independent analysis window. Of 108 candidate records with usable coordinates, 106 are covered by the county polygon; two outside the window were excluded. I retained both open and closed records (93 open, 13 closed among the 106) because the target is recorded hospital locations, not a verified current-operating inventory. There were no coincident point coordinates among the retained records. The projected window area is approximately 4,667.7 km².

## Method

Locations and the county boundary were projected to EPSG:32615, with planar distances in metres. I estimated a Gaussian-kernel surface at two bandwidths, 2 km and 5 km, evaluated at the centroid of each county-clipped 500 m grid cell. For each event, its Gaussian kernel was normalized by its area-weighted sum across the in-window cells; summing these event contributions gives a boundary-normalized estimate whose grid-area integral is 106 recorded locations at either scale. This discrete normalization handles loss of kernel mass at the county edge; it is not a model of locations outside Harris County. Partial boundary cells are clipped and weighted by their actual area.

The scale comparison reports area-weighted mean and 95th-percentile density, peak density and its location, Pearson and Spearman correlations between the two cell surfaces, the separation of their peak-cell centroids, and area-weighted Jaccard overlap between their highest-density 10% of grid cells. These are descriptive sensitivity diagnostics, not hypothesis tests. Top-decile rankings use an equal number of grid cells at each scale; the Jaccard calculation weights their intersection and union by clipped cell area.

## Results and interpretation

Both surfaces integrate to 106 locations and have the same area-weighted mean (about 0.0227 locations/km²). The 2 km surface is more locally peaked: its maximum is about 0.658 locations/km², compared with 0.167 locations/km² at 5 km; its area-weighted 95th percentile is about 0.0968 versus 0.0708 locations/km². The peak cells are about 0.71 km apart. Cellwise Pearson correlation is about 0.76 and Spearman rank correlation about 0.91, indicating broad agreement in spatial ordering but smoothing-dependent peak magnitude and some change in the precise highest-density footprint. The weighted Jaccard overlap of the top-decile areas is about 0.33.

## Limitations

This is a descriptive map of recorded locations. It does not adjust for population, demand, beds, access, reporting or geocoding error, and it does not establish statistically significant clustering. The CSV has no supplied temporal metadata; closed facilities remain included by design, so the output should not be interpreted as a current-service map. Gaussian bandwidths are the two selected spatial scales, not objectively estimated optimal values. Results are conditional on the provided county boundary, point records, grid resolution, and boundary normalization.
'''
open(os.path.join(out,'methods.md'),'w').write(text)
# Validate contents
p=os.path.join(out,'harris_hospital_intensity.gpkg'); surf=gpd.read_file(p,layer='hospital_intensity'); sens=pd.read_csv(os.path.join(out,'scale_sensitivity.csv'))
print('layers read',surf.shape, surf.crs, surf.geometry.geom_type.value_counts().to_dict(),surf.is_valid.all())
print('fields',surf.columns.tolist()); print('nulls',surf[['hospitals_2km_per_km2','hospitals_5km_per_km2']].isna().sum().to_dict(),'negatives',(surf[['hospitals_2km_per_km2','hospitals_5km_per_km2']]<0).sum().to_dict())
print('sensitivity rows',sens.shape,'methods bytes',os.path.getsize(os.path.join(out,'methods.md')))
print('files',[(f,os.path.getsize(os.path.join(out,f))) for f in os.listdir(out) if f in ['harris_hospital_intensity.gpkg','scale_sensitivity.csv','methods.md']])