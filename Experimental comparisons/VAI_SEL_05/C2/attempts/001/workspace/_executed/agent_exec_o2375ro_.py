from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
needle='''            emit(indicator, duration, "Harris minus Travis",
                 a["mean_ug_m3"] - b["mean_ug_m3"], None, None,
                 min(a["n_calendar_dates"], b["n_calendar_dates"]),
                 coverage="Harris and Travis summaries use stated policy",
                 note="Difference of county summary means; descriptive only.")

result = pd.DataFrame(rows)
'''
replacement='''            emit(indicator, duration, "Harris minus Travis",
                 a["mean_ug_m3"] - b["mean_ug_m3"], None, None,
                 min(a["n_calendar_dates"], b["n_calendar_dates"]),
                 coverage="Harris and Travis summaries use stated policy",
                 note="Difference of county summary means; descriptive only.")

# Influence diagnostic, not the primary estimate: preserve all observations in
# the reported annual mean, but show the effect of omitting Jan 1 (a high-value
# day in Harris) from both eligible networks.
primary = site_day[site_day.sample_duration == "24-HR BLK AVG"]
jan1_means = {}
for c, name in COUNTIES.items():
    z = primary[primary.county_fips == c]
    coverage = z.groupby("site_num").date_local.nunique()
    good = coverage[coverage >= math.ceil(MIN_COVERAGE * 366)].index
    q = z[z.site_num.isin(good) & (z.date_local != pd.Timestamp("2024-01-01"))]
    sm = q.groupby("site_num").value.mean()
    jan1_means[name] = sm.mean()
    emit("equal_site_annual_mean_eligible_excluding_2024-01-01",
         "24-HR BLK AVG", name, sm.mean(), len(sm), len(q),
         q.date_local.nunique(), coverage="eligible sites; Jan 1 omitted for influence check",
         note="Sensitivity only; primary annual estimate retains the observed date.")
emit("equal_site_annual_mean_eligible_excluding_2024-01-01",
     "24-HR BLK AVG", "Harris minus Travis",
     jan1_means["Harris"] - jan1_means["Travis"], None, None, None,
     coverage="eligible sites; Jan 1 omitted for influence check",
     note="Sensitivity only; primary annual estimate retains the observed date.")

result = pd.DataFrame(rows)
'''
assert needle in s
p.write_text(s.replace(needle,replacement))
