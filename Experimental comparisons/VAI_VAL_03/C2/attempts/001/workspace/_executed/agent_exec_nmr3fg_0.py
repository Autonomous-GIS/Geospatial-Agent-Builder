from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
s=s.replace('king["poverty_rate"] = king["below_poverty_est"] / king["poverty_universe_est"]\nking["population"] = king["total_population_est"]\nassert (king["poverty_universe_est"] > 0).all()\nassert king["poverty_rate"].between(0, 1).all()\nassert np.isfinite(king["population"]).all() and (king["population"] > 0).all()', '''# One uninhabited King tract has zero population and zero poverty universe, so\n# its poverty rate is undefined and it carries no population weight; exclude it\n# from the median split and weighted comparison.\nking["population"] = king["total_population_est"]\nking = king[(king["poverty_universe_est"] > 0) & (king["population"] > 0)].copy()\nking["poverty_rate"] = king["below_poverty_est"] / king["poverty_universe_est"]\nassert king["poverty_rate"].between(0, 1).all()\nassert np.isfinite(king["population"]).all() and (king["population"] > 0).all()''')
s=s.replace('The county tract median was {median_rate:.4%}; tracts at or above it form', 'One uninhabited tract (zero population and zero poverty denominator) was excluded because its poverty rate is undefined and it has no population weight. The county median among {len(king)} valid, populated tracts was {median_rate:.4%}; tracts at or above it form')
p.write_text(s)
