import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
s=open(p).read().replace('    if len(counties) != 39:\n        raise ValueError(f"Expected 39 Washington counties, found {len(counties)}")\n','    if counties.empty:\n        raise ValueError("No Washington counties found")\n')
s=s.replace('    result = aggregate(roads, counties)\n    output_csv.parent.mkdir', '    result = aggregate(roads, counties)\n    if len(result) != 39:\n        raise ValueError(f"Expected all 39 Washington counties, found {len(result)}")\n    output_csv.parent.mkdir')
open(p,'w').write(s)
