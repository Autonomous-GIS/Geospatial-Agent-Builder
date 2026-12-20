import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
s=open(p).read()
s=s.replace("win=geometry_window(ds,[mapping(county_geom)])", "win=geometry_window(ds,[mapping(county_geom)]+[mapping(g) for _,g in tracts])")
s=s.replace("# Arrays of cells under each tract center; only cells also inside the direct county footprint.\n        tract_cell=union & c_mask\n", "# Tract estimates use each tract's own polygon support; do not clip them to\n        # the separate county polygon, whose boundary may differ.\n")
s=s.replace("m=(labels==idx) & c_mask & valid", "m=(labels==idx) & valid")
s=s.replace("'assignment':'pixel-center point-in-polygon; all_touched=False',", "'assignment':'pixel-center point-in-polygon; all_touched=False; tract polygons are not clipped to county polygon',")
open(p,'w').write(s)
print('updated')