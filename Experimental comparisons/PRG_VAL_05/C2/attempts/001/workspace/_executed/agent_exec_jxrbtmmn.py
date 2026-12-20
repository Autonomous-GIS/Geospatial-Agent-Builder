from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'test_analysis.py'
s=p.read_text()
s += '''\n\ndef test_empty_polygon_is_rejected():\n    roads, counties = fixtures([LineString([(.2,.2),(.8,.2)])])\n    counties.loc[1, "geometry"] = Polygon()\n    with pytest.raises(ValueError, match="Invalid/null/empty"):\n        aggregate_counties(roads, counties)\n'''
p.write_text(s)
import subprocess,sys
r=subprocess.run([sys.executable,'-m','pytest','-q','test_analysis.py'],cwd=p.parent,text=True,capture_output=True)
print(r.returncode,r.stdout,r.stderr)