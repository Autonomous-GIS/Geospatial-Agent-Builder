import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
s=open(p).read()
s=s.replace('cbar = fig.colorbar(sm, ax=ax, fraction=0.045, pad=0.035, shrink=0.80, extend="both")','cbar = fig.colorbar(sm, ax=ax, fraction=0.045, pad=0.035, shrink=0.80)')
s=s.replace('cbar.ax.axhline(REFERENCE, color="#222222", linewidth=2.1)\ncbar.ax.text(1.65, REFERENCE, "20% reference", transform=cbar.ax.get_yaxis_transform(),\n             va="center", ha="left", fontsize=9, fontweight="bold", color="#222222")','\nfor tick, label in zip(cbar.get_ticks(), cbar.ax.get_yticklabels()):\n    if np.isclose(tick, REFERENCE):\n        label.set_fontweight("bold")\n        label.set_text("20  ← reference")\ncbar.ax.set_yticklabels([lab.get_text() for lab in cbar.ax.get_yticklabels()])')
s=s.replace('n = len(county); above = int((county.poverty_rate_pct > REFERENCE).sum()); below = int((county.poverty_rate_pct < REFERENCE).sum())','n = len(county); above = int((county.poverty_rate_pct > REFERENCE).sum()); below = int((county.poverty_rate_pct < REFERENCE).sum()); missing = int(county.poverty_rate_pct.isna().sum())')
s=s.replace('f"{n} census tracts · {below} below · {above} above · county-wide weighted estimate {weighted:.1f}%"','f"{n} census tracts · {below} below · {above} above · {missing} unavailable · county-wide weighted estimate {weighted:.1f}%"')
open(p,'w').write(s)
