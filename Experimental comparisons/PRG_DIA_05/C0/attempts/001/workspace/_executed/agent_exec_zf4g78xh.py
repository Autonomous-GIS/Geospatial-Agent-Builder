import os
p=os.environ['AGENT_WORKSPACE']+'/test_analysis.py'; s=open(p).read().replace('''    allowed = set(source_h.loc[(source_h.state == "AZ") & (source_h.status == "OPEN"), "hospital_id"].astype(str))
    assert set(result.nearest_hospital_id).issubset(allowed)
    # Independent scalar brute-force Geod.inv check on first source row.
    source_h = pd.read_csv(hospital_path)
''','''    source_h = pd.read_csv(hospital_path)
    allowed = set(source_h.loc[(source_h.state == "AZ") & (source_h.status == "OPEN"), "hospital_id"].astype(str))
    assert set(result.nearest_hospital_id).issubset(allowed)
    # Independent scalar brute-force Geod.inv check on first source row.
''')
open(p,'w').write(s)
