import os,pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
s=s.replace('    source_rows = list(reader)\n# Filter strictly from the supplied administrative and status fields.\nselected = [r for r in source_rows if r["state"] == TARGET_STATE\n            and r["county"] == TARGET_COUNTY\n            and r["county_fips"] == TARGET_FIPS\n            and r["status"] == TARGET_STATUS]\n', '''    source_records = [(line_num, row) for line_num, row in enumerate(reader, start=2)]
source_rows = [row for _, row in source_records]
# Filter strictly from the supplied administrative and status fields.
selected_records = [(line_num, r) for line_num, r in source_records
                    if r["state"] == TARGET_STATE and r["county"] == TARGET_COUNTY
                    and r["county_fips"] == TARGET_FIPS and r["status"] == TARGET_STATUS]
selected = [r for _, r in selected_records]
''')
s=s.replace('for index, r in enumerate(selected, start=2): # CSV line number, including header\n', 'for source_line, r in selected_records:\n')
s=s.replace('"source_csv_line": index,', '"source_csv_line": source_line,')
s=s.replace('outside_summary = (", ".join(outside_ids) if outside_ids else "None")\nnote = f"""', 'outside_summary = (", ".join(outside_ids) if outside_ids else "None")\nmax_outside_distance = max((float(row["outside_boundary_distance_m"]) for row in validation_rows), default=0.0)\nnote = f"""')
s=s.replace('is outside it: {outside_summary}. The outside point is retained', 'is outside it: {outside_summary}, approximately {max_outside_distance:.0f} m beyond the supplied polygon. The outside point is retained')
p.write_text(s)
print('patched')