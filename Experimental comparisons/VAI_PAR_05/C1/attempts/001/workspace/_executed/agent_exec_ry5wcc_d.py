from pathlib import Path
import os
w=Path(os.environ['AGENT_WORKSPACE']); f=w/'analysis.py'
s=f.read_text()
s=s.replace('    g = x.groupby("county_fips").agg(\n        eligible_facilities=("hospital_id", "size"),\n        facilities_with_recorded_beds=("beds", "count"),\n        unknown_bed_facilities=("beds", lambda s: int(s.isna().sum())),\n        recorded_beds=("beds", "sum"),\n    )', '''    # Scenario-specific treatment affects only numerator aggregation. Keep
    # missingness diagnostics tied to the original, unfilled beds field.
    x["beds_for_sum"] = x["beds"].fillna(0.0) if sid == "open_all_types_unknown_as_zero" else x["beds"]
    g = x.groupby("county_fips").agg(
        eligible_facilities=("hospital_id", "size"),
        facilities_with_recorded_beds=("beds", "count"),
        unknown_bed_facilities=("beds", lambda s: int(s.isna().sum())),
        recorded_beds=("beds_for_sum", "sum"),
    )''')
s=s.replace('    if sid == "open_all_types_unknown_as_zero":\n        # Explicit zero-imputation scenario; arithmetic matches a sum of observed\n        # bed values, while unknown facilities remain counted and flagged.\n        z["recorded_beds"] = z["recorded_beds"].astype(float)\n','')
f.write_text(s)
print('updated')