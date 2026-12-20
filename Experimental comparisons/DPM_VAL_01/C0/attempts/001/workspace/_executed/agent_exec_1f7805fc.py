import pandas as pd,os,re
D=os.environ['AGENT_DATA_DIR']; a=pd.read_csv(os.path.join(D,'acs_fl.csv'),dtype={'GEOID':'string','state':'string','county':'string','tract':'string'});
miss=a.median_household_income_usd_est.isna()
print('missing income population >0',int((miss&a.total_population_est.gt(0)).sum()),'zero pop',int((miss&a.total_population_est.eq(0)).sum()),'poverty universe positive missing inc',int((miss&a.poverty_universe_est.gt(0)).sum()))
print('other zero pop count',int(a.total_population_est.eq(0).sum()),'poverty universe 0',int(a.poverty_universe_est.eq(0).sum()))
# names parse: County component and tract number from ACS text
print('name regex count',a.NAME.str.match(r'^Census Tract [^;]+; .+ County; Florida$').sum(), 'n',len(a))
print('names inconsistent based code per county?',a.assign(nm=a.NAME.str.extract(r'; (.*?); Florida',expand=False)).groupby('county').nm.nunique().max())
print(a.loc[miss & a.total_population_est.gt(0),['GEOID','NAME','total_population_est','poverty_universe_est','below_poverty_est']].to_string(index=False))