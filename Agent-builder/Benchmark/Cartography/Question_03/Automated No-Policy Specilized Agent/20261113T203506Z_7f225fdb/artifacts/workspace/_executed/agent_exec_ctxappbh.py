import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'brooklyn_older_adults_parks_brief.pdf')
print(open(p,'rb').read(1000))