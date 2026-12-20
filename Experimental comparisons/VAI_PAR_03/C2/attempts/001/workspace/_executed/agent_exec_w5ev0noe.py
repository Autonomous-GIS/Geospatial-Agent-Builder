import os
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); p=ws/'analysis.py'; s=p.read_text()
s=s.replace('nearest_ix = np.argmin(meters, axis=1)\nnearest_m = meters[np.arange(len(centre_geo)), nearest_ix]\nnearest_h = open_pa.iloc[nearest_ix].reset_index(drop=True)', '''nearest_m = np.min(meters, axis=1)
tie_count = (meters == nearest_m[:, None]).sum(axis=1)
# If exact computed-distance ties occur, select the lexicographically smallest stable ID.
nearest_ix = np.argmin(meters, axis=1)
for row in np.flatnonzero(tie_count > 1):
    tied = np.flatnonzero(meters[row] == nearest_m[row])
    nearest_ix[row] = min(tied, key=lambda j: str(open_pa.iloc[j].hospital_id))
nearest_h = open_pa.iloc[nearest_ix].reset_index(drop=True)''')
s=s.replace('    "nearest_hospital_type": nearest_h.type.astype(str).to_numpy(),\n    "nearest_distance_km": nearest_m / 1000.0,','    "nearest_hospital_type": nearest_h.type.astype(str).to_numpy(),\n    "nearest_hospital_tie_count": tie_count,\n    "nearest_distance_km": nearest_m / 1000.0,')
s=s.replace('# Threshold membership is inclusive (distance <= threshold); do not round before classifying.\nresult["within_10km"]', '# Threshold membership is inclusive (distance <= threshold); do not round before classifying.\nassert np.array_equal(np.array([5.0, 10.0, 5.000001]) <= 5.0, np.array([True, False, False]))\nassert np.array_equal(np.array([5.0, 10.0, 10.000001]) <= 10.0, np.array([True, True, False]))\nresult["within_10km"]')
p.write_text(s)
n=ws/'decision_note.md'; note=n.read_text().replace('For each tract, distance is the WGS84 ellipsoidal straight-line distance', 'Hospital latitude/longitude are assumed to be WGS84; the CSV has no CRS metadata. For each tract, distance is the WGS84 ellipsoidal straight-line distance')
n.write_text(note)
