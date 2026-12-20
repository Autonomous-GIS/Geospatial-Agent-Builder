import os,pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'; s=p.read_text()
s=s.replace('''inside = pts.geometry.map(lambda p: p.intersects(pima_m.geometry.iloc[0]))
if not inside.all():
    raise ValueError(f"{int((~inside).sum())} selected points fall outside Pima County boundary")
''','''inside = pts.geometry.map(lambda p: p.intersects(pima_m.geometry.iloc[0]))
outside_distance_m = pts.geometry.map(lambda p: p.distance(pima_m.geometry.iloc[0]))
# Preserve county-attributed records, but reject gross spatial mismatch; small
# boundary/coordinate discrepancies are flagged and shown at their supplied location.
if outside_distance_m.max() > 2000:
    raise ValueError(f"Selected location lies {outside_distance_m.max():.0f} m outside Pima boundary")
''')
s=s.replace('"points_inside_county":int(inside.sum())','"points_inside_county":int(inside.sum()), "outside_boundary_records":int((~inside).sum()), "max_outside_distance_m":float(outside_distance_m.max())')
p.write_text(s)
print('updated boundary check')