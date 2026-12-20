from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
s=s.replace('''    if (county["poverty_universe_est"] <= 0).any() or (county[numeric_cols] < 0).any().any():
        raise ValueError("Invalid non-positive poverty universe or negative estimate")
    county["estimated_poverty_rate"] = (
        county["below_poverty_est"] / county["poverty_universe_est"])
    if (county["estimated_poverty_rate"] > 1).any():
        raise ValueError("Below-poverty estimate exceeds poverty universe")

    # Standard pandas linear-interpolated 75th percentile over Centre County tracts.
    cutoff = float(county["estimated_poverty_rate"].quantile(0.75, interpolation="linear"))
    county["qualifies"] = county["estimated_poverty_rate"] >= cutoff
''','''    if (county[numeric_cols] < 0).any().any():
        raise ValueError("Population/poverty estimates contain negative values")
    county["rate_available"] = county["poverty_universe_est"] > 0
    county["estimated_poverty_rate"] = np.nan
    county.loc[county["rate_available"], "estimated_poverty_rate"] = (
        county.loc[county["rate_available"], "below_poverty_est"] /
        county.loc[county["rate_available"], "poverty_universe_est"])
    if (county.loc[county["rate_available"], "estimated_poverty_rate"] > 1).any():
        raise ValueError("Below-poverty estimate exceeds poverty universe")

    # A zero denominator gives an undefined rate, so omit it from percentile calculation.
    valid_rates = county.loc[county["rate_available"], "estimated_poverty_rate"]
    if valid_rates.empty:
        raise ValueError("No Centre County tracts have a positive poverty universe")
    # Standard pandas linear-interpolated 75th percentile over calculable rates.
    cutoff = float(valid_rates.quantile(0.75, interpolation="linear"))
    county["qualifies"] = county["rate_available"] & (county["estimated_poverty_rate"] >= cutoff)
''')
s=s.replace('''    columns = ["GEOID", "NAME", "total_population_est", "poverty_universe_est",
               "below_poverty_est", "estimated_poverty_rate",
''','''    columns = ["GEOID", "NAME", "total_population_est", "poverty_universe_est",
               "below_poverty_est", "rate_available", "estimated_poverty_rate",
''')
s=s.replace('''The tract-level estimated poverty rate is `below_poverty_est / poverty_universe_est`. Among {len(county)} Centre County tracts, the 75th-percentile cutoff is''','''The tract-level estimated poverty rate is `below_poverty_est / poverty_universe_est`. Among {int(county['rate_available'].sum())} Centre County tracts with a positive poverty universe (out of {len(county)} total), the 75th-percentile cutoff is''')
s=s.replace('''Group coverage is the sum of `total_population_est` for member tracts, not the sum of the poverty universe. `results.csv` includes all county tracts; nonqualifying tracts have no group ID.''','''Group coverage is the sum of `total_population_est` for member tracts, not the sum of the poverty universe. `results.csv` includes all county tracts; nonqualifying tracts have no group ID. A tract with a zero poverty-universe estimate has an undefined rate and is excluded from the percentile and qualification.''')
p.write_text(s)
