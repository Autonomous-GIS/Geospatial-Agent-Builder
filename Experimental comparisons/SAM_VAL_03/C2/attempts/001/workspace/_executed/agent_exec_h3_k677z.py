import pathlib,os
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
s=s.replace('rows = []\nfor label, cls in [("Queen", Queen), ("Rook", Rook)]:\n    w = cls.from_dataframe(g, ids="GEOID")\n    assert list(w.id_order) == g.GEOID.tolist()\n    assert w.n == len(y) and not w.islands', '''rows = []
# In addition to the complete valid-rate analysis, screen sensitivity to the
# two tracts with denominators <100. This is diagnostic, not the primary sample.
scenarios = [("all_defined_rates", valid)]
scenarios.append(("denominator_ge_100_diagnostic", county.loc[county.poverty_universe_est >= 100].copy()))
for scenario, sample in scenarios:
    sg = tracts.loc[tracts.GEOID.isin(sample.GEOID)].merge(
        sample[["GEOID", "poverty_rate"]], on="GEOID", validate="one_to_one"
    ).sort_values("GEOID").reset_index(drop=True)
    sy = sg.set_index("GEOID").loc[sg.GEOID, "poverty_rate"].to_numpy(float)
    assert len(sy) == len(sample) and np.isfinite(sy).all()
    for label, cls in [("Queen", Queen), ("Rook", Rook)]:
        w = cls.from_dataframe(sg, ids="GEOID")
        assert list(w.id_order) == sg.GEOID.tolist()
        assert w.n == len(sy) and not w.islands''')
# Need indent remaining body formerly at 4 spaces through append block by 4, and substitute g/y with sg/sy in loop.
start=s.index('        components = len(set(w.component_labels))')
end=s.index('\nout = pd.DataFrame(rows)',start)
block=s[start:end]
# body currently lines are 4 spaces indent; should be 8 spaces nested loop. Add four spaces each line.
block='\n'.join(('    '+line if line.strip() else line) for line in block.split('\n'))
block=block.replace('len(y)', 'len(sy)').replace('y =', 'y =')
# substitute y references to sy and g references correctly; avoid replacing sy accidental
block=block.replace('z = y - y.mean()', 'z = sy - sy.mean()').replace('Moran(y, w', 'Moran(sy, w').replace('rng.random((P, len(sy)))', 'rng.random((P, len(sy)))').replace('zp = y[idx] - y.mean()', 'zp = sy[idx] - sy.mean()')
# data provenance scenario fields
block=block.replace('"weights": label,', '"sample_scenario": scenario, "weights": label,')
block=block.replace('"n_tracts": len(sy),', '"n_tracts": len(sy),\n            "denominator_filter": "positive denominator" if scenario == "all_defined_rates" else "poverty_universe_est >= 100 (diagnostic only)",')
block=block.replace('"excluded_undefined_rate_tracts": len(county)-len(valid),', '"excluded_undefined_rate_tracts": len(county)-len(valid),\n            "excluded_for_diagnostic_filter": len(valid)-len(sample) if scenario != "all_defined_rates" else 0,')
# Insert the transformed block replacing old loop-body, but verify no stale usages
s=s[:start]+block+s[end:]
s=s.replace('out[["weights", "n_tracts", "moran_I", "null_expected_I", "upper_tail_exceedances", "p_upper", "neighbors_min", "neighbors_mean", "neighbors_max", "components"]]', 'out[["sample_scenario", "weights", "n_tracts", "moran_I", "null_expected_I", "upper_tail_exceedances", "p_upper", "neighbors_min", "neighbors_mean", "neighbors_max", "components"]]')
p.write_text(s)
print(s[s.index('rows = []'):s.index('out = pd.DataFrame(rows)')])