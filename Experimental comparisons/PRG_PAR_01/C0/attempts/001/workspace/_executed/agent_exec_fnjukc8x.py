import os, pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'test_nearest.py'
s=p.read_text().replace('import unittest\n\nimport pandas as pd','import unittest\nimport math\n\nimport pandas as pd')
s=s.replace('distance = 2 * 3958.7613 * __import__("math").asin(__import__("math").sin(__import__("math").radians(1.0) / 2)','distance = 3958.7613 * math.radians(1.0)')
p.write_text(s)
print('fixed')