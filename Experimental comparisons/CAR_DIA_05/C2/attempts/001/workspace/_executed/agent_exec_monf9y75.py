import os
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); p=w/'analysis.py'
s=p.read_text()
old="""    for (_, row), pt in zip(gdf.iterrows(), points):
        ax.annotate(row['NAME'], (pt.x, pt.y), ha='center', va='center', fontsize=5.6,
                    color='#202020', annotation_clip=True,
                    bbox={'boxstyle':'round,pad=0.10', 'fc':'white', 'ec':'none', 'alpha':0.65})
"""
new="""    # Southern county labels need small offsets to prevent Columbia/Garfield overlap.
    label_offsets = {'Columbia': (-7, 7), 'Garfield': (8, 7), 'Asotin': (5, -5)}
    for (_, row), pt in zip(gdf.iterrows(), points):
        ax.annotate(row['NAME'], (pt.x, pt.y), xytext=label_offsets.get(row['NAME'], (0, 0)),
                    textcoords='offset points', ha='center', va='center', fontsize=5.6,
                    color='#202020', annotation_clip=True,
                    bbox={'boxstyle':'round,pad=0.10', 'fc':'white', 'ec':'none', 'alpha':0.65})
"""
assert old in s
p.write_text(s.replace(old,new))
