import json,os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'skill_task_state.json')
st=json.load(open(p))
print('ops:')
for x in st['operations_completed']: print('-',x)
print('gates:')
for x in st['validation_gates']: print('-',x)
print('artifact exists',os.path.exists(os.path.join(os.environ['AGENT_WORKSPACE'],'school_neighborhood_comparison.csv')))
