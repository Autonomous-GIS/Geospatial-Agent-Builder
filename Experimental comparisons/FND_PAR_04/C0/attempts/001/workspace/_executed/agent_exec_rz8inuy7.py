import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'road_development_sensitivity.csv'); print(open(p).read()[:250])