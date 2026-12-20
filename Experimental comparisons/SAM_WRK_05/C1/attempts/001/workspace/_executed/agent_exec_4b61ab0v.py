import pathlib,os,subprocess,sys
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']);p=ws/'analysis.py';s=p.read_text();s=s.replace("selected = selected.drop(columns=['total_population_est','poverty_universe_est','below_poverty_est'], errors='ignore')\n","")
p.write_text(s)
r=subprocess.run([sys.executable,str(p)],capture_output=True,text=True);print(r.stdout);print(r.stderr);print(r.returncode)