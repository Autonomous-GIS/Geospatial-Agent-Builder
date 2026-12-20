from pathlib import Path
p=Path('/tmp/gis_run_6lqcvrmp/workspace/analysis.py')
s=p.read_text()
s=s.replace("in source units.\\n\n## Method and caveats", "in source units. For a smooth continuous terrain surface at 100 m, bilinear is the practical choice here; retain nearest when preserving a sampled source value matters. This is a use-based choice, not evidence of greater accuracy.\\n\\n## Method and caveats")
s=s.replace("Verification reopened and checked result values/coverage and included a controlled 2×2 nearest/bilinear test; no independent elevation reference or accuracy assessment was available.", "The common transform/dimensions and CSV numerical bounds/coverage were checked, and a controlled 2×2 nearest/bilinear test passed; no output raster was retained and no independent elevation reference or accuracy assessment was available.")
p.write_text(s)
print('decision text updated')