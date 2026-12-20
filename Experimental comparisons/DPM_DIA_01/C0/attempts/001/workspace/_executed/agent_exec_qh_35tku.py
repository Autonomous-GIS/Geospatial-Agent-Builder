import os
p=os.environ['AGENT_WORKSPACE']+'/review_notes.md'
s=open(p).read().replace('`RTTYP` has seven observed values (`M`, `O`, `S`, `I`, `C`, `U`, plus null); no unrecognized values were found in the supplied King-tagged subset. The original codes are retained rather than interpreted as a complete access/ownership classification.','`RTTYP` has six observed non-null codes (`M`, `O`, `S`, `I`, `C`, `U`) plus null; no other tokens occur in the supplied King-tagged subset. The code meanings were not independently verified against a supplied codebook, and the original codes are retained rather than interpreted as a complete access/ownership classification.')
open(p,'w').write(s)
print('updated')