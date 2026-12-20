import importlib.util, shutil
for m in ['esprima','quickjs','js2py','dukpy','py_mini_racer']:
 print(m,bool(importlib.util.find_spec(m)))
print('qjs',shutil.which('qjs'),'js',shutil.which('js'),'d8',shutil.which('d8'))
