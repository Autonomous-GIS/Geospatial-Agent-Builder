import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'audit.md')
s=open(p).read()
needle='## Methods\n'
insert='''## CSV field notes

`GEOID` is the 11-digit tract identifier; `NAME` is the Census tract code and `NAMELSAD` is its full Census tract label. The three `*_length_km` fields are the method estimates. `*_minus_clipped_km` and `*_change_pct` are differences from the clipped baseline, with percentages calculated as difference / clipped length × 100. `clipped_feature_count` counts distinct source features with positive measured length in the tract (a crossing feature can count in multiple tracts); the midpoint and largest-overlap counts are features assigned to that tract.

'''
if needle not in s: raise ValueError()
s=s.replace(needle,insert+needle)
with open(p,'w') as f:f.write(s)
print('audit updated',os.path.getsize(p))