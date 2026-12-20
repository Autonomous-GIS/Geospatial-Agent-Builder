import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py');s=open(p).read().replace('if centre["poverty_rate_pct"].isna().any():\n    raise ValueError("Missing/non-computable ACS poverty estimates for one or more Centre tracts")','if centre["poverty_universe_est"].isna().any():\n    raise ValueError("ACS poverty-universe estimates did not join for every Centre tract")')
s=s.replace('edgecolor="white", linewidth=.5, zorder=3, legend=False)','edgecolor="white", linewidth=.5, zorder=3, legend=False,\n              missing_kwds={"color": "#d9dfe3", "edgecolor": "white", "hatch": "..."})')
s=s.replace('f"ACS tract estimates · {len(tracts_m)} tracts · {int(points.inside_centre_county.sum())} in-county and "','f"ACS tract estimates · {len(tracts_m)} tracts (1 undefined denominator) · {int(points.inside_centre_county.sum())} in-county and "')
s=s.replace('poverty_rate_pct\", with recorded OPEN', 'poverty_rate_pct\", with recorded OPEN')
s=s.replace('poverty figures are estimates and may have sampling uncertainty.', 'poverty figures are estimates and may have sampling uncertainty. One tract has a zero poverty-universe estimate, so its rate is undefined and it is rendered as no data.')
open(p,'w').write(s)
