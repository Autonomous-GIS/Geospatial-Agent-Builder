import os
from pathlib import Path
f=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'; s=f.read_text()
s=s.replace("_, inverse, counts = np.unique(np.asarray(keys, dtype=object), return_inverse=True, return_counts=True)\nkeep = counts[inverse] == 1", "_, first_idx, inverse, counts = np.unique(np.asarray(keys, dtype=object), return_index=True, return_inverse=True, return_counts=True)\nkeep = np.zeros(len(keys), dtype=bool)\nkeep[first_idx] = True")
s=s.replace("# sensitivity, not automatic deletion: coincident roads can have distinct semantics.", "# sensitivity, retaining one representative per exact geometry; not automatic deletion,")
s=s.replace("# sensitivity, not automatic deletion: coincident roads can have distinct semantics.", "# sensitivity, retaining one representative per exact geometry; not automatic deletion.")
f.write_text(s)
print('patched line')
for line in s.splitlines():
 if 'np.unique' in line or 'sensitivity' in line: print(line)
