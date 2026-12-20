import mapclassify, numpy as np
vals=k.rate.dropna().values
q=mapclassify.Quantiles(vals,k=5); j=mapclassify.NaturalBreaks(vals,k=5)
print('q',q.bins, q.counts); print('jenks',j.bins,j.counts)
qtop=set(k.loc[k.rate>=q.bins[-2],'GEOID']); jtop=set(k.loc[k.rate>j.bins[-2],'GEOID'])
print(len(qtop),len(jtop),'overlap',len(qtop&jtop),'union',len(qtop|jtop),'Jaccard',len(qtop&jtop)/len(qtop|jtop))
print('q top rate min',k[k.GEOID.isin(qtop)].rate.min(),'jenks top min',k[k.GEOID.isin(jtop)].rate.min())
print('not in both quant top list',k[k.GEOID.isin(qtop^jtop)][['GEOID','rate']].sort_values('rate').to_string(index=False))
print('highest',k.sort_values('rate',ascending=False)[['NAME_geo','rate','GEOID']].head(15).to_string(index=False))