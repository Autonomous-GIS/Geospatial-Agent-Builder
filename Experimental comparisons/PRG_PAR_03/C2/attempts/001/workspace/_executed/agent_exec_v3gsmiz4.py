from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'; s=p.read_text().replace('assert (d <= 0) is expected_0','assert bool(d <= 0) == expected_0').replace('assert (d <= 10) is expected_10','assert bool(d <= 10) == expected_10'); p.write_text(s)
