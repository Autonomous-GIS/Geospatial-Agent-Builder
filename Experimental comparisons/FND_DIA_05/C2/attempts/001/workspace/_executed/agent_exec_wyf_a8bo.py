import os,pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'decision_note.md'; t=p.read_text()
t=t.replace('whose annual monitored-site mean was 5.09. Stevens is #6 by maximum but #2 typical; Whatcom is #11 versus #7.', 'whose annual monitored-site mean was 5.09. Pierce’s maximum is 5.6 times its pooled site-day 95th percentile (13.74); Yakima’s is 3.2 times (18.30). These percentiles are descriptive of sampled site-days, not countywide distributions. Stevens is #6 by maximum but #2 typical; Whatcom is #11 versus #7.')
t=t.replace('Support is 22 physical sites across 12 counties; seven counties have only one site.', 'Support is 22 physical sites across 12 counties; all 22 coordinates fall inside their reported county polygon, but seven counties have only one site.')
p.write_text(t); print('words',len(t.split()))
