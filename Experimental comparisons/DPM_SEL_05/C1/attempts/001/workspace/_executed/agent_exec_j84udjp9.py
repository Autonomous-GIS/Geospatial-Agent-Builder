import pathlib,os
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'; s=p.read_text(); old="""    out_sites = gpd.GeoDataFrame(points.merge(sites.drop(columns='geometry', errors='ignore'), on=site_keys, suffixes=('','_s'), how='left'), geometry='geometry', crs=points.crs)
    # points already contains columns, use direct sites table to avoid duplicated fields.
    out_sites = gpd.GeoDataFrame(sites[site_cols[:-1]].copy(), geometry=gpd.points_from_xy(sites.longitude, sites.latitude), crs='EPSG:4326')
"""; new="""    out_sites = gpd.GeoDataFrame(sites[site_cols[:-1]].copy(), geometry=gpd.points_from_xy(sites.longitude, sites.latitude), crs='EPSG:4326')
"""; assert old in s; p.write_text(s.replace(old,new))
