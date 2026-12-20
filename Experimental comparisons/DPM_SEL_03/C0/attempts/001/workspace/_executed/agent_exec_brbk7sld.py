import os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'; s=p.read_text()
s=s.replace('''        "total_disagreement_feature_count", "full_feature_length_km",
        "county_clipped_length_km", "disagreement_type", "LINEARID", "FULLNAME",''','''        "total_disagreement_feature_count", "full_feature_length_km",
        "county_clipped_length_km", "exact_duplicate_geometry_feature_count",
        "exact_duplicate_geometry_groups", "excess_exact_duplicate_records",
        "one_record_per_exact_geometry_clipped_length_km", "disagreement_type", "LINEARID", "FULLNAME",''')
s=s.replace('''        locs = np.flatnonzero(selection)
        rows.append({''','''        locs = np.flatnonzero(selection)
        selection_wkb = roads.geometry.iloc[locs].to_wkb()
        duplicate_mask = selection_wkb.duplicated(keep=False)
        duplicate_group_sizes = pd.Series(selection_wkb).value_counts()
        duplicate_groups = int((duplicate_group_sizes > 1).sum())
        dedup_clip_km = float(pd.Series(
            [clipped_km[pos[int(i)]] for i in locs], index=selection_wkb
        ).groupby(level=0).first().sum())
        rows.append({''')
s=s.replace('''            "county_clipped_length_km": float(sum(clipped_km[pos[int(i)]] for i in locs)),
        })''','''            "county_clipped_length_km": float(sum(clipped_km[pos[int(i)]] for i in locs)),
            "exact_duplicate_geometry_feature_count": int(duplicate_mask.sum()),
            "exact_duplicate_geometry_groups": duplicate_groups,
            "excess_exact_duplicate_records": int(len(locs) - len(duplicate_group_sizes)),
            "one_record_per_exact_geometry_clipped_length_km": dedup_clip_km,
        })''')
p.write_text(s)
print('updated')