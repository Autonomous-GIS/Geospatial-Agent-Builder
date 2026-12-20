import os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
s=s.replace('fig, ax = plt.subplots(figsize=(9.2, 9.0), facecolor="white")','fig, ax = plt.subplots(figsize=(9.2, 9.5), facecolor="white")')
s=s.replace('''leg = ax.legend(handles=handles, title="Tract rate relative to 20%", loc="lower left",
                bbox_to_anchor=(0.015, 0.025), frameon=True, framealpha=0.97,
                fontsize=8.4, title_fontsize=9.2, labelspacing=0.55, borderpad=0.8)
leg.get_frame().set_edgecolor("#d0d5d8")''','''leg = fig.legend(handles=handles, title="Tract rate relative to 20%", loc="lower center",
                 bbox_to_anchor=(0.5, 0.045), ncol=4, frameon=True, framealpha=0.97,
                 fontsize=8.0, title_fontsize=8.8, labelspacing=0.5, columnspacing=1.2,
                 borderpad=0.65, handlelength=1.8)
leg.get_frame().set_edgecolor("#d0d5d8")''')
s=s.replace('fig.subplots_adjust(left=0.035, right=0.98, top=0.90, bottom=0.09)','fig.subplots_adjust(left=0.035, right=0.98, top=0.90, bottom=0.19)')
s=s.replace('ha="center", va="bottom", fontsize=8, color="#56636b")','ha="center", va="bottom", fontsize=8, color="#56636b")')
p.write_text(s)
