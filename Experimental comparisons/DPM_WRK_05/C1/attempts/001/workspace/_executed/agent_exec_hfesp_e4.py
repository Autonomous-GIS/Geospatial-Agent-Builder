import os,pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text().replace('out.to_csv(OUT / "county_roads.csv", index=False, float_format="%.6f")','out.drop(columns="geometry").to_csv(OUT / "county_roads.csv", index=False, float_format="%.6f")')
p.write_text(s)
import runpy
runpy.run_path(str(p),run_name='__main__')