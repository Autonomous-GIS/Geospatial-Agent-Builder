from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'decision_note.md'
s=p.read_text().replace('All selected nearest roads in these results carry King County\'s county GEOID, 53033.','All selected nearest roads in these results carry King County\'s county GEOID, 53033. Road name and type attributes are blank for 50 matches; distances and road IDs are present.')
p.write_text(s)
print(len(s.split()))