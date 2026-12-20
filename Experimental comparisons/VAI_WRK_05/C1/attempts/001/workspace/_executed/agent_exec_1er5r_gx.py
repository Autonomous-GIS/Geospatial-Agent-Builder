from pathlib import Path
import os
s=(Path(os.environ['AGENT_WORKSPACE'])/'analysis.py').read_text(); print('\n'.join(f'{i+1}: {l}' for i,l in enumerate(s.splitlines()) if 84<=i+1<=120))