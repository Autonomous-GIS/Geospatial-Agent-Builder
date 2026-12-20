import os
ws=os.environ['AGENT_WORKSPACE']
note='''# Decision note: 2024 PM₂.₅ observation completeness

**Definition.** Coverage is the number of distinct local calendar days in 2024 with a non-missing recorded daily PM₂.₅ value at a physical site, divided by 366 (2024 is a leap year). Site identity is state + county + site number; POC values are treated as separate samplers/channels, not separate physical sites. The classes are <25%, 25–<75%, and ≥75%.

**Result.** The supplied records identify five physical King County sites across 2023–2024. Four have 2024 observations and each is ≥75%: site 30, 359 days (98.1%); site 57, 361 (98.6%); site 69, 359 (98.1%); and site 80, 351 (95.9%). Site 2004 has zero recorded days in 2024 (<25%). No site falls in the 25–<75% class.

**Inclusion decision and caveat.** Site 2004 is retained as a zero-coverage location because it is a physical site recorded in the supplied data (in 2023), even though no 2024 daily value is present. That does not establish whether the monitor was closed, inactive, or simply absent from this extract in 2024. Coverage describes presence of supplied daily values, not data validity beyond non-missingness or regulatory completeness.

**Files.** `map.png` maps sites on the supplied King County boundary; `map_data.csv` provides counts, percentages, and classes; `analysis.py` reproduces both from the read-only inputs.
'''
open(os.path.join(ws,'decision_note.md'),'w').write(note)
import re, pandas as pd
print('words',len(re.findall(r"\b[\w–<≥.%]+\b",note)))
print('outputs',[(f,os.path.getsize(os.path.join(ws,f))) for f in ['map.png','map_data.csv','decision_note.md','analysis.py']])
print(pd.read_csv(os.path.join(ws,'map_data.csv')).to_string(index=False))
