import shutil, importlib.util
for cmd in ['js','qjs','quickjs','d8','nodejs','jsc','gjs']: print(cmd,shutil.which(cmd))
for mod in ['esprima','js2py','quickjs','dukpy','playwright']:print(mod, bool(importlib.util.find_spec(mod)))