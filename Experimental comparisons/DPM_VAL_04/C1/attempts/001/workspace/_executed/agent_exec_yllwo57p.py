import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
s=open(p).read().replace('"eligibility_status":status, "eligible":status if status != "all" else "mixed",','"eligibility_status":status, "eligible":"",')
open(p,'w').write(s)
