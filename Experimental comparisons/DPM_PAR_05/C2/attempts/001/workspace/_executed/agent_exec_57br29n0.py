import os,pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
s=s.replace('exact_codes, exact_unique = pd.factorize(exact_keys, sort=True)\nrecords["exact_location_group"] = [f"xy_{x+1:03d}" for x in exact_codes]', 'exact_code_map = {key: i + 1 for i, key in enumerate(sorted(set(exact_keys)))}\nrecords["exact_location_group"] = [f"xy_{exact_code_map[key]:03d}" for key in exact_keys]')
s=s.replace('"known_capacity_units":known, "unknown_capacity_units":unknown, "unknown_share":unknown/N if N else np.nan', '"records_with_known_beds":known, "original_unknown_records":unknown, "remaining_unknown_records":unknown, "unknown_share":unknown/N if N else np.nan',1)
s=s.replace('"known_capacity_units":known, "unknown_capacity_units":unknown, "unknown_share":unknown/N if N else np.nan', '"records_with_known_beds":known, "original_unknown_records":unknown, "remaining_unknown_records":unknown, "unknown_share":unknown/N if N else np.nan',1)
s=s.replace('"known_capacity_units":known, "unknown_capacity_units":unknown, "unknown_share":unknown/N if N else np.nan', '"records_with_known_beds":known, "original_unknown_records":unknown, "remaining_unknown_records":unknown, "unknown_share":unknown/N if N else np.nan',1)
s=s.replace('"known_capacity_units":known, "unknown_capacity_units":0, "unknown_share":0.0', '"records_with_known_beds":known, "original_unknown_records":unknown, "remaining_unknown_records":0, "unknown_share":0.0')
s=s.replace('"known_capacity_units":N, "unknown_capacity_units":unknown, "unknown_share":unknown/N if N else np.nan', '"records_with_known_beds":N, "original_unknown_records":unknown, "remaining_unknown_records":0, "unknown_share":unknown/N if N else np.nan')
s=s.replace('"known_capacity_units":np.nan, "unknown_capacity_units":np.nan, "unknown_share":np.nan', '"records_with_known_beds":np.nan, "original_unknown_records":np.nan, "remaining_unknown_records":np.nan, "unknown_share":np.nan')
p.write_text(s)
