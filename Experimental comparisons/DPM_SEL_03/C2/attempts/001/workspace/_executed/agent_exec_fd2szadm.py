from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'; s=p.read_text()
s=s.replace('if not out["recorded_county_match"].equals(out["county_geoid"].astype("string").eq(TARGET_GEOID).reset_index(drop=True)):', 'if not np.array_equal(out["recorded_county_match"].to_numpy(dtype=bool), out["county_geoid"].astype("string").eq(TARGET_GEOID).to_numpy(dtype=bool)):')
p.write_text(s)
exec(compile(s,str(p),'exec'),{'__name__':'__main__'})