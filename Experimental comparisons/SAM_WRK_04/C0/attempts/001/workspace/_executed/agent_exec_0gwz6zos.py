import os,csv
w=os.environ['AGENT_WORKSPACE']
note='''# Decision note: developed land near major roads in Centre County

**Decision: Yes.** Developed land is substantially more prevalent within 1 km of S1100/S1200 roads than elsewhere in Centre County, Pennsylvania, in the supplied land-cover raster.

The pixel-based estimate is **17.54%** developed within 1 km (210,157 of 1,198,452 valid 30 m cells; 189.14 km² of 1,078.61 km²) versus **3.81%** elsewhere (76,625 of 2,012,799 cells; 68.96 km² of 1,811.52 km²). The difference is **13.73 percentage points**; the near-road share is about **4.61 times** the elsewhere share.

**Method.** Selected Centre County by GEOID 42027, selected road features with MTFCC S1100 or S1200, projected road centerlines to the land-cover CRS (EPSG:5070), and classified the union of their 1,000 m buffers as near-road. Compared categorical land-cover pixels whose centers fall inside the county and are not nodata. Developed land is interpreted as standard NLCD classes 21–24 (developed open space, low, medium, and high intensity); valid land-cover pixels outside the buffers form the comparison group. Pixel areas are 900 m², summed for area estimates.

**Caveats.** The raster's embedded metadata does not identify its source or vintage; the NLCD class interpretation is based on the familiar class codes and should be checked against source documentation if available. Pixel-center inclusion approximates county and buffer boundaries at 30 m resolution. This is an areal association, not evidence that roads caused development; settlement patterns and other factors may explain the difference.
'''
p=os.path.join(os.environ['AGENT_WORKSPACE'],'decision_note.md')
open(p,'w').write(note)
print('word count',len(note.split()))
for f in ['results.csv','decision_note.md','analysis.py']:
 path=os.path.join(os.environ['AGENT_WORKSPACE'],f);print(f,os.path.getsize(path))
print(open(os.path.join(os.environ['AGENT_WORKSPACE'],'results.csv')).read())
