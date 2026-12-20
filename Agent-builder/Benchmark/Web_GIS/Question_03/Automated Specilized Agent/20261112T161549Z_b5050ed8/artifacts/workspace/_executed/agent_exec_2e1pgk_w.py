import importlib.util,shutil,os
for p in ['js2py','esprima','selenium','playwright']:
 print(p, bool(importlib.util.find_spec(p)))
print('browsers',[(x,shutil.which(x)) for x in ['chromium','chromium-browser','google-chrome','firefox','node','qjs','quickjs','js']])