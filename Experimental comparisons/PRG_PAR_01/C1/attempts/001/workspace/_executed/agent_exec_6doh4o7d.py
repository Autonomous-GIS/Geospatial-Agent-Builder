from pathlib import Path
import os
w=Path(os.environ['AGENT_WORKSPACE']); p=w/'test_nearest.py'
s=p.read_text().replace("str(exact_distance).replace('.', 'p')", "format(float(exact_distance), 'g').replace('.', 'p')")
p.write_text(s)
