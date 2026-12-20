import os,pathlib,subprocess,sys
W=pathlib.Path(os.environ['AGENT_WORKSPACE']); p=W/'analysis.py'; s=p.read_text().replace('KING_FIPS = "53033"\n','');p.write_text(s)
n=W/'decision_note.md';s=n.read_text().replace('The supplied layers did not identify a data vintage.','A data vintage was not apparent in the supplied layer attributes.');n.write_text(s)
t=subprocess.run([sys.executable,'-m','pytest','-q',str(W/'test_analysis.py')],cwd=W,capture_output=True,text=True,timeout=120)
print(t.returncode,t.stdout,t.stderr[:300])
print('deliverables',[(x.name,x.stat().st_size) for x in [W/'results.csv',W/'analysis.py',W/'test_analysis.py',W/'decision_note.md']])
