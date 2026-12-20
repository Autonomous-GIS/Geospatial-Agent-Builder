import os
print('DATA', os.environ.get('AGENT_DATA_DIR'))
print('WORK',os.environ.get('AGENT_WORKSPACE'))
for root,dirs,files in os.walk(os.environ.get('AGENT_DATA_DIR','') or '.'):
    for f in files[:50]: print(os.path.join(root,f))
    break