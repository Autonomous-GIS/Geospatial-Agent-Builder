import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
s=open(p).read()
s=s.replace('outside_ids = out.loc[~within, "hospital_id"].astype(str).tolist()\nadd("PIMA_LOCATION"', 'outside_ids = out.loc[~within, "hospital_id"].astype(str).tolist()\noutside_distances = {str(row.hospital_id): pima.distance(row.geometry) for _, row in out.loc[~within].iterrows()}\nadd("PIMA_LOCATION"')
s=s.replace('details=f"boundary CRS={counties.crs}; boundary invalidity checked before reprojection")', 'details=f"boundary CRS={counties.crs}; boundary invalidity checked before reprojection; outside distances (m)={outside_distances}")')
s=s.replace('details=f"name={source_lookup.loc[hid,\'name\']}; max inverse error={coord_err.get(hid,float(\'nan\')):.12g} degrees; county_covered={bool(out.loc[out.hospital_id.eq(hid)].geometry.apply(pima.covers).iloc[0])}" )', 'details=f"name={source_lookup.loc[hid,\'name\']}; max inverse error={coord_err.get(hid,float(\'nan\')):.12g} degrees; county_covered={bool(out.loc[out.hospital_id.eq(hid)].geometry.apply(pima.covers).iloc[0])}; county_boundary_distance_m={outside_distances.get(str(hid),0):.3f}" )')
open(p,'w').write(s)
print('patched', 'outside distances (m)' in s)
