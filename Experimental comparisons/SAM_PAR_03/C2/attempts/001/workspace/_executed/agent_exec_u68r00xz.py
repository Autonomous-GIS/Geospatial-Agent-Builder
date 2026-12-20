import os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
s=s.replace('"""Count recorded OPEN hospitals within 5 km and 10 km of Pinal County tract locations.\n\nInputs: tracts_az.gpkg (layer tracts), hospitals.csv in --data-dir or AGENT_DATA_DIR.\nOutputs: results.csv in --output-dir or AGENT_WORKSPACE.\nDistances are planar straight-line distances in EPSG:26912 (UTM zone 12N).\n"""','"""Count recorded OPEN hospitals within 5 km and 10 km of Pinal County tract locations.\n\nInputs: tracts_az.gpkg (layer tracts), hospitals.csv in --data-dir or AGENT_DATA_DIR.\nOutputs: results.csv in --output-dir or AGENT_WORKSPACE.\nDistances are WGS84 ellipsoidal inverse-geodesic distances in metres. Hospital\nlatitude/longitude values are treated as WGS84; the CSV does not specify a datum.\n"""')
s=s.replace('import geopandas as gpd\n\nTARGET_CRS = "EPSG:26912"','import geopandas as gpd\nfrom pyproj import Geod')
start=s.index('    pinal_points = gpd.GeoDataFrame(')
end=s.index('    if np.any(count10 < count5):',start)
block='''    # Use every recorded OPEN hospital in the provided multi-state inventory.
    # Geodesic distance avoids a single-zone planar projection across a national extent;
    # no out-of-Arizona hospital is within 10 km in this dataset.
    opened = hospitals.loc[hospitals["status"].eq("OPEN")].copy()
    if opened[["latitude", "longitude"]].isna().any().any():
        raise ValueError("OPEN hospitals with missing coordinates cannot be counted reliably")
    if not opened["latitude"].between(-90, 90).all() or not opened["longitude"].between(-180, 180).all():
        raise ValueError("OPEN hospital coordinates out of valid bounds")

    # Explicit all-pairs geodesic calculation; small matrix (95 x about 1,600).
    origin_lat = lat.to_numpy(dtype=float)
    origin_lon = lon.to_numpy(dtype=float)
    hospital_lat = opened["latitude"].to_numpy(dtype=float)
    hospital_lon = opened["longitude"].to_numpy(dtype=float)
    shape = (len(origin_lat), len(hospital_lat))
    lon1 = np.broadcast_to(origin_lon[:, None], shape)
    lat1 = np.broadcast_to(origin_lat[:, None], shape)
    lon2 = np.broadcast_to(hospital_lon[None, :], shape)
    lat2 = np.broadcast_to(hospital_lat[None, :], shape)
    _, _, distances_m = Geod(ellps="WGS84").inv(lon1, lat1, lon2, lat2)
    count5 = (distances_m <= 5_000).sum(axis=1).astype(int)
    count10 = (distances_m <= 10_000).sum(axis=1).astype(int)
'''
s=s[:start]+block+s[end:]
p.write_text(s)
print(p.stat().st_size)
