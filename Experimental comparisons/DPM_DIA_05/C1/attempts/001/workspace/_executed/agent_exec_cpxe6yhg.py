import os, fiona
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
with fiona.open(ws/'roads_reviewed.gpkg',layer='roads_reviewed') as layer: print('gpkg rows',len(layer))
print('csv rows',sum(1 for _ in open(ws/'audit.csv'))-1, 'note words',len((ws/'decision_note.md').read_text().split()))
