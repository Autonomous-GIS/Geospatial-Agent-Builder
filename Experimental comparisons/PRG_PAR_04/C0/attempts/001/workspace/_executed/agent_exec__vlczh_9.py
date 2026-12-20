import os,csv
p=os.path.join(os.environ['AGENT_WORKSPACE'],'results.csv')
for row in csv.DictReader(open(p)):
 print(row)