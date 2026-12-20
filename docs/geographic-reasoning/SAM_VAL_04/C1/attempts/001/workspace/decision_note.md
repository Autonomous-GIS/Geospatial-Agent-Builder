# Decision note: nearest OPEN hospital distance consistency

## Decision
For all 270 Pima County tracts, local projected and ellipsoidal calculations selected the same nearest recorded OPEN hospital (270/270, 100%). The nearest-facility result is therefore fully consistent between these two straight-line distance methods for this dataset.

## Method and evidence
Tract origins are Census internal points (`INTPTLAT`/`INTPTLON`), not polygon boundaries or centroids. Candidates are the 135 records marked OPEN in Arizona; hospitals outside the county were retained so a nearby cross-county facility could be nearest. I calculated point-to-point Euclidean distances after transforming WGS 84 coordinates into local WGS 84 / UTM zone 12N (EPSG:32612), then independently calculated WGS 84 ellipsoidal inverse geodesics. Output distances are kilometres. For each method, the nearest hospital was selected independently.

The absolute difference between the two selected nearest distances has a median of 0.0017 km, 95th percentile of 0.0077 km, and maximum of 0.0176 km (0.040% maximum relative to projected distance). This small, consistently positive projection-versus-geodesic scale difference did not change any nearest-hospital assignment.

## Interpretation and limits
Use either method for nearest-facility ranking in this defined dataset; geodesic distance is the direct ellipsoidal reference, while UTM is an accurate, convenient local planar approximation. These are straight-line distances from tract internal points—not distances from every location in a tract, road travel distances, access times, or evidence of hospital service availability. Results depend on the source coordinates and status fields. `results.csv` gives both nearest IDs and distances per tract; `analysis.py` reproduces the calculations.
