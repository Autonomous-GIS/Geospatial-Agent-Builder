from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'decision_note.md'
print(p.read_text())