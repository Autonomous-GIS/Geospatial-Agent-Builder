import os
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
note='''# Centre County roads: selection comparison

**Recommendation:** select road features by mapped intersection with Centre County (GEOID `42027`), then clip the lines to the county polygon before calculating length. Compute lengths in a suitable projected CRS (this analysis uses NAD83 / UTM zone 18N, EPSG:26918). Do not sum full lengths of selected, un-clipped features: adjacent-county portions inflate the result. Keep source feature IDs and the clipped geometries for auditability.

The recorded `county_geoid == 42027` selection contains **8,123** features; the mapped-intersection selection contains **8,152**. **7,930** features are shared. There are **193 code-only** and **222 mapped-only** features (**415 disagreements** total). Spatial selection is an exact geometry-intersects test, so it includes one boundary-touching feature with zero clipped length. The disagreement records and both selection summaries are in `results.csv`.

Summed full-feature lengths are 6,719.93 km (code) and 7,266.45 km (mapped). After clipping to Centre County, the corresponding totals are **6,582.46 km** and **6,696.67 km**. The clipped mapped result is the appropriate spatially bounded feature-length total; the code selection misses mapped roads and is not a reliable county boundary definition.

**Important qualification for physical road mileage:** the mapped selection has 994 records in 492 groups with byte-identical line geometry (502 excess records beyond one per exact geometry). Counting every record gives 6,696.67 km; keeping one record per exact geometry would give 6,090.22 km. Names/IDs differ among coincident features, so that lower figure is only a diagnostic, not an automatic correction. Decide whether the measure is per source feature, route mileage, or unique physical centerline, and apply a documented overlap/conflation rule before publishing a definitive mileage. The supplied recommendation defines the spatial extraction; it does not silently discard coincident records.

`analysis.py` reproduces the comparison from the read-only inputs and writes `results.csv` to `AGENT_WORKSPACE`.
'''
(ws/'decision_note.md').write_text(note)
print('words',len(note.split()),'files',[(x.name,x.stat().st_size) for x in ws.iterdir() if x.name in ['results.csv','analysis.py','decision_note.md']])