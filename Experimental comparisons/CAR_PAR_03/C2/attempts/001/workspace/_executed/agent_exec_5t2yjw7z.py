from pathlib import Path
import os
print((Path(os.environ['AGENT_WORKSPACE'])/'map_data.csv').read_text().splitlines()[:3])