from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py';s=p.read_text()
old='''    base_ids = ids[base_idx]
    # Smallest nearest-vs-runner-up gap helps flag assignment fragility.
    sorted_base = np.sort(base, axis=1)
    return {
'''
new='''    # Compare distance values for the same geodesic-selected facility; this
    # separates distance-model disagreement from a winner changing.
    nearest_rows = np.arange(len(t))
    planar_same_winner = np.abs(planar[nearest_rows, base_idx] - base[nearest_rows, base_idx]) / 1000.0
    haversine_same_winner = np.abs(hav[nearest_rows, base_idx] - base[nearest_rows, base_idx]) / 1000.0
    def residual_summary(values: np.ndarray) -> dict[str, float]:
        return {"median_km": float(np.median(values)), "p95_km": float(np.percentile(values, 95)),
                "max_km": float(np.max(values))}

    # Smallest nearest-vs-runner-up gap helps flag assignment fragility.
    sorted_base = np.sort(base, axis=1)
    return {
'''
assert old in s
s=s.replace(old,new)
old2='''        "haversine_assignment_changes": int(np.sum(hav_idx != base_idx)),
        "haversine_changed_geoids": t.loc[hav_idx != base_idx, "GEOID"].astype(str).tolist(),
        "arizona_only_candidate_assignment_changes": az_changed,
'''
new2='''        "haversine_assignment_changes": int(np.sum(hav_idx != base_idx)),
        "haversine_changed_geoids": t.loc[hav_idx != base_idx, "GEOID"].astype(str).tolist(),
        "same_geodesic_winner_distance_residuals": {
            "epsg5070_planar": residual_summary(planar_same_winner),
            "spherical_haversine": residual_summary(haversine_same_winner),
        },
        "arizona_only_candidate_assignment_changes": az_changed,
'''
assert old2 in s
p.write_text(s.replace(old2,new2))
