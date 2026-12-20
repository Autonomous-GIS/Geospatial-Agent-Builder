from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
s=s.replace("missing.plot(ax=ax, color='#bdbdbd', edgecolor='white', linewidth=0.5, hatch='xx', zorder=2)", "missing.plot(ax=ax, color='#bdbdbd', edgecolor='#686868', linewidth=0.65, hatch='xx', zorder=2)")
s=s.replace("Patch(facecolor='#bdbdbd', hatch='xx', edgecolor='white', label='Rate unavailable (zero denominator)')", "Patch(facecolor='#bdbdbd', hatch='xx', edgecolor='#686868', label='Rate unavailable (zero denominator)')")
s=s.replace("coverage_handle = Patch(facecolor='#4da6c8', edgecolor='#19718f', hatch='////', label=f'Within ≥1 5-km neighborhood (buffer union)')\nfacility_handle = Line2D([0],[0], marker='o', color='none', markerfacecolor='#092f43', markeredgecolor='white', markersize=7, label=f'Recorded OPEN hospital ({len(relevant)} neighborhood(s) reach county; nearest outside shown)')", "coverage_handle = Patch(facecolor='#4da6c8', edgecolor='#19718f', hatch='////', label=f'Within ≥1 5-km neighborhood (buffer union)')\nbuffer_handle = Line2D([0],[0], color='#176987', linestyle='--', linewidth=1.2, label='5-km radius around shown hospital')\nfacility_handle = Line2D([0],[0], marker='o', color='none', markerfacecolor='#092f43', markeredgecolor='white', markersize=7, label=f'Recorded OPEN hospital ({len(relevant)} buffers reach county)')")
s=s.replace("ax.legend(handles=[coverage_handle, facility_handle],", "ax.legend(handles=[coverage_handle, buffer_handle, facility_handle],")
s=s.replace("Area coverage is not population coverage or travel time. Sources:", "Area coverage is not population coverage or travel time; small-denominator rates may be unstable. Sources:")
s=s.replace("ACS and hospital vintage/completeness are not supplied. Buffers represent Euclidean proximity", "ACS and hospital vintage/completeness are not supplied. One tract has a denominator of only 20 (estimated rate 100%); no uncertainty intervals are supplied, so that estimate may be unstable. Buffers represent Euclidean proximity")
p.write_text(s)
print('patched')