import os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE']);print((p/'results.csv').read_text());print('---SCRIPT debug lines---');print('\n'.join(x for x in (p/'analysis.py').read_text().splitlines() if 'print(' in x))