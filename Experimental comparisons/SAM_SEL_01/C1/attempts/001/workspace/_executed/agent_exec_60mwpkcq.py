import os
ws=os.environ['AGENT_WORKSPACE']
src=os.path.join(ws,'_executed','agent_exec_lnzcjfe7.py')
s=open(src).read()
s=s.replace("if not np.allclose(lm.Is,z*lag,rtol=1e-8,atol=1e-8): raise ValueError('Local Moran statistic alignment check failed')", "if not np.allclose(lm.Is,((len(y)-1)/len(y))*z*lag,rtol=1e-8,atol=1e-8): raise ValueError('Local Moran statistic alignment check failed')")
exec(compile(s,src,'exec'))