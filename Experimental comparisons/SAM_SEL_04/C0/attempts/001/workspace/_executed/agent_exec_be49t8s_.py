import os
p=os.environ['AGENT_WORKSPACE']+'/analysis.py'
s=open(p).read()
s=s.replace('''    if (centre["poverty_universe_est"] <= 0).any() or not centre.geometry.is_valid.all():
        raise ValueError("Invalid poverty denominator or invalid tract geometry")

    centre["poverty_rate"] = centre["below_poverty_est"] / centre["poverty_universe_est"]
    median = float(centre["poverty_rate"].median())  # unweighted median across tracts
    selected = centre.loc[centre["poverty_rate"] >= median].copy().sort_values("GEOID")
''','''    if (centre["poverty_universe_est"] < 0).any() or not centre.geometry.is_valid.all():
        raise ValueError("Invalid poverty denominator or invalid tract geometry")

    # A zero poverty universe has no defined rate and is omitted from the median
    # and connectivity analysis rather than being assigned an artificial zero.
    centre["poverty_rate"] = centre["below_poverty_est"].div(
        centre["poverty_universe_est"].where(centre["poverty_universe_est"] > 0)
    )
    valid = centre["poverty_rate"].notna()
    median = float(centre.loc[valid, "poverty_rate"].median())  # unweighted median
    selected = centre.loc[centre["poverty_rate"].ge(median)].copy().sort_values("GEOID")
''')
s=s.replace('''The tract-level poverty rate is `below_poverty_est / poverty_universe_est`. The threshold is the **unweighted median across the 41 Centre County tracts** ({median:.4%}); a tract qualifies when its rate is greater than or equal to that median. This yields {len(ids)} qualifying tracts. Connected components are computed only among qualifying tracts.
''','''The tract-level poverty rate is `below_poverty_est / poverty_universe_est`. The threshold is the **unweighted median across tracts with a defined rate** ({median:.4%}; {int(valid.sum())} of 41 tracts). The one tract with a zero poverty universe has an undefined rate and is omitted rather than treated as zero. A tract qualifies when its rate is greater than or equal to the median. This yields {len(ids)} qualifying tracts. Connected components are computed only among qualifying tracts.
''')
open(p,'w').write(s)
print('patched')