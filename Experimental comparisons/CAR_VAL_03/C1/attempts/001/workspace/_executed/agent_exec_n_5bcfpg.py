from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
s=s.replace('from matplotlib.patches import Patch','from matplotlib.patches import Patch\nfrom mpl_toolkits.axes_grid1.inset_locator import inset_axes')
start=s.index('# Leader labels keep the compact Seattle-area sites distinguishable.')
end=s.index('# County labels for context.',start)
s=s[:start]+'''# Main-map dots provide county-wide context; an inset enlarges the tightly\n# clustered Seattle-area sites so site codes remain legible without label collision.\n\n'''+s[end:]
start=s.index('# Scale bar (local projected CRS, meters).')
end=s.index('fig.text(0.02, 0.025,',start)
s=s[:start]+'''# Seattle-area inset: detailed site positions and site-code labels.\naxins = ax.inset_axes([0.58, 0.54, 0.38, 0.36])\naxins.set_facecolor("white")\nking_map.plot(ax=axins, facecolor="#e7efec", edgecolor="#87999a", linewidth=0.75, zorder=1)\nfor cls, grp in pts.groupby("coverage_class", observed=False):\n    grp.plot(ax=axins, color=colors[cls], markersize=78, edgecolor="white", linewidth=1.0, zorder=4)\naxins.set_xlim(540000, 570000)\naxins.set_ylim(5240000, 5280000)\naxins.set_aspect("equal")\naxins.set_xticks([]); axins.set_yticks([])\nfor spine in axins.spines.values():\n    spine.set_edgecolor("#8b9b9b"); spine.set_linewidth(1.0)\naxins.set_title("Seattle-area detail · site IDs", fontsize=9, fontweight="bold", color="#294244", pad=5)\nins_offsets = {\n    30:(-2200, 1800), 57:(-2500, -1400), 69:(2100, -900),\n    80:(2400, 1700), 2004:(2200, -1700)\n}\nfor _, row in pts.iterrows():\n    x, y = row.geometry.x, row.geometry.y\n    dx, dy = ins_offsets.get(int(row.site_num), (1500, 1200))\n    axins.annotate(f"{int(row.site_num)}", (x, y), xytext=(x+dx, y+dy),\n                   textcoords="data", fontsize=8, fontweight="bold", color="#203638",\n                   ha="left" if dx >= 0 else "right", va="center",\n                   arrowprops=dict(arrowstyle="-", color="#56696a", lw=0.7), zorder=5)\n# 5-km scale bar in inset, in projected meters.\nbar_len = 5000; sx = 541500; sy = 5242500\naxins.plot([sx, sx+bar_len], [sy, sy], color="#263b3d", lw=2.5, solid_capstyle="butt", zorder=6)\naxins.text(sx+bar_len/2, sy+450, "5 km", fontsize=7.5, color="#263b3d", ha="center", va="bottom")\n\n'''+s[end:]
p.write_text(s)
print('updated',len(s))