import os
out=os.environ['AGENT_WORKSPACE']
text='''# Methods: road–developed-land sensitivity in Maricopa and Coconino counties

## Question and interpretation

This is a descriptive comparison of how much mapped developed land occurs close to mapped road centerlines, at three nested distance scales (100 m, 500 m, and 1,000 m), with each county's full mapped land-cover composition as its baseline. It measures **spatial co-location/proximity**, not land converted by roads, road impacts, or causal effects. The 100–1,000 m zones are cumulative “within distance” zones, not non-overlapping distance bands.

## Inputs and preparation

Inputs used from `AGENT_DATA_DIR`:

- `roads_az.gpkg`: 480,810 Arizona line features, initially EPSG:4326, with MTFCC and county attributes.
- `counties.geojson`: county polygons, initially EPSG:4326.
- `landcover_az.tif`: one-band categorical raster, EPSG:5070, 30 m cells, NoData = 0.

The county features were selected by GEOID 04013 (Maricopa) and 04005 (Coconino), then transformed to EPSG:5070, the raster's projected, equal-area coordinate system. All supplied road line features were included; no road class/type filter was applied. To account for roads just across county borders, candidate lines were drawn from a 1,200 m buffer around each county. Pixel-level summaries were restricted to pixel centers inside the county polygon. Raster NoData pixels were excluded.

Developed land was defined as raster codes 21–24 (open-space, low-, medium-, and high-intensity developed classes under the conventional NLCD coding scheme). The raster has no embedded class legend/source-date metadata, so this interpretation is an explicit assumption about the codes.

## Measurement

The county baseline developed share is

`developed pixels in county / valid land-cover pixels in county`.

For each threshold `r` in {100, 500, 1,000} m, a 30 m raster distance-to-road surface was calculated from the supplied centerlines. The road lines were rasterized on the land-cover grid, and Euclidean distance was calculated to the nearest burned road cell. For each county, valid pixels at distance `<= r` were selected. The principal local measure is

`developed share near roads = developed pixels within r / all valid pixels within r`.

Two comparisons are reported:

- **Difference (percentage points):** near-road developed share minus countywide developed share.
- **Enrichment ratio:** near-road developed share divided by countywide developed share. A ratio above 1 means developed land is more prevalent near roads than in the county overall.

The CSV also reports pixel counts, corresponding raster-cell area (30 m × 30 m), and the percentage of the county's valid mapped area within each threshold. Areas are raster-cell approximations, not vector-exact areas.

Processing was tiled to limit memory. A 40-cell (1,200 m) halo was used around each tile so that distances up to 1,000 m were not truncated at tile boundaries. Candidate roads were spatially queried per tile. Distances are approximate at raster resolution: the method measures to rasterized centerline cells, not to continuous line geometry. A centerline is not a road footprint.

## Results and scale sensitivity

Maricopa has a higher **absolute developed share** in the near-road zone at every scale: 52.69% vs 5.47% at 100 m; 28.12% vs 1.83% at 500 m; and 21.64% vs 1.34% at 1,000 m. The countywide baselines are 14.23% in Maricopa and 1.00% in Coconino. As the radius expands, near-road developed share and enrichment decline in both counties, as expected when more non-developed land is included.

The normalized comparison is **not stable across scales**: at 100 m Coconino's enrichment is larger (5.48× its county baseline, compared with 3.70× for Maricopa), but at 500 m and 1,000 m Maricopa's enrichment is larger (1.98× vs 1.84×, and 1.52× vs 1.35×, respectively). Thus the absolute-share ranking is stable (Maricopa higher at all thresholds), but the relative-to-county-baseline ranking reverses between 100 m and 500 m. The broad county comparison should therefore be described as scale/metric dependent, rather than simply “stable.”

## Validation and limitations

- County valid-pixel totals and developed shares were calculated independently of the near-road subsets; near-road pixel counts and developed counts are non-decreasing across the nested thresholds for both counties.
- The reported enrichment values equal the near-road share divided by the corresponding countywide share. Shares and area totals are based on valid raster pixels only.
- Rasterized centerlines and 30 m cells introduce positional/threshold uncertainty, particularly for the 100 m scale. A shift of roughly a cell can change membership near a cutoff; the results should not be read as exact 100 m buffers.
- The road and land-cover file dates, road positional accuracy, raster classification accuracy, and class legend are not documented in the supplied files. Temporal mismatch and thematic error cannot be evaluated here.
- Road centerlines have no width; bridges/tunnels are not distinguished, and a two-dimensional proximity measure can associate a structure with underlying land cover. No causal interpretation or inferential uncertainty is claimed.

## Output

`road_development_sensitivity.csv` contains one row per county and distance threshold. Percent fields are in percent units (0–100); `difference_vs_county_pp` is percentage points; `developed_enrichment_vs_county` is a dimensionless ratio; area fields are km². The output is descriptive of the supplied mapped datasets and assumptions above.
'''
with open(out+'/methods.md','w') as f:f.write(text)
print('files',[(x,os.path.getsize(out+'/'+x)) for x in ['road_development_sensitivity.csv','methods.md']])
print(open(out+'/road_development_sensitivity.csv').read().splitlines()[0])