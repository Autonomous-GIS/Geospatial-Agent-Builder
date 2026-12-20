from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'decision_note.md'; s=p.read_text().replace('For all 270.0 Pima County tracts','For all 270 Pima County tracts').replace('(270.0/270.0, 100%)','(270/270, 100%)').replace('the 135.0 records marked','the 135 records marked'); p.write_text(s); print(len(s.split()),s.splitlines()[3])