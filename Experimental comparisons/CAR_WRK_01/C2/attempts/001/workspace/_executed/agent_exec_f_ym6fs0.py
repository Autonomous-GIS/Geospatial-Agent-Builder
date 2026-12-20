import os
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); p=w/'design_note.txt'; t=p.read_text()
if 'CSV numeric values are written to four decimal places' not in t:
 t += '\nOutput precision: mapped_values.csv writes numeric values to four decimal places; pixel counts and tract area inputs are retained as counts/areas, with decimal formatting only where applicable.\n'
p.write_text(t)
print('design note updated; bytes',p.stat().st_size,'required deliverables',[(n,(w/n).stat().st_size) for n in ['centre_poverty_map.png','centre_developed_map.png','mapped_values.csv','design_note.txt']])