from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
old='''add("source_attribute_preservation", "pass" if not attr_diff else "fail",\n    "Every original CSV attribute value and field is preserved by hospital_id (null equals null); no extra derived fields required.",\n    len(attr_diff),len(scols),details={"different_or_missing_columns":attr_diff,"source_fields":scols,"output_fields":list(readback.columns)})\n\n# Verify projected geometries'''
new='''add("source_attribute_preservation", "pass" if not attr_diff else "fail",\n    "Every original CSV attribute value and field is preserved by hospital_id (null equals null); no extra derived fields required.",\n    len(attr_diff),len(scols),details={"different_or_missing_columns":attr_diff,"source_fields":scols,"output_fields":list(readback.columns)})\n# Compare parsed source vs persisted attribute types (geometry excluded).\ntype_diff=[]\nfor col in scols:\n    if col not in readback.columns or col not in source.columns: continue\n    if str(source[col].dtype) != str(readback[col].dtype):\n        type_diff.append({"field":col,"source":str(source[col].dtype),"output":str(readback[col].dtype)})\nadd("source_attribute_types", "pass" if not type_diff else "fail",\n    "Persisted attribute pandas dtypes must match source CSV parsing for every original field.",\n    len(type_diff),len(scols),details={"differences":type_diff})\n\n# Verify projected geometries'''
assert old in s
s=s.replace(old,new).replace('all original attribute values by key, declared CRS','all original attribute values and parsed field types by key, declared CRS')
p.write_text(s)
print('updated')