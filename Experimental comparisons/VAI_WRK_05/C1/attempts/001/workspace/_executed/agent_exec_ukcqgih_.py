from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py';s=p.read_text()
start=s.index('    # Valid OPEN records in Washington, regardless of recorded facility type.')
end=s.index('\n    tracts = gpd.read_file',start)
new='''    # All valid-coordinate recorded OPEN hospitals nationally, regardless of
    # facility type. Geodesic calculations allow cross-state candidates and
    # avoid projection distortion for the nationwide inventory.
    hosp = pd.read_csv(indir / "hospitals.csv")
    hosp = hosp[hosp.status.astype(str).str.strip().str.upper() == "OPEN"].copy()
    hosp["latitude"] = pd.to_numeric(hosp.latitude, errors="coerce")
    hosp["longitude"] = pd.to_numeric(hosp.longitude, errors="coerce")
    hosp = hosp.dropna(subset=["latitude", "longitude"])
    hosp = hosp[hosp.latitude.between(-90, 90) & hosp.longitude.between(-180, 180)].reset_index(drop=True)
    if hosp.empty: raise ValueError("No valid-coordinate OPEN hospital records")
    from pyproj import Geod
    geod = Geod(ellps="WGS84")
'''
s=s[:start]+new+s[end:]
start=s.index('    tracts["representative_point"] =')
end=s.index('    tract_df = tracts.drop',start)
new='''    rep = tracts.geometry.representative_point()
    # Exact nearest geodesic distance over every OPEN record. The full national
    # inventory is retained; nearest-state QA reveals whether border providers matter.
    lon = np.asarray([p.x for p in rep], dtype=float)
    lat = np.asarray([p.y for p in rep], dtype=float)
    h_lon = hosp.longitude.to_numpy(dtype=float); h_lat = hosp.latitude.to_numpy(dtype=float)
    nearest_m_values = np.empty(len(tracts), dtype=float)
    nearest_states = []
    for i, (x, y) in enumerate(zip(lon, lat)):
        _, _, dist = geod.inv(np.full(len(hosp), x), np.full(len(hosp), y), h_lon, h_lat)
        j = int(np.argmin(dist))
        nearest_m_values[i] = float(dist[j])
        nearest_states.append(str(hosp.iloc[j].state))
    tract_df = tracts.drop(columns="geometry").copy()
    tract_df["nearest_m"] = nearest_m_values
    tract_df["nearest_state"] = nearest_states
'''
s=s[:start]+new+s[end:]
s=s.replace('qa = {"roads": road_qa, "tracts": {}, "hospital_records_open_wa_valid_coordinates": int(len(hosp_geo)),\n          "hospital_types_included": sorted(hosp.type.dropna().astype(str).unique().tolist())}',
'''qa = {"roads": road_qa, "tracts": {}, "hospital_records_open_valid_coordinates_national": int(len(hosp)),
          "nearest_hospital_states": tract_df.nearest_state.value_counts().to_dict(),
          "hospital_types_included": sorted(hosp.type.dropna().astype(str).unique().tolist())}''')
s=s.replace('    DISTANCE_CRS = "EPSG:32610"  # local UTM for western Washington distances\n','')
p.write_text(s)
print('patched lines',len(s.splitlines()))
