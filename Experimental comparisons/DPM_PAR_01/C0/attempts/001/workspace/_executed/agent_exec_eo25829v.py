from pathlib import Path
import os
f=Path(os.environ['AGENT_WORKSPACE'])/'pa_pm25_analysis.csv';print(f.read_text().splitlines()[0]);print(f.read_text().splitlines()[1])