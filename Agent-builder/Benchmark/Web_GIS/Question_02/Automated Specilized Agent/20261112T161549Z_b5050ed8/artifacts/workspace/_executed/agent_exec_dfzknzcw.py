import shutil, importlib.util
for x in ['node','qjs','js','deno','bun','chromium','google-chrome','firefox']:
 print(x,shutil.which(x))
for x in ['esprima','js2py','quickjs','selenium','playwright']:
 print('py',x, bool(importlib.util.find_spec(x)))
