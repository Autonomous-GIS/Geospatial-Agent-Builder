from pathlib import Path
p=Path('analysis.py'); s=p.read_text(); s=s.replace('import math\nfrom pathlib import Path\nimport unittest','import math\nimport os\nfrom pathlib import Path\nimport unittest').replace('if __name__ == "__main__":\n    import os\n    main()','if __name__ == "__main__":\n    main()'); p.write_text(s)
import runpy, sys, os
sys.argv=['analysis.py','--data-dir',os.environ['AGENT_DATA_DIR'],'--output-dir',os.environ['AGENT_WORKSPACE']]
runpy.run_path('analysis.py',run_name='__main__')