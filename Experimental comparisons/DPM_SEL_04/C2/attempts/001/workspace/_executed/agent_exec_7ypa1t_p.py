from pathlib import Path
import os
print((Path(os.environ['AGENT_WORKSPACE'])/'decision_note.md').read_text())