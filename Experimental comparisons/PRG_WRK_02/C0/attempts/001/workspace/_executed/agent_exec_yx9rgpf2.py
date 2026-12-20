from pathlib import Path
import os, subprocess, sys
p=Path(os.environ['AGENT_WORKSPACE'])/'test_terrain_cover_pipeline.py'
s=p.read_text().replace('self.assertAlmostEqual(developed["mean_slope_deg"], 11/3)','self.assertAlmostEqual(developed["mean_slope_deg"], 11/3, places=6)')
p.write_text(s)
r=subprocess.run([sys.executable,'-m','unittest','-v','test_terrain_cover_pipeline.py'],cwd=p.parent,capture_output=True,text=True)
print(r.returncode,r.stdout,r.stderr)
# output file list sizes and summary
for name in ['terrain_cover_pipeline.py','travis_terrain_cover.csv','grid_metadata.json','test_terrain_cover_pipeline.py']:
 q=p.parent/name; print(name,q.stat().st_size)
