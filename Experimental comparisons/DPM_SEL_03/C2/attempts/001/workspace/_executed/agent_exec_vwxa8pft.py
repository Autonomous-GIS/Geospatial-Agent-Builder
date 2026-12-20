from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'; s=p.read_text()
s=s.replace('''    county_parts = local_roads.geometry.intersection(county_local)
    clipped_length_m = county_parts.length.to_numpy()
    full_length_m = local_roads.geometry.length.to_numpy()
    coded_sel = coded[pos]
    mapped_sel = mapped[pos]
''','''    mapped_sel = mapped[pos]
    clipped_length_m = np.zeros(len(pos), dtype=float)
    # Do not let projection round-off create a tiny apparent overlap for a
    # record that failed the source-CRS mapped-intersection test.
    if mapped_sel.any():
        county_parts = local_roads.geometry.iloc[np.flatnonzero(mapped_sel)].intersection(county_local)
        clipped_length_m[np.flatnonzero(mapped_sel)] = county_parts.length.to_numpy()
    full_length_m = local_roads.geometry.length.to_numpy()
    coded_sel = coded[pos]
''')
p.write_text(s)
exec(compile(s,str(p),'exec'),{'__name__':'__main__'})
