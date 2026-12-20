import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
s=open(p).read()
s=s.replace("from shapely.ops import transform as geom_transform", "from shapely.ops import transform as geom_transform, unary_union")
s=s.replace("tracts.sort(key=lambda x:x[0]['GEOID'])\n        # Restrict work", "tracts.sort(key=lambda x:x[0]['GEOID'])\n        tract_union=unary_union([g for _,g in tracts])\n        vector_gap_county=float(county_geom.difference(tract_union).area)\n        vector_gap_tract=float(tract_union.difference(county_geom).area)\n        # Restrict work")
s=s.replace("'tract_center_overlap_cells':overlap,'county_cells_without_tract_center':uncovered,'tract_center_cells_outside_county':outside,", "'tract_center_overlap_cells':overlap,'county_cells_without_tract_center':uncovered,'tract_center_cells_outside_county':outside,\n          'county_minus_tract_union_area_km2':vector_gap_county/1e6,'tract_union_minus_county_area_km2':vector_gap_tract/1e6,'symmetric_difference_area_km2':(vector_gap_county+vector_gap_tract)/1e6,")
open(p,'w').write(s)
print('updated')