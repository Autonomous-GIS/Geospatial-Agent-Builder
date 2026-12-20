import os
ws=os.environ['AGENT_WORKSPACE']; src=os.path.join(ws,'_executed','agent_exec_lnzcjfe7.py'); s=open(src).read()
s=s.replace("context=joined[['GEOID','NAME','poverty_universe_est','below_poverty_est','total_population_est']].copy()", "context=joined[['GEOID','NAME_y','poverty_universe_est','below_poverty_est','total_population_est']].copy()")
s=s.replace("context=context.rename(columns={'NAME':'tract_name','poverty_universe_est':'poverty_universe_est','below_poverty_est':'below_poverty_est'})", "context=context.rename(columns={'NAME_y':'tract_name','poverty_universe_est':'poverty_universe_est','below_poverty_est':'below_poverty_est'})")
s=s.replace("if not np.allclose(lm.Is,z*lag,rtol=1e-8,atol=1e-8): raise ValueError('Local Moran statistic alignment check failed')", "if not np.allclose(lm.Is,((len(y)-1)/len(y))*z*lag,rtol=1e-8,atol=1e-8): raise ValueError('Local Moran statistic alignment check failed')")
exec(compile(s,src,'exec'))