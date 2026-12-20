import os,pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'; s=p.read_text()
s=s.replace("    sites['identity_basis'] = 'source_state_county_site; no external identity resolution'\n", "    sites['identity_basis'] = 'source_state_county_site; no external identity resolution'\n    sites['identity_resolution'] = 'source_code_only_unverified'\n")
s=s.replace("    pa = pa.join(site_geo, on='site_id')\n", "    pa = pa.join(site_geo, on='site_id')\n    pa['identity_resolution'] = 'source_code_only_unverified'\n")
s=s.replace("'coordinate_status','channel_count','observation_rows','identity_basis','geometry']", "'coordinate_status','channel_count','observation_rows','identity_basis','identity_resolution','geometry']")
s=s.replace("        'coordinate_status','comparison_usable','comparison_record_status']", "        'coordinate_status','identity_resolution','comparison_usable','comparison_record_status']")
p.write_text(s)
