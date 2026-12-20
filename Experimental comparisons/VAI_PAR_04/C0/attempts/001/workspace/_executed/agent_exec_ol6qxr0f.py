import os,csv
ws=os.environ['AGENT_WORKSPACE']
print(open(os.path.join(ws,'denominator_check.csv')).read())
n=open(os.path.join(ws,'decision_note.md')).read()
print('note words',len(n.split()))
print(n)
