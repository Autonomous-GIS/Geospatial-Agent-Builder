import os,pathlib
w=pathlib.Path(os.environ['AGENT_WORKSPACE']);p=w/'analysis.py';s=p.read_text()
s=s.replace('nearest_tie_count_1m=0, runner_up_margin_km=np.nan)', 'nearest_tie_count_within_tolerance=0, tie_tolerance_km=tie_tolerance_km, runner_up_margin_km=np.nan)')
s=s.replace('nearest_tie_count_1m=tied,\n                runner_up_margin_km=', 'nearest_tie_count_within_tolerance=tied, tie_tolerance_km=tie_tolerance_km,\n                runner_up_margin_km=')
p.write_text(s)
p=w/'test_analysis.py';s=p.read_text().replace('nearest_tie_count_1m','nearest_tie_count_within_tolerance');p.write_text(s)
p=w/'decision_note.md';s=p.read_text().replace('the runner-up and a count of candidates within 1 m of the minimum (a sensitivity flag, not a separate winner).','the runner-up and a count of candidates within a 1 m default tolerance (the tolerance is recorded in the CSV; it is a sensitivity flag, not a separate winner).');p.write_text(s)
