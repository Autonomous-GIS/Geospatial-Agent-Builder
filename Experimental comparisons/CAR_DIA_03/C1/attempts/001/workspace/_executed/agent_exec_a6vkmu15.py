import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py'); s=open(p).read()
s=s.replace('''    else:
        ax.scatter(x, y, s=110 + 30 * count, color="#d1495b", edgecolors="white", linewidths=1.1, zorder=5)
        ax.text(x, y, str(count), ha="center", va="center", color="white", fontsize=8, fontweight="bold", zorder=6)
''','''    else:
        # The county overview flags multi-record groups; exact counts are labeled
        # in the Houston inset to avoid overlapping labels at this small scale.
        ax.scatter(x, y, s=45, color="#d1495b", edgecolors="white", linewidths=.7, zorder=5)
''')
s=s.replace('label="2+ facilities within 100 m (number shown)"','label="Multi-record group within 100 m (count labeled in inset)"')
s=s.replace('Houston detail • grouped symbols = facility count','Houston detail • group counts labeled with leaders')
open(p,'w').write(s)
