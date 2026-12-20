import os,pandas as pd
p=os.path.join(os.environ['AGENT_WORKSPACE'],'brooklyn_park_property_screen.csv'); d=pd.read_csv(p)
# all both below median
mp=d.m2_per_person.median(); mc=d.within_400m_pct.median()
x=d[(d.m2_per_person<mp)&(d.within_400m_pct<mc)].sort_values('m2_per_person')
print('medians',mp,mc,'n',len(x))
print(x[['nta2020','ntaname','total_population_estimate','park_property_fraction_pct','m2_per_person','within_400m_pct']].to_string(index=False,formatters={'total_population_estimate':'{:,.0f}'.format,'park_property_fraction_pct':'{:.2f}%'.format,'m2_per_person':'{:.2f}'.format,'within_400m_pct':'{:.1f}%'.format}))