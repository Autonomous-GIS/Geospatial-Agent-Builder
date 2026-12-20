import os, pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'; s=p.read_text()
s=s.replace('beds_nonpositive = beds_num.notna() & beds_num.le(0)\nfull = raw_geo.copy()', 'beds_nonpositive = beds_num.notna() & beds_num.le(0)\nstaff_missing = df["staff"].isna() if "staff" in df else pd.Series(True, index=df.index)\ntrauma_missing = df["trauma"].isna() if "trauma" in df else pd.Series(True, index=df.index)\nfull = raw_geo.copy()')
s=s.replace('full["beds_nonpositive"] = beds_nonpositive.to_numpy()\nfull["name_not_distinctive', 'full["beds_nonpositive"] = beds_nonpositive.to_numpy()\nfull["staff_missing"] = staff_missing.to_numpy()\nfull["trauma_missing"] = trauma_missing.to_numpy()\nfull["name_not_distinctive')
p.write_text(s)
# Update note findings and limitations
n=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'decision_note.md'; t=n.read_text()
t=t.replace('Every Broward source row has the same name value, `Florida`, so names do not distinguish facilities. Raw IDs, names, coordinates, categories, status, bed field, and source field are retained; no facility names were invented.', 'Every Broward source row has the same name value, `Florida`, so names do not distinguish facilities. The selected records have no staff values and trauma level is populated for only 3/27. Raw IDs, names, coordinates, categories, status, bed field, and source field are retained; no facility names were invented.')
n.write_text(t)
print('updated')