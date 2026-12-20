import os,pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
s=s.replace('for row in candidate.itertuples():\n                inter = row.geometry.intersection(circle)', 'for _, row in candidate.iterrows():\n                inter = row.geometry.intersection(circle)')
s=s.replace('clipped_all.append((row.MTFCC, row.geometry.wkb, length))\n                    if row._eligible:\n                        clipped.append((row.MTFCC, row.geometry.wkb, length))', 'clipped_all.append((row["MTFCC"], row.geometry.wkb, length))\n                    if bool(row["_eligible"]):\n                        clipped.append((row["MTFCC"], row.geometry.wkb, length))')
start=s.index('    ranks = long.pivot(')
end=s.index('    num=result.select_dtypes',start)
replacement='''    rank_change = (r1000-r500).to_dict()
    long["rank_change_1000m_minus_500m"] = long.hospital_id.map(rank_change).astype(int)
    measures = ["road_features_intersecting", "exact_duplicate_geometry_records_intersecting", "road_length_m", "road_length_km", "buffer_area_km2", "road_density_km_per_km2", "all_MTFCC_length_m_sensitivity", "excluded_class_length_m_sensitivity", "excluded_class_features_intersecting"]
    base = h.set_index("hospital_id")[["type", "latitude", "longitude", "beds", "source"]].rename(columns={"type":"facility_type"})
    result=base.copy()
    for radius in RADII_M:
        sub=long.loc[long.radius_m.eq(radius)].set_index("hospital_id")
        for metric in measures:
            result[f"{metric}_{radius}m"] = sub[metric]
        result[f"rank_{radius}m"] = sub[f"rank_{radius}m"]
    result["rank_change_1000m_minus_500m"] = pd.Series(rank_change)
    result=result.reset_index()
    # Stable layout: ID, descriptive attributes, measurements, then rankings.
    front=["hospital_id","facility_type","latitude","longitude","beds","source"]
    rankcols=["rank_500m","rank_1000m","rank_change_1000m_minus_500m"]
    result=result[front+[c for c in result.columns if c not in front+rankcols]+rankcols]
'''
s=s[:start]+replacement+s[end:]
p.write_text(s)
print('patched')