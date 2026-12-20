import os
w=os.environ['AGENT_WORKSPACE']; p=os.path.join(w,'analysis.py'); s=open(p).read()
old='''# Replot group markers inside inset, larger for legibility.
for members in ordered:
    x, y = coords[members].mean(axis=0)
    count = len(members)
    if count == 1:
        ax2.scatter(x, y, s=34, color="#1769aa", edgecolors="white", linewidths=.6, zorder=4)
    else:
        ax2.scatter(x, y, s=175, color="#d1495b", edgecolors="white", linewidths=1, zorder=5)
        ax2.text(x, y, str(count), ha="center", va="center", color="white", fontsize=9, fontweight="bold", zorder=6)
'''
new='''# Replot individual points. For close groups, use a small anchor plus offset
# count callouts with leaders so nearby group counts cannot obscure one another.
multigroup_num = 0
callout_offsets = [(-25, 22), (27, -22), (25, 23), (-25, -22)]
for members in ordered:
    x, y = coords[members].mean(axis=0)
    count = len(members)
    if count == 1:
        ax2.scatter(x, y, s=34, color="#1769aa", edgecolors="white", linewidths=.6, zorder=4)
    else:
        ax2.scatter(x, y, s=60, color="#d1495b", edgecolors="white", linewidths=.8, zorder=5)
        dx, dy = callout_offsets[multigroup_num % len(callout_offsets)]
        multigroup_num += 1
        ax2.annotate(str(count), xy=(x,y), xytext=(dx,dy), textcoords="offset points",
                     ha="center", va="center", fontsize=9, fontweight="bold", color="#8e2434",
                     bbox=dict(boxstyle="circle,pad=0.23", fc="white", ec="#d1495b", lw=1.2),
                     arrowprops=dict(arrowstyle="-", color="#8e2435", lw=.9), zorder=7)
'''
assert old in s
s=s.replace(old,new)
open(p,'w').write(s)
note='''# Decision note: OPEN hospitals in Harris County

**Scope.** The map includes 95 records in `hospitals.csv` recorded as state TX, county Harris, status OPEN, with usable coordinates. It shows recorded status/location, not independently verified current operating status. The supplied `counties.geojson` Harris County boundary (GEOID 48201) provides context.

**How shared locations are handled.** No two included records have exactly identical coordinates. To expose near-coincident facilities at map scale without inventing separate symbol positions, I formed connected components using pairwise straight-line distances of **100 m or less** after transforming WGS84 coordinates to UTM zone 15N (EPSG:32615). This display-only rule yields 92 groups: 89 single-record groups and 3 two-record groups (6 records total). Red numbered symbols represent group counts at group mean coordinates; they are not facility locations. Houston detail callouts use leaders to keep close group counts legible. All records and original latitude/longitude are preserved in `map_data.csv`, with stable group IDs and group sizes; no source geometry is overwritten or jittered.

**Interpretation caveat.** The 100 m threshold is a cartographic proximity convention, not evidence of a shared address, campus, or building; nearby facilities may be distinct. Conversely, points farther apart than the threshold remain separate. Grouping is used only for the map and should not be used for spatial analysis. The county boundary is not a service area. The figure emphasizes facility locations and overlapping groups, not capacity or access.

**Reproduction.** Run `python analysis.py` with the supplied inputs available via `AGENT_DATA_DIR`; outputs are written to `AGENT_WORKSPACE`. The analysis uses GeoPandas, pandas, NumPy/SciPy, and Matplotlib.
'''
open(os.path.join(w,'decision_note.md'),'w').write(note)
print('updated',len(note.split()))