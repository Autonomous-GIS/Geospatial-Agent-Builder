import os,csv,json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
print((w/'results.csv').read_text()); print((w/'diagnostics.json').read_text())
