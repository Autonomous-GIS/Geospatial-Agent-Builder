import importlib.util,shutil
for m in ['esprima','js2py','quickjs','playwright','selenium','bs4']:
 print(m, bool(importlib.util.find_spec(m)))
for p in ['chromium','chromium-browser','google-chrome','firefox','node','qjs','deno']:
 print(p,shutil.which(p))