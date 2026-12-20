import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
s=open(p).read().replace('median **{delta.median():+.3f} km**, mean **{delta.mean():+.3f} km**; median absolute difference **{abs_delta.median():.3f} km**', 'median **{delta.median():+.6f} km**, mean **{delta.mean():+.6f} km**; median absolute difference **{abs_delta.median():.3f} km**')
open(p,'w').write(s)
print('updated note precision')