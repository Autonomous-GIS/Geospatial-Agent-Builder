import os, subprocess, sys
ws=os.environ['AGENT_WORKSPACE']; p=subprocess.run([sys.executable,os.path.join(ws,'analysis.py')],capture_output=True,text=True,timeout=300)
print(p.returncode,p.stdout,p.stderr[-1000:])
note='''# Coconino County developed-land reconciliation

## Decision

For a countywide **share of valid land-cover area**, use the direct county-tract-footprint estimate: **0.999446%** (about **1.00%**). It weights the actual footprint area represented by each raster class, including fractional intersections at the footprint boundary. The valid-cell-weighted tract result is **0.999472%**, effectively the same (difference: **0.000026 percentage points**); the slight difference is due to center-included whole cells versus fractional boundary-cell area.

The **unweighted tract mean is 28.649381%**. It answers a different question—the percentage in the average tract, giving each of the 39 tracts equal influence. Small, relatively developed tracts count as much as vast, mostly undeveloped tracts, so this is not a county land-area percentage. Do not reconcile the figures by averaging them; choose the statistic matching the intended estimand.

## Method and caveats

Selected Census tracts by `STATEFP=04`, `COUNTYFP=005`; projected them to the raster CRS (EPSG:5070). For tract rates, included valid raster cells by pixel center; computed the unweighted mean across 39 tract rates and the pooled developed/valid cell ratio. For the direct estimate, intersected the union of tracts with valid raster cells and used exact fractional areas for boundary cells. Nodata (0) was excluded. Developed classes were interpreted as standard NLCD codes 21–24.

The raster has no embedded class legend, so the NLCD class interpretation should be confirmed against its source documentation before consequential use. These estimates describe this raster’s classified area, not necessarily ground-truth developed land.
'''
open(os.path.join(ws,'decision_note.md'),'w').write(note)
print('words',len(note.split()))
print('files',[(f,os.path.getsize(os.path.join(ws,f))) for f in ['results.csv','decision_note.md','analysis.py']])
print(open(os.path.join(ws,'results.csv')).read())