import os, pathlib, json, pandas as pd
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); s=json.loads((ws/'_summary.json').read_text())
note=f'''# Decision note: nearest OPEN hospital distance consistency

## Decision
For all {s['tract_count']} Pima County tracts, local projected and ellipsoidal calculations selected the same nearest recorded OPEN hospital ({s['same_nearest_count']}/{s['tract_count']}, {s['same_nearest_pct']:.0f}%). The nearest-facility result is therefore fully consistent between these two straight-line distance methods for this dataset.

## Method and evidence
Tract origins are Census internal points (`INTPTLAT`/`INTPTLON`), not polygon boundaries or centroids. Candidates are the {s['open_az_hospital_count']} records marked OPEN in Arizona; hospitals outside the county were retained so a nearby cross-county facility could be nearest. I calculated point-to-point Euclidean distances after transforming WGS 84 coordinates into local WGS 84 / UTM zone 12N (EPSG:32612), then independently calculated WGS 84 ellipsoidal inverse geodesics. Output distances are kilometres. For each method, the nearest hospital was selected independently.

The absolute difference between the two selected nearest distances has a median of {s['median_abs_distance_difference_km']:.4f} km, 95th percentile of {s['p95_abs_distance_difference_km']:.4f} km, and maximum of {s['max_abs_distance_difference_km']:.4f} km ({s['max_abs_distance_difference_pct']:.3f}% maximum relative to projected distance). This small, consistently positive projection-versus-geodesic scale difference did not change any nearest-hospital assignment.

## Interpretation and limits
Use either method for nearest-facility ranking in this defined dataset; geodesic distance is the direct ellipsoidal reference, while UTM is an accurate, convenient local planar approximation. These are straight-line distances from tract internal points—not distances from every location in a tract, road travel distances, access times, or evidence of hospital service availability. Results depend on the source coordinates and status fields. `results.csv` gives both nearest IDs and distances per tract; `analysis.py` reproduces the calculations.
'''
(ws/'decision_note.md').write_text(note)
(ws/'_summary.json').unlink()
df=pd.read_csv(ws/'results.csv'); print('note words',len(note.split()),'rows/cols',df.shape,'all nearest same',df.same_nearest_hospital.all(),'missing',int(df.isna().sum().sum())); print('files',[(p.name,p.stat().st_size) for p in ws.iterdir() if p.is_file() and p.name in ['results.csv','decision_note.md','analysis.py']]); print(note)