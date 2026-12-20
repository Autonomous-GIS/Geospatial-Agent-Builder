import os
w=os.environ['AGENT_WORKSPACE']+'/workflow.md'
s=open(w).read()
s=s.replace('The accounts should not be expected to match exactly; county-to-tract differences reflect source/time-period and estimation differences.', 'The accounts should not be expected to match exactly; county-to-tract differences reflect source/time-period and estimation differences. County percentage differences range from -2.512% to +2.895%; the largest absolute count difference is Chester County (+12,905, or +2.356%), followed by Montgomery County (+11,617, or +1.339%).')
open(w,'w').write(s)
print('updated workflow; bytes',os.path.getsize(w))