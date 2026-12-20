from pathlib import Path
import os
print((Path(os.environ['AGENT_WORKSPACE'])/'results.csv').read_text().splitlines()[:2])