from pathlib import Path
p=Path('analysis.py'); s=p.read_text()
s=s.replace("patches=[]\nfor geoid, geom in polygons.items():\n    geoms = list(geom.geoms) if geom.geom_type == 'MultiPolygon' else [geom]\n    for poly in geoms:\n        patches.append(MplPolygon(np.asarray(poly.exterior.coords), closed=True))\npc = PatchCollection(patches, facecolor='#f0f2f4', edgecolor='#aeb8c2',\n                     linewidth=0.55, zorder=1)\nax.add_collection(pc)","patches=[]\nsite_counties=set(summary.county_fips5)\nfacecolors=[]\nfor geoid, geom in polygons.items():\n    geoms = list(geom.geoms) if geom.geom_type == 'MultiPolygon' else [geom]\n    for poly in geoms:\n        patches.append(MplPolygon(np.asarray(poly.exterior.coords), closed=True))\n        facecolors.append('#e7edf2' if geoid in site_counties else '#fbfbfb')\npc = PatchCollection(patches, facecolor=facecolors, edgecolor='#aeb8c2',\n                     linewidth=0.55, zorder=1)\nax.add_collection(pc)")
s=s.replace("cmap='magma', vmin=0, vmax=20, s=72, marker='o',", "cmap='viridis', vmin=4.5, vmax=10.5, s=72, marker='o',")
s=s.replace("cb.set_ticks([0,5,10,15,20])\ncb.ax.set_yticklabels(['0','5','10','15','20+'])", "cb.set_ticks([5,6,7,8,9,10])")
s=s.replace("ax.set_title('Pennsylvania PM$_{2.5}$ monitoring sites | 2024', fontsize=15, weight='bold', pad=11)", "ax.set_title('Pennsylvania PM$_{2.5}$ monitoring sites | 2024', fontsize=15, weight='bold', pad=11)\nfrom matplotlib.patches import Patch\nax.legend(handles=[Patch(facecolor='#e7edf2', edgecolor='#aeb8c2', label='County with ≥1 site'),\n                   Patch(facecolor='#fbfbfb', edgecolor='#aeb8c2', label='No supplied site')],\n          loc='upper left', frameon=True, framealpha=.95, fontsize=8)")
old="""ax.text(0.015,0.018,
        f\"{len(summary)} sites · {summary.county_name.nunique()} counties with sites · {len(pa):,} source rows\\n\"
        'Gray counties have no plotted site in this supplied dataset; point color is site summary.',
        transform=ax.transAxes, fontsize=8.5, color='#303943', va='bottom',
        bbox=dict(boxstyle='round,pad=0.4', facecolor='white', edgecolor='#c4cbd1', alpha=.92), zorder=6)
"""
new="""fig.text(0.13, 0.025,
         f\"{len(summary)} sites · {summary.county_name.nunique()} counties with sites · {len(pa):,} source rows. \"
         'No-site counties indicate missing monitoring support in these inputs, not zero/low PM₂.₅.',
         fontsize=8.5, color='#303943', ha='left', va='bottom')
"""
assert old in s
s=s.replace(old,new)
p.write_text(s)
print('patched')