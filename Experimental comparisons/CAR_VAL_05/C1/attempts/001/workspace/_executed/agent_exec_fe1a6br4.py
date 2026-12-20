from pathlib import Path
p=Path('analysis.py'); s=p.read_text().replace("vmin=4.5, vmax=10.5, s=72, marker='o',\n              edgecolors='white', linewidths=0.85, zorder=4)","vmin=4.5, vmax=10.5, s=8, marker='o',\n              edgecolors='white', linewidths=0.45, alpha=0.95, zorder=4)")
assert 's=8, marker' in s
p.write_text(s)
# Add a location-scale limitation to the note without claiming exact symbol overlap.
n=Path('decision_note.md'); t=n.read_text(); t=t.replace('Nearby sites remain separate at their recorded coordinates.','Nearby sites remain at their recorded coordinates; at state scale, very close markers may be hard to distinguish, so use the CSV coordinates and site IDs for exact identification.')
n.write_text(t)
print('updated')