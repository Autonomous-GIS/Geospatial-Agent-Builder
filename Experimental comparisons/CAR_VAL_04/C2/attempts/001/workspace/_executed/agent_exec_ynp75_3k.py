import os,csv
p=os.path.join(os.environ['AGENT_WORKSPACE'],'map_data.csv')
print(open(p).read())