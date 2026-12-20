import os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'; s=p.read_text()
s=s.replace('"0 to <5 pp below"','"Up to 5 pp below"')
s=s.replace('"Above 0 to 5 pp"','"Up to 5 pp above"')
s=s.replace('"Above 5 to 10 pp"','">5 to 10 pp above"')
# exact break semantics around 5 pp are now explicit in labels: up-to-5 includes 5; above-5 excludes 5.
p.write_text(s)
