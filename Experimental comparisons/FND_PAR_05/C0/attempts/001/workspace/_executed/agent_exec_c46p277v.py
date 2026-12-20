import os
note='''# King County developed land on steep terrain

**Estimate.** Using developed land-cover classes 21–24, the share of developed area with slope at least **15% rise** (8.53°) is **14.36%**: about 206.1 km² of 1,435.3 km² of mapped developed land. At **30% rise** (16.70°), it is **3.28%** (47.1 km²). These are alternative, defensible planning-style cutoffs—not claims that there is a single natural definition of “steep.” The stricter cutoff reduces the estimated share by 11.08 percentage points (about 77% relative).

**Geographic reading.** Developed land overall is strongly western: 94.8% lies west of the illustrative −121.8° longitude split. At the 15% cutoff, 17.6% of steep-developed area is east of that line; at 30%, the eastern share rises to 47.9%. Thus the lower threshold captures many more modestly sloping developed areas in the western urbanized county, while the highest-slope developed land is much more disproportionately associated with the eastern county/foothill side. The split is a simple descriptive divider, not an official subregion boundary; steep development also occurs west of it.

**Coverage and method.** County pixels were selected by pixel center on the supplied King County boundary. Land-cover classes 21–24 were treated as developed; class 0 was treated as unavailable. The 30 m land-cover grid (EPSG:5070) was the analysis grid; elevation was bilinearly resampled to it, then percent slope computed with a 3×3 Horn gradient. Usable coverage within the county is 100% for land cover and elevation; the valid slope stencil covers 99.9999% of county pixels, and 100% of developed land-cover pixels has usable slope. No coverage extrapolation was needed. Area uses 30×30 m equal-area pixels. These are raster-area estimates, not building/parcel or population shares; resampling, pixel-boundary treatment, land-cover classification, and slope threshold affect results.

Run `python analysis.py` with `AGENT_DATA_DIR` and `AGENT_WORKSPACE` set to regenerate `results.csv`.
'''
open(os.path.join(os.environ['AGENT_WORKSPACE'],'decision_note.md'),'w').write(note)
print('words',len(note.split()))
for f in ['results.csv','decision_note.md','analysis.py']:
 p=os.path.join(os.environ['AGENT_WORKSPACE'],f);print(f,os.path.getsize(p))