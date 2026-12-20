import pathlib,pandas as pd
ws=pathlib.Path(__import__('os').environ['AGENT_WORKSPACE']); p=ws/'road_attribute_audit.csv'
a=pd.read_csv(p,low_memory=False)
m=(a.field=='geometry')&(a.check=='clipped length')
assert int(m.sum())==1
a.loc[m,'count']=24109.573704
a.loc[m,'value']='sum length km'
a.loc[m,'notes']='EPSG:32610 planar length after clipping; exact computed sum is 24,109.573704 km; all source MTFCC classes included.'
a.to_csv(p,index=False)
print(a.loc[m].to_dict('records'))