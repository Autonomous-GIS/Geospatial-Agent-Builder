from pathlib import Path
import os, subprocess, sys
w=Path(os.environ['AGENT_WORKSPACE'])
code=(w/'analysis.py').read_text().replace('str(OUT/"analysis.py")],','str(OUT/"analysis.py"), str(OUT/"decision_note.md")],')
(w/'analysis.py').write_text(code)
note='''# Decision note — Florida recorded hospital beds per resident

**Result.** Using 2024 county population, the primary indicator—known bed counts at records marked OPEN, across all listed facility types—is 71,334 recorded beds statewide, or **3.052 per 1,000 residents**. This is not a complete count: 7 of 342 OPEN records have unknown beds, in Escambia (1), Hillsborough (3), Okaloosa (1), and Orange (2). Excluding unknown beds from the sum and hypothetically assigning them zero produce identical rates and rankings, because no replacement capacity is observed. Zero is only a boundary assumption, not evidence. The inputs do not support a finite upper bound for missing capacity.

**Operating-status sensitivity.** Including all 7 CLOSED records adds 754 recorded beds; the statewide rate becomes **3.084/1,000** (+1.1%). Rates change in the seven counties with a closed record; **29/67 county rank positions change** (Spearman rank correlation 0.988; ties use minimum rank). That all-status measure is a historical/inventory comparison, not an availability estimate.

**Facility-class sensitivity.** The broad inventory mixes general acute, psychiatric, long-term care, rehabilitation, military, children’s and other types. Restricting to OPEN GENERAL ACUTE CARE records yields **2.528/1,000**; **60/67 county ranks change** versus the broad OPEN comparison (Spearman 0.917). The leading counties also change: broad—Baker, Gadsden, Union; acute-only—Union, Gadsden, Alachua. Rankings therefore depend materially on facility definition as well as bed completeness.

Rates are summed county-assigned recorded beds divided by county residents, not beds available to county residents exclusively. They do not establish staffing, current operational status, occupancy, service mix, capacity for a particular specialty, access across county borders, or actual care received. The inventory’s reference date is not supplied. Zero-rate counties mean no eligible record in this input, not proof of no care. Use as a screening comparison only; validate current staffed/available capacity before planning or access claims.
'''
(w/'decision_note.md').write_text(note)
r=subprocess.run([sys.executable,str(w/'analysis.py')],capture_output=True,text=True)
print(r.returncode,r.stdout,r.stderr)
print('words',len(note.split()))