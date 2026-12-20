import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'audit_note.md')
s=open(p,encoding='utf-8').read()
s=s.replace('In total, the selected lines measure **24,385.9 km**; **24,109.6 km** intersects King and **276.3 km** lies outside it by this measure.','In total, the selected lines measure **24,385.9 km**; **24,109.6 km** intersects King and **276.3 km** lies outside it by this measure. Of the 515 records with no King overlap, 470 intersect another Washington county polygon by more than 1 m; the remaining 45 have no >1 m line intersection with any supplied Washington county polygon. The largest-overlap county is not King for 524 records: Kittitas (355), Pierce (109), Snohomish (44), or Chelan (16).')
open(p,'w',encoding='utf-8').write(s)
print(s.split('## Method')[0])