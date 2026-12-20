import pathlib,os
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'analysis.py';s=p.read_text()
s=s.replace("tracts['rep_lon'] = rep.x.to_numpy()\ntracts['rep_lat'] = rep.y.to_numpy()", "rep_geo = gpd.GeoSeries(rep, crs=METRIC_CRS).to_crs(GEO_CRS)\ntracts['rep_lon'] = rep_geo.x.to_numpy()\ntracts['rep_lat'] = rep_geo.y.to_numpy()")
s=s.replace("'rep_point_centroid_lon':float(rows.rep_lon.mean()),'rep_point_centroid_lat':float(rows.rep_lat.mean()),", "'mean_rep_point_lon':float(rows.rep_lon.mean()),'mean_rep_point_lat':float(rows.rep_lat.mean()),")
p.write_text(s)
