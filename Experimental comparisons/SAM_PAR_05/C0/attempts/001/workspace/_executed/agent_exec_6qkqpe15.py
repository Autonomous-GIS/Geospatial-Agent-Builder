import os
w=os.environ['AGENT_WORKSPACE']
note='''# Decision note: poverty and road concentration in King County

**Finding.** Tracts with higher estimated poverty tended to have greater mapped road-length density under both definitions. Across 494 tracts with usable poverty estimates, the tract-level Pearson correlation was **0.345** (Spearman ρ=**0.344**); for the surrounding 1-km ring it was **0.334** (ρ=**0.356**). Thus the positive association and its overall strength are fairly stable to changing the geographic context. Its scale is not identical: an unweighted linear fit implies +**2.87 km of road per km²** per 10-percentage-point increase in poverty within tracts, versus +**1.85** in external rings. The contextual result is a similar association, not evidence that roads cause poverty.

**Geographic interpretation.** Within-tract density describes the road network inside each Census boundary. The external ring describes adjacent mapped surroundings, excluding the tract itself. Similar correlations suggest the pattern is not simply an artifact of which side of a tract boundary roads fall on, and may reflect broader urban/suburban differences shared across neighboring areas. The lower ring slope suggests that adjacent context smooths local extremes; buffer rings overlap, so the neighborhood observations are neither independent nor discrete communities. Correlation stability should not be mistaken for a causal or within-person relationship.

**Method and limits.** ACS estimated below-poverty count was divided by the estimated poverty-universe count. Road features were projected to UTM 10N, clipped to tract polygons or their 1,000-m outward rings, and measured as road km per polygon km². Each tract was equally weighted. One of 495 King County tracts lacked a usable poverty estimate and was omitted. This is an ecological, descriptive comparison; it does not adjust for population, spatial autocorrelation, road classes, or ACS sampling uncertainty. Polygon geometry area (including any mapped water) is the density denominator. See `analysis.py`; `results.csv` contains the two context summaries.
'''
open(os.path.join(w,'decision_note.md'),'w').write(note)
print('word count',len(note.split()))
print(os.listdir(w))