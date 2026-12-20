from pathlib import Path
import os,runpy,csv
from PIL import Image
ws=Path(os.environ['AGENT_WORKSPACE']);p=ws/'analysis.py';s=p.read_text()
s=s.replace("fig.text(.07,.025,f'Source:","fig.text(.07,.012,f'Source:").replace("ha='left',y=.012)","ha='left')")
p.write_text(s)
runpy.run_path(str(p),run_name='__main__')
im=Image.open(ws/'map.png'); text=(ws/'decision_note.md').read_text()
with (ws/'map_data.csv').open() as f: rows=list(csv.DictReader(f))
print('image',im.size,im.mode,'note words',len(text.split()),'csv rows',len(rows),'files',[(x.name,x.stat().st_size) for x in [ws/'map.png',ws/'map_data.csv',ws/'decision_note.md',ws/'analysis.py']])