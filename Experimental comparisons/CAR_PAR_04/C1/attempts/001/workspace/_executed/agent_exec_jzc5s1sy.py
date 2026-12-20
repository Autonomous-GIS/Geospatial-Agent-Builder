import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
s=open(p).read()
s=s.replace('fig, ax = plt.subplots(figsize=(11.5, 9.0), facecolor="#fbfaf7")','fig, ax = plt.subplots(figsize=(14.0, 7.5), facecolor="#fbfaf7")')
s=s.replace('ax.annotate("N", xy=(.955, .91), xytext=(.955, .84), xycoords="axes fraction",','ax.annotate("N", xy=(.075, .94), xytext=(.075, .87), xycoords="axes fraction",')
s=s.replace('ax.xaxis.set_major_formatter(FuncFormatter(lambda x, pos: f"{x/1000:.0f} km E"))\n    ax.yaxis.set_major_formatter(FuncFormatter(lambda y, pos: f"{y/1000:.0f} km N"))','ax.xaxis.set_major_formatter(FuncFormatter(lambda x, pos: f"{x/1000:.0f}"))\n    ax.yaxis.set_major_formatter(FuncFormatter(lambda y, pos: f"{y/1000:.0f}"))\n    ax.set_xlabel("UTM 12N easting (km)", fontsize=8, color="#555e61")\n    ax.set_ylabel("UTM 12N northing (km)", fontsize=8, color="#555e61")')
s=s.replace('fig.subplots_adjust(left=.075, right=.965, top=.89, bottom=.08)','''# Enlarged Tucson-area detail makes the dense city cluster readable. It repeats
    # the same records as the overview and does not represent additional sites.
    inset = ax.inset_axes([.045, .30, .36, .43], facecolor="#fbfaf7")
    county.plot(ax=inset, color="#f0eee7", edgecolor="#918a7e", linewidth=.55, zorder=1)
    ix0, ix1, iy0, iy1 = 490000, 520000, 3545000, 3605000
    inset.set_xlim(ix0, ix1); inset.set_ylim(iy0, iy1); inset.set_aspect("equal", adjustable="box")
    detail = pts.loc[pts.geometry.x.between(ix0, ix1) & pts.geometry.y.between(iy0, iy1)]
    dk = detail.loc[detail.capacity_status == "known_positive"]
    du = detail.loc[detail.capacity_status == "unknown"]
    dz = detail.loc[detail.capacity_status == "recorded_zero"]
    if not dk.empty:
        ds = max_diameter_pt**2 * dk["beds"].to_numpy(dtype=float) / max_beds
        do = np.argsort(dk["beds"].to_numpy(dtype=float))[::-1]
        inset.scatter(dk.geometry.x.to_numpy()[do], dk.geometry.y.to_numpy()[do], s=ds[do],
                      marker="o", color="#176b87", alpha=.84, edgecolors="white", linewidths=.65, zorder=4)
    if not du.empty:
        inset.scatter(du.geometry.x, du.geometry.y, s=47, marker="X", color="#bd6b27",
                      edgecolors="white", linewidths=.7, zorder=5)
    if not dz.empty:
        inset.scatter(dz.geometry.x, dz.geometry.y, s=42, marker="D", facecolors="#fbfaf7",
                      edgecolors="#273746", linewidths=1.1, zorder=6)
    inset.grid(True, color="#d8d4ca", linewidth=.4, alpha=.7, zorder=0)
    inset.xaxis.set_major_formatter(FuncFormatter(lambda x, pos: f"{x/1000:.0f}"))
    inset.yaxis.set_major_formatter(FuncFormatter(lambda y, pos: f"{y/1000:.0f}"))
    inset.tick_params(labelsize=6.2, colors="#706c64", length=0, pad=2)
    inset.set_title(f"TUCSON AREA DETAIL  •  {len(detail)} of the same records", loc="left",
                    fontsize=7.5, fontweight="bold", color="#34444b", pad=4)
    for spine in inset.spines.values():
        spine.set_color("#8b857a"); spine.set_linewidth(.8)

    fig.subplots_adjust(left=.065, right=.975, top=.87, bottom=.105)''')
open(p,'w').write(s)
print('edited')