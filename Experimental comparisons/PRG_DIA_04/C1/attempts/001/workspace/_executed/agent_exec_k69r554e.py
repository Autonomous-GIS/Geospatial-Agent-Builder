import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
s=open(p).read()
start=s.index('# One row per tract, preserving unmatched tracts.')
end=s.index('# Diagnostics and auditable grain comparison',start)
new='''# Long-form output: one row per tract-hospital relationship, plus one row for
# every unmatched tract. Tract summaries (population and facility count) repeat
# across relationship rows; relationship_population_est is the population counted
# once per matching facility (zero on unmatched-tract placeholder rows).
rows = []
for tr in tract_points.itertuples():
    matches = link_df.loc[link_df.GEOID.eq(tr.GEOID)].sort_values(["distance_m", "hospital_id"]) if not link_df.empty else link_df
    n = len(matches)
    if n:
        for match in matches.itertuples():
            rows.append({
                "GEOID": tr.GEOID,
                "tract_name": tr.NAME,
                "tract_population_est": tr.total_population_est,
                "open_hospital_count_within_10km": n,
                "hospital_id": match.hospital_id,
                "hospital_name": match.hospital_name,
                "hospital_type": match.hospital_type,
                "hospital_county": match.hospital_county,
                "hospital_state": match.hospital_state,
                "distance_m": match.distance_m,
                "relationship_population_est": tr.total_population_est,
            })
    else:
        rows.append({
            "GEOID": tr.GEOID,
            "tract_name": tr.NAME,
            "tract_population_est": tr.total_population_est,
            "open_hospital_count_within_10km": 0,
            "hospital_id": pd.NA,
            "hospital_name": pd.NA,
            "hospital_type": pd.NA,
            "hospital_county": pd.NA,
            "hospital_state": pd.NA,
            "distance_m": pd.NA,
            "relationship_population_est": 0,
        })
result = pd.DataFrame(rows).sort_values(["GEOID", "distance_m", "hospital_id"], na_position="last")
result.to_csv(OUT_DIR / "results.csv", index=False, float_format="%.3f")

'''
s=s[:start]+new+s[end:]
# Replace diagnostics block to operate at tract grain and relational field
start=s.index('# Diagnostics and auditable grain comparison')
# replace through EOF
s=s[:start]+'''# Diagnostics and auditable grain comparison, calculated only over covered tracts.
tract_summary = result.drop_duplicates("GEOID")
covered = tract_summary.open_hospital_count_within_10km.gt(0)
tract_level_covered_population = tract_summary.loc[covered, "tract_population_est"].sum()
relationship_level_population = result.relationship_population_est.sum()
print(f"tracts={len(tract_summary)} links={len(link_df)} covered_tracts={int(covered.sum())}")
print(f"open_facilities_in_10km_links={link_df.hospital_id.nunique() if not link_df.empty else 0}")
print(f"covered_tract_population_once={tract_level_covered_population:.0f}")
print(f"relationship_level_population={relationship_level_population:.0f}")
print(f"duplicate_counting_difference={relationship_level_population-tract_level_covered_population:.0f}")
print(f"all_tract_population={tract_summary.tract_population_est.sum():.0f}")
print(f"uncovered_tracts={int((~covered).sum())}")
'''
open(p,'w').write(s)
print('updated')