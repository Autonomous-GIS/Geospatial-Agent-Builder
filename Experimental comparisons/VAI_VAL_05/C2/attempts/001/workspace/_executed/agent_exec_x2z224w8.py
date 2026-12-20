p='/tmp/gis_run_u6_xfi6n/workspace/analysis.py'
s=open(p).read()
s=s.replace("site_geoms = list(site_gdf.geometry)\nsite_ids = site_table.site_num.to_list()", "site_geoms = list(site_gdf.geometry)\nsite_ids = site_table.site_num.to_list()\nif len(site_geoms) > 1:\n    pairwise_km = [site_geoms[i].distance(site_geoms[j])/1000 for i in range(len(site_geoms)) for j in range(i+1, len(site_geoms))]\n    emit('monitor_site_max_pairwise_separation', float(max(pairwise_km)), 'km', method='maximum straight-line distance among physical monitoring sites', caveat='Shows site-network spatial extent only; not representativeness.')")
s=s.replace("float(np.median(point_dist_km)), 'km'", "float(np.median(point_dist_km[populated])), 'km'")
open(p,'w').write(s)
