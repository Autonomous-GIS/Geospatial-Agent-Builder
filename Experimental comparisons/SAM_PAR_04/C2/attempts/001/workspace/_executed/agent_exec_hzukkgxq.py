import os,pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'; s=p.read_text()
s=s.replace('    rank_change = (r1000-r500).to_dict()\n', '    r500=long.loc[long.radius_m.eq(500)].set_index("hospital_id")["rank_500m"]\n    r1000=long.loc[long.radius_m.eq(1000)].set_index("hospital_id")["rank_1000m"]\n    rank_change = (r1000-r500).to_dict()\n')
p.write_text(s)
