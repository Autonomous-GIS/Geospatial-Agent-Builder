from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
s=s.replace('ax = fig.add_axes([0.06, 0.10, 0.69, 0.79])','ax = fig.add_axes([0.06, 0.10, 0.69, 0.75])')
s=s.replace('ax.set_title("Pennsylvania PM₂.₅ monitoring sites | 2024", loc="left", fontsize=18, weight="bold", pad=14, color="#19252e")\nfig.text(0.06, 0.895,\n    "Site-year mean of reported 24-hour daily values  ·  µg/m³  ·  50 sites",\n    fontsize=11.2, color="#43515b")','fig.text(0.06, 0.955, "Pennsylvania PM₂.₅ monitoring sites | 2024",\n    fontsize=18, weight="bold", color="#19252e")\nfig.text(0.06, 0.915,\n    "Site-year mean of reported 24-hour daily values  ·  µg/m³  ·  50 sites",\n    fontsize=11.2, color="#43515b")')
p.write_text(s)
print('title adjusted')