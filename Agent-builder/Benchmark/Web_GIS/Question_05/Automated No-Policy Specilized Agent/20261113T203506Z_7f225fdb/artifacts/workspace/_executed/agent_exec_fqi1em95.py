import importlib.util
for m in ['esprima','quickjs','selenium','playwright']:
 print(m, bool(importlib.util.find_spec(m)))
