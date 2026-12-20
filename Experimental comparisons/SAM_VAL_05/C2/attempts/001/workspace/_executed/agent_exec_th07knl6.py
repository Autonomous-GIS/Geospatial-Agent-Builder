import os,pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'; s=p.read_text().replace("obs = float(n / s0 * (z @ (sparse @ z)))", "obs = float(n / s0 * (z @ (sparse @ z)) / den)").replace("sims[b] = n / s0 * (zp @ (sparse @ zp))", "sims[b] = n / s0 * (zp @ (sparse @ zp)) / den")
p.write_text(s)
