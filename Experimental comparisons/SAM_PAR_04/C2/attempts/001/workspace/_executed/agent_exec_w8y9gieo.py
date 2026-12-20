import os,pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'; s=p.read_text()
s=s.replace('    if rp.crs.to_epsg() != 32618 or rp.crs.axis_info[0].unit_name.lower() != "metre":\n        raise ValueError("Projected CRS is not EPSG:32618 metres")\n', '''    if rp.crs.to_epsg() != 32618 or rp.crs.axis_info[0].unit_name.lower() != "metre":
        raise ValueError("Projected CRS is not EPSG:32618 metres")
    # Independent distance check: local projected segment length vs WGS84 geodesic.
    from pyproj import Geod
    geod = Geod(ellps="WGS84")
    sample = roads.sample(min(20, len(roads)), random_state=42)
    rel_errors = []
    for geom in sample.geometry:
        geodesic_m = math.fsum(geod.inv(x1,y1,x2,y2)[2] for (x1,y1),(x2,y2) in zip(geom.coords, list(geom.coords)[1:]))
        projected_m = gpd.GeoSeries([geom], crs="EPSG:4326").to_crs(TARGET_CRS).iloc[0].length
        if geodesic_m > 0:
            rel_errors.append(100.0*(projected_m-geodesic_m)/geodesic_m)
    geodesic_check = {"sample_n":len(rel_errors),"mean_relative_difference_percent":float(np.mean(rel_errors)),"max_abs_relative_difference_percent":float(np.max(np.abs(rel_errors)))}
''')
s=s.replace('    # Ranking invariants and same-radius density/length ordering.\n', '''    # Nested support accounting: all 500 m line length is contained in 1,000 m.
    for hid in h.hospital_id:
        lens=long[long.hospital_id.eq(hid)].set_index("radius_m").road_length_m
        assert lens.loc[500] <= lens.loc[1000] + 1e-8
    # Ranking invariants and same-radius density/length ordering.
''')
s=s.replace('"all_source_records_preserved_no_deduplication":True,"hospital_count":len(h),"records":long.to_dict(orient="records"),', '"all_source_records_preserved_no_deduplication":True,"geodesic_projection_sample":geodesic_check,"hospital_count":len(h),"records":long.to_dict(orient="records"),')
p.write_text(s)
print('script updated')