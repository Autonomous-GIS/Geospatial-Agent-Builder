import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
s=open(p).read()
s=s.replace('''for _, row in central.iterrows():
    x, y = xy(row.longitude, row.latitude)
    inset.scatter(x, y, s=165, c=colors[row.coverage_class], edgecolor="white", linewidth=1.2, zorder=4)
    inset.annotate(f"{row.site_num}  {row.coverage_pct:.1f}%", (x, y), xytext=(7, 7), textcoords="offset points",
                   fontsize=8.2, color="#1f3445", bbox=dict(boxstyle="round,pad=.2", fc="white", ec="#d8e0e5", alpha=.94), zorder=5)
''','''label_offsets = {"30": (10, 9), "57": (-10, -13), "69": (10, 8), "80": (10, 11)}
for _, row in central.iterrows():
    x, y = xy(row.longitude, row.latitude)
    inset.scatter(x, y, s=165, c=colors[row.coverage_class], edgecolor="white", linewidth=1.2, zorder=4)
    dx, dy = label_offsets[row.site_num]
    inset.annotate(f"{row.site_num}  {row.coverage_pct:.1f}%", (x, y), xytext=(dx, dy), textcoords="offset points",
                   ha="right" if dx < 0 else "left", fontsize=8.2, color="#1f3445",
                   bbox=dict(boxstyle="round,pad=.2", fc="white", ec="#d8e0e5", alpha=.96),
                   arrowprops=dict(arrowstyle="-", color="#8293a0", lw=.65, shrinkA=2, shrinkB=5), zorder=5)
''')
open(p,'w').write(s)
