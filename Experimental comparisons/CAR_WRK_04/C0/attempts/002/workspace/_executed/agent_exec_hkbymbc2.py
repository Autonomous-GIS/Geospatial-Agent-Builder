import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py');s=open(p).read()
s=s.replace('    elif "PSYCHIATRIC" in str(r["type"]).upper():\n        offset, ha = (8, 10), "left"\n    elif "REHABILITATION" in str(r["type"]).upper():\n        offset, ha = (8, -12), "left"\n    else:\n        offset, ha = (8, 0), "left"\n    ax.annotate(label, (x, y), xytext=offset, textcoords="offset points", ha=ha,\n                fontsize=8, color="#20333f", zorder=8,\n                bbox=dict(boxstyle="round,pad=.2", fc="white", ec="none", alpha=.82))', '''    elif "PSYCHIATRIC" in str(r["type"]).upper():
        offset, ha = (18, -25), "left"
    elif "REHABILITATION" in str(r["type"]).upper():
        offset, ha = (14, 24), "left"
    else:
        offset, ha = (-14, -18), "right"
    ax.annotate(label, (x, y), xytext=offset, textcoords="offset points", ha=ha,
                fontsize=8, color="#20333f", zorder=8,
                arrowprops=dict(arrowstyle="-", color="#536471", lw=.65, shrinkA=1, shrinkB=4),
                bbox=dict(boxstyle="round,pad=.2", fc="white", ec="none", alpha=.88))''')
s=s.replace('mean_rate = float(np.average(tracts_m.poverty_rate_pct, weights=tracts_m.poverty_universe_est))','valid_rates = tracts_m.poverty_rate_pct.notna() & (tracts_m.poverty_universe_est > 0)\nmean_rate = float(np.average(tracts_m.loc[valid_rates, "poverty_rate_pct"],\n                             weights=tracts_m.loc[valid_rates, "poverty_universe_est"]))')
s=s.replace('poverty figures are estimates and may have sampling uncertainty. Tract area coverage', 'poverty figures are estimates and may have sampling uncertainty. One tract has a zero poverty-universe estimate, so its rate is undefined and shown as no data. Tract area coverage')
s=s.replace('mapdata.to_csv(os.path.join(OUT, "map_data.csv"), index=False, float_format="%.6f")','mapdata["hospital_id"] = mapdata["hospital_id"].map(lambda x: "" if pd.isna(x) else str(x))\nmapdata.to_csv(os.path.join(OUT, "map_data.csv"), index=False, float_format="%.6f")')
open(p,'w').write(s)
