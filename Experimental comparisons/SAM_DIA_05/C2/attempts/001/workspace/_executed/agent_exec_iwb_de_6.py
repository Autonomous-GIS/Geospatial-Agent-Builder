import os
w=os.environ['AGENT_WORKSPACE']; p=w+'/decision_note.md'; s=open(p).read()
s=s.replace('Road-source completeness and topology were not independently verified.','Inventory vintage, completeness, and topology were not verified.')
s=s.replace('Census ALAND, exact-geometry duplicate sensitivity and boundary overlap were also checked.','Census ALAND, exact-geometry duplicate sensitivity and boundary overlap were also checked. EPSG:5070 sensitivity changed densities by ≤0.52% and preserved the top-five ranks.')
open(p,'w').write(s)
print('words',len(s.split()))