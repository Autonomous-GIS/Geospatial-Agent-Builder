import os,csv
w=os.environ['AGENT_WORKSPACE']
for f in ['low_elevation_development.csv','diagnostic_comparison.csv']:
 print('\n'+f); print(open(os.path.join(w,f)).read())
print('\nAUDIT preview'); print(open(os.path.join(w,'audit.md')).read()[:1100])
