from pathlib import Path
import os, runpy
ws=Path(os.environ['AGENT_WORKSPACE']); p=ws/'analysis.py'; s=p.read_text()
s=s.replace("ax.set_xticklabels([f'{x/1000:.0f}' for x in ax.get_xticks()],fontsize=8);ax.set_yticklabels([f'{y/1000:.0f}' for y in ax.get_yticks()],fontsize=8)","xt=ax.get_xticks(); yt=ax.get_yticks(); ax.set_xticks(xt); ax.set_yticks(yt); ax.set_xticklabels([f'{x/1000:.0f}' for x in xt],fontsize=8); ax.set_yticklabels([f'{y/1000:.0f}' for y in yt],fontsize=8)")
s=s.replace("fig.add_axes([.14,.065,.59,.022])","fig.add_axes([.14,.095,.59,.022])")
s=s.replace("fontsize=7.1,color='#465766',ha='left')","fontsize=7.1,color='#465766',ha='left',y=.012)")
p.write_text(s)
runpy.run_path(str(p),run_name='__main__')
# output QA summary
import csv
from PIL import Image
im=Image.open(ws/'map.png')
text=(ws/'decision_note.md').read_text()
print('image',im.size,im.mode,'note words',len(text.split()),'files',[(x.name,x.stat().st_size) for x in [ws/'map.png',ws/'map_data.csv',ws/'decision_note.md',ws/'analysis.py']])
with (ws/'map_data.csv').open() as f:
 rows=list(csv.DictReader(f))
print('csv rows',len(rows),'keys', [r['metric'] for r in rows if r['metric'].startswith('elevation_')])