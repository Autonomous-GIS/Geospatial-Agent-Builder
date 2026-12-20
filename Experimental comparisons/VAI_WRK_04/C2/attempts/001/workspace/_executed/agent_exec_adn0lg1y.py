import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
s=open(p).read().replace("valid=(ds.read_masks(1,window=win)>0) & c_mask", "valid=(ds.read_masks(1,window=win)>0)")
s=s.replace("cv=data[valid]", "cv=data[valid & c_mask]")
open(p,'w').write(s)
print('updated valid policies')