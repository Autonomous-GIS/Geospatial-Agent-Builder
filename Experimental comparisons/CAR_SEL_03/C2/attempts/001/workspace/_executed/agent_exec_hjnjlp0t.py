from pathlib import Path
import os,subprocess,sys
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text().replace("pima_table = table.loc[table[key].str.startswith('04019')].copy()", "pima_table = table.loc[table[key].str.startswith('04019')].copy().rename(columns={'NAME':'tract_name'})")
s=s.replace("pima_table[[key, 'NAME', 'total_population_est'", "pima_table[[key, 'tract_name', 'total_population_est'")
s=s.replace("export_cols = [key, 'NAME', 'total_population_est'", "export_cols = [key, 'tract_name', 'total_population_est'")
p.write_text(s)
r=subprocess.run([sys.executable,str(p)],capture_output=True,text=True)
print('exit',r.returncode);print('stdout',r.stdout);print('stderr',r.stderr[-1500:])