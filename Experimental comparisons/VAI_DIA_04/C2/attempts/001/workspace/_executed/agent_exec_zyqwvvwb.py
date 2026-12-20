import os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text().replace('Includes full records with no in-boundary line piece; component of attribute total not included in polygon total.', 'Includes 192 records with no in-boundary piece plus outside portions of partial crossings; not included in polygon total.')
p.write_text(s)
