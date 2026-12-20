import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
s=open(p).read()
s=s.replace("'direct_county_class_histogram':{str(int(k)):int(v) for k,v in zip(*np.unique(cv,return_counts=True))},", "'direct_county_class_histogram':{str(int(k)):int(v) for k,v in zip(*np.unique(cv,return_counts=True))},\n          'county_only_class_histogram':{str(int(k)):int(v) for k,v in zip(*np.unique(data[c_mask & ~union & valid],return_counts=True))},\n          'tract_only_class_histogram':{str(int(k)):int(v) for k,v in zip(*np.unique(data[union & ~c_mask & valid],return_counts=True))},")
open(p,'w').write(s)
print('updated')