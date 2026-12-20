from pathlib import Path
p=Path('/tmp/gis_run_6lqcvrmp/workspace/analysis.py'); s=p.read_text()
s=s.replace("in source units.\\n", "in source units. For a smooth continuous terrain surface at 100 m, bilinear is the practical choice here; retain nearest when preserving a sampled source value matters. This is a use-based choice, not evidence of greater accuracy.\\n")
p.write_text(s)
