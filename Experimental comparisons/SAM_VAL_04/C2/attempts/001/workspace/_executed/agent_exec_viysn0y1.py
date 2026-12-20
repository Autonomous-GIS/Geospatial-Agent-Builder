from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
s=s.replace('"projected_minus_geodesic_km": delta / 1000,\n    "absolute_distance_difference_km": np.abs(delta) / 1000,', '"projected_minus_geodesic_m": delta,\n    "absolute_distance_difference_m": np.abs(delta),')
s=s.replace('"projection_error_on_projected_winner_km": (proj_d - proj_winner_geod) / 1000,', '"projection_error_on_projected_winner_m": proj_d - proj_winner_geod,')
s=s.replace('results.to_csv(OUT / "results.csv", index=False, float_format="%.6f")', '''# Distances are reported to 1 m (0.001 km); model-comparison differences
# retain 0.1 m for auditability, not as a claim of positional accuracy.
for col in ["projected_distance_km", "geodesic_distance_km",
            "projected_winner_geodesic_distance_km", "geodesic_winner_projected_distance_km"]:
    results[col] = results[col].round(3)
for col in ["projected_minus_geodesic_m", "absolute_distance_difference_m",
            "projection_error_on_projected_winner_m"]:
    results[col] = results[col].round(1)
results["absolute_difference_pct_of_geodesic"] = results["absolute_difference_pct_of_geodesic"].round(3)
results.to_csv(OUT / "results.csv", index=False)''')
p.write_text(s)
print('updated output rounding and difference columns')