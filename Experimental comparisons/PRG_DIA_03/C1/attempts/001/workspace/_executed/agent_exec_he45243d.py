from pathlib import Path
import os,csv
w=Path(os.environ['AGENT_WORKSPACE'])
print((w/'results.csv').read_text())
