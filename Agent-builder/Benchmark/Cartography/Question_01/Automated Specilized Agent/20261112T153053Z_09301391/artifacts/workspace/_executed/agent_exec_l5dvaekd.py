import os, glob
print('data', os.environ.get('AGENT_DATA_DIR'))
print(glob.glob(os.path.join(os.environ['AGENT_DATA_DIR'],'**','*'),recursive=True)[:30])