import os
W=os.environ['AGENT_WORKSPACE']; p=W+'/analysis.py'; s=open(p).read()
s=s.replace("Pima has more OPEN records per resident than Pinal, but fewer general-acute records per resident (Pinal's records are more heavily acute-care in mix).", "Pima has both more OPEN records and a slightly higher general-acute record rate per resident than Pinal; however, general acute care forms a larger share of Pinal's smaller OPEN-record total (4/6 versus 9/21).")
open(p,'w').write(s)
print(open(W+'/results.csv').read().splitlines()[0]); print(open(W+'/results.csv').read().splitlines()[1])
