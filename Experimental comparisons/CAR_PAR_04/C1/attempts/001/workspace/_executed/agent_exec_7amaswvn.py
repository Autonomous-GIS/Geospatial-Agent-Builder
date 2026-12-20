import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py'); s=open(p).read(); s=s.replace('xytext=(-12, -38),','xytext=(-155, -28),'); open(p,'w').write(s)
