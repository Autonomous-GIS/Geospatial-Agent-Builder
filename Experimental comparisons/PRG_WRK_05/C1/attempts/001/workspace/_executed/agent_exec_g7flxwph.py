from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
s=s.replace('f.iloc[ix]["county_fips"].astype("Int64").astype(str).to_numpy(),','f.iloc[ix]["county_fips"].astype("string").fillna("").to_numpy(),')
s=s.replace('''    geo = nearest_open_hospital(pts.x.to_numpy(), pts.y.to_numpy(), facilities)
    out = a_target.merge(pd.DataFrame({"GEOID": target.GEOID.to_numpy()}), on="GEOID", validate="one_to_one")
    out = pd.concat([out.reset_index(drop=True), geo.reset_index(drop=True)], axis=1)
''','''    point_frame = pd.DataFrame({"GEOID": target.GEOID.to_numpy(), "longitude": pts.x.to_numpy(), "latitude": pts.y.to_numpy()})
    out = a_target.merge(point_frame, on="GEOID", validate="one_to_one", sort=False)
    geo = nearest_open_hospital(out.longitude.to_numpy(), out.latitude.to_numpy(), facilities)
    out = pd.concat([out.reset_index(drop=True), geo.reset_index(drop=True)], axis=1)
    out = out.drop(columns=["longitude", "latitude"])
''')
p.write_text(s)
