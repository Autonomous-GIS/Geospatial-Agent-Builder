import os
for p,ds,fs in os.walk(os.environ['AGENT_DATA_DIR']):
    print(p, fs[:20])