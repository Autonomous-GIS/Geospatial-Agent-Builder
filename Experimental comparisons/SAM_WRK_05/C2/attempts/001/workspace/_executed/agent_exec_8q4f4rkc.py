from pathlib import Path
import os
w=Path(os.environ['AGENT_WORKSPACE']); f=w/'analysis.py';s=f.read_text()
s=s.replace("p['nearest_hospital_id'] = near.hospital_id.astype(str).to_numpy()\n    p['nearest_hospital_type'] = near.type.astype(str).to_numpy()\n    p['nearest_hospital_county'] = near.county.astype(str).to_numpy()\n    p['centroid_lat'] = centroids.y.to_numpy()  # projected y, overwritten below with lon/lat coords", "p['nearest_hospital_id'] = near['hospital_id'].astype(str).to_numpy()\n    p['nearest_hospital_type'] = near['type'].astype(str).to_numpy()\n    p['nearest_hospital_county'] = near['county'].astype(str).to_numpy()")
f.write_text(s)
