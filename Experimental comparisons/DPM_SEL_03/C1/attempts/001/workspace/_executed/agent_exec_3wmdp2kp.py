import os
s=open(os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')).read(); i=s.index('Treat the clipped'); print(s[i:i+850])