import pandas as pd,os
x=pd.read_csv(os.path.join(os.environ['AGENT_WORKSPACE'],'county_classes.csv'))
for col in ['quantile_class','natural_breaks_class']:
 print('\n',col)
 for k,g in x.groupby(col):
  print(k,len(g),g.county_name.tolist())
print('all files',[(f,os.path.getsize(os.path.join(os.environ['AGENT_WORKSPACE'],f))) for f in ['pa_density_map_a.png','pa_density_map_b.png','county_classes.csv']])