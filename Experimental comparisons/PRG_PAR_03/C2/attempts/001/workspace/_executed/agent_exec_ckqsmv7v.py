from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'; s=p.read_text().replace('cases = [(Point(50, 50), True, False), (Point(0, 50), True, True),','cases = [(Point(50, 50), False, False), (Point(0, 50), True, True),'); p.write_text(s)
