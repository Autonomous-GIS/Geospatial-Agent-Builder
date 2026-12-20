from pathlib import Path
import os
w=Path(os.environ['AGENT_WORKSPACE']); p=w/'nearest_hospital.py'
s=p.read_text()
s=s.replace('''    result = result[keep].copy()
    result["nearest_hospital_id"]''','''    result = result[keep].copy()
    # Census FIPS components are identifiers, not quantities: retain their
    # canonical zero-padded forms even if the source reader inferred integers.
    if "STATEFP" in result:
        result["STATEFP"] = result["STATEFP"].astype(str).str.zfill(2)
    if "COUNTYFP" in result:
        result["COUNTYFP"] = result["COUNTYFP"].astype(str).str.zfill(3)
    if "TRACTCE" in result:
        result["TRACTCE"] = result["TRACTCE"].astype(str).str.zfill(6)
    if "GEOID" in result:
        result["GEOID"] = result["GEOID"].astype(str).str.zfill(11)
    result["nearest_hospital_id"]''')
p.write_text(s)
