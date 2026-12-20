import os,csv
w=os.environ['AGENT_WORKSPACE']; rows=list(csv.DictReader(open(w+'/results.csv')))
a,b=rows
print('delta stats bil-near:')
for k in ['minimum','mean','median','maximum','stddev_population']:
 print(k,float(b[k])-float(a[k]))
note='''# Elevation resampling comparison — Centre County, Pennsylvania

## Method

`analysis.py` reprojects the Pennsylvania elevation raster directly to one shared 100 m grid in NAD83 / UTM zone 18N (EPSG:26918). The grid origin is snapped to 100 m coordinate multiples and its bounds cover Centre County (county GEOID 42027). County coverage is evaluated by rasterizing the county polygon and counting cells whose centers fall inside it. Statistics use only valid elevations in those cells. No intermediate resampling was performed.

## Results

| Method | Valid / county cells | Coverage | Nominal valid area (km²) | Min | Mean | Median | Max | Population SD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Nearest | 289,188 / 289,188 | 100.00% | 2,891.88 | 177.158 | 451.941 | 440.480 | 800.823 | 116.474 |
| Bilinear | 289,188 / 289,188 | 100.00% | 2,891.88 | 177.881 | 451.936 | 440.531 | 799.566 | 116.182 |

Elevation values are reported in **source units**: the raster has no elevation-unit metadata, so units cannot be verified. Nominal area is valid-cell count × 0.01 km²; boundary cells are counted by center inclusion, so this is not an exact polygon area.

## Recommendation

Both methods give full coverage and nearly identical central tendency (bilinear mean is 0.005 lower; median is 0.051 higher, in source units). Bilinear modestly smooths the result: its standard deviation is 0.293 lower and its range is narrower (minimum 0.723 higher; maximum 1.257 lower). For a continuous elevation surface, choose **bilinear** when a smoother interpolated surface is wanted. Choose **nearest** when retaining source sample values and local extrema is more important. Neither creates new terrain information; if the intent is rigorous aggregation from finer cells to 100 m, an appropriate area-aware aggregation may be preferable to either interpolation method.
'''
open(w+'/decision_note.md','w').write(note)
print('words',len(note.split()))
