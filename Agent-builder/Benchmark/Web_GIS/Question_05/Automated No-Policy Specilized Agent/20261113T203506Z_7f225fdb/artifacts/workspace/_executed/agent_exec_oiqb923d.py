import os,pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'index.html';s=p.read_text();s=s.replace("===props(activeNta).nta2020?.24:.10", "===props(activeNta).nta2020 ? 0.24 : 0.10")
p.write_text(s); print('fixed ternary')