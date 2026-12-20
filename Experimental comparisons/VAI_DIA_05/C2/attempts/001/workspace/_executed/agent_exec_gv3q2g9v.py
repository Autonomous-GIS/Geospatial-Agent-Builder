import os,pathlib
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); p=ws/'analysis.py'
s=p.read_text()
s=s.replace('if d.empty or d.pm25_daily_mean.isna().any():\n    raise ValueError("No valid target observations, or PM2.5 values missing")', 'if d.empty or d.pm25_daily_mean.isna().any():\n    raise ValueError("No valid target observations, or PM2.5 values missing")\nif d.units.nunique(dropna=True) != 1:\n    raise ValueError("Target observations do not have a single consistent unit")\nVALUE_UNITS = str(d.units.dropna().iloc[0])')
s=s.replace('out = pd.DataFrame(all_rows)\nout.to_csv', 'out = pd.DataFrame(all_rows)\nout.insert(2, "value_units", VALUE_UNITS)\nout.to_csv')
p.write_text(s)
print('updated analysis.py with a units consistency gate and explicit results.csv units column')