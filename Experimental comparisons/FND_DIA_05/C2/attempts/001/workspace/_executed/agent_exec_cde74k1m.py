import os,pathlib
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); p=ws/'decision_note.md'; t=p.read_text(); t=t.replace('Support is 22 physical sites across 12 counties; most county-site series have 348–364 days, but Okanogan includes one site with only 73 days and Snohomish one with 197.', 'Support is 22 physical sites across 12 counties; seven counties have only one site. Most county-site series have 348–364 days, but Okanogan includes one site with only 73 days and Snohomish one with 197.')
p.write_text(t)
print('words',len(t.split()))
