import os,subprocess,sys,textwrap
W=os.environ['AGENT_WORKSPACE']; r=subprocess.run([sys.executable,os.path.join(W,'analysis.py')],capture_output=True,text=True,timeout=240)
print('run',r.returncode,r.stdout,r.stderr[-500:])
note='''# Decision note — Centre County elevation map

**Decision:** The supplied raster is adequate for a county-wide *descriptive display* and basic terrain-value summary. It is not validated for absolute elevation accuracy or precision terrain analysis.

**Coverage and method.** The Centre County polygon (GEOID 42027) was reprojected from the supplied county GeoJSON to the DEM horizontal CRS (EPSG:4269). The single-band float32 source is a nominal 1-arc-second geographic grid, tagged `AREA_OR_POINT=Area`, with nodata −9999. Using the dataset nodata mask and finite values, all 4,004,334 grid-cell centers rasterized inside the county were valid (100.00%); no internal missing cells were observed in that sampled footprint. The county polygon area is about 2,890.14 km² (geodesic). The summed area of included grid cells is about 2,890.29 km²; the slight excess is a boundary/pixelization approximation, not county coverage above 100%. `map.png` is clipped to the county and displayed in UTM zone 18N; bilinear reprojection is for display only. Statistics use native-grid values, not the resampled display.

**Terrain values.** Raster values range 176.704–801.198 (mean 451.948; median 440.527; standard deviation 116.478; 5th–95th percentiles 276.454–651.024), all in undocumented source units. Full quantiles and metadata are in `map_data.csv`; the map color stretch is 2nd–98th percentile.

**Limits / next step.** Source vertical units and datum, acquisition date, and whether elevations represent bare earth or a surface model are not documented. No independent checkpoints or reference surface were supplied, so absolute accuracy is **not assessed**; no compliance or suitability for engineering, flood, or hydrologic decisions is claimed. A color map is not a hillshade or accuracy test. Before metric use, obtain authoritative source metadata and compare against independent, compatible checkpoints with known datum/uncertainty and representative terrain sampling. The raster's nominal angular cell size also varies in ground width with latitude.
'''
open(os.path.join(W,'decision_note.md'),'w').write(note)
print('word count',len(note.split()))
