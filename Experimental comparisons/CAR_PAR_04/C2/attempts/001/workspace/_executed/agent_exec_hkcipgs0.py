import os,pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text().replace('from matplotlib.patches import Circle\n','')
s=s.replace('''    rad_pt = np.sqrt(marker_area(v)) / 2.0
    y = y0 - i*0.17
    leg.add_patch(Circle((0.10, y), radius=rad_pt/72.0, transform=leg.transAxes,
                         facecolor="#2c7fb8", edgecolor="white", linewidth=0.7, alpha=0.86))
    leg.text(0.23, y, f"{v:,} beds", transform=leg.transAxes, va="center", fontsize=9)
''','''    y = y0 - i*0.17
    leg.plot([0.10], [y], marker="o", linestyle="None", markersize=np.sqrt(marker_area(v)),
             markerfacecolor="#2c7fb8", markeredgecolor="white", markeredgewidth=0.7,
             alpha=0.86, transform=leg.transAxes, clip_on=False)
    leg.text(0.23, y, f"{v:,} beds", transform=leg.transAxes, va="center", fontsize=9)
''')
s=s.replace('inset.set_xlim(-111.17, -110.72) # UTM bounds derived from lon/lat window below.\ninset.set_ylim(0,1)  # replaced after transforming the specified geographic window\n','')
p.write_text(s)
print('updated')