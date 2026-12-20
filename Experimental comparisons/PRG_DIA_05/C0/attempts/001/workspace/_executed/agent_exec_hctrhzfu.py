import os
ws=os.environ['AGENT_WORKSPACE'];p=ws+'/analysis.py'
s=open(p).read().replace('''    h["hospital_id"] = h["hospital_id"].astype(str)
    if h["hospital_id"].isna().any() or h["hospital_id"].duplicated().any():
''','''    if h["hospital_id"].isna().any():
        raise ValueError("Arizona hospital_id values must be present and unique")
    h["hospital_id"] = h["hospital_id"].astype(str)
    if h["hospital_id"].duplicated().any():
''')
open(p,'w').write(s)
t=ws+'/test_analysis.py'; x=open(t).read().replace('''    assert set(result.nearest_hospital_id).issubset(set(hospitals().hospital_id.astype(str))) is False
''','''    allowed = set(source_h.loc[(source_h.state == "AZ") & (source_h.status == "OPEN"), "hospital_id"].astype(str))
    assert set(result.nearest_hospital_id).issubset(allowed)
''')
# source_h assigned later, move prior to allowed usage
x=x.replace('''    allowed = set(source_h.loc[(source_h.state == "AZ") & (source_h.status == "OPEN"), "hospital_id"].astype(str))
    assert set(result.nearest_hospital_id).issubset(allowed)
    # Independent scalar Geod.inv check on first source row.
    source_h = pd.read_csv(hospital_path)
''','''    source_h = pd.read_csv(hospital_path)
    allowed = set(source_h.loc[(source_h.state == "AZ") & (source_h.status == "OPEN"), "hospital_id"].astype(str))
    assert set(result.nearest_hospital_id).issubset(allowed)
    # Independent scalar Geod.inv check on first source row.
''')
open(t,'w').write(x)
