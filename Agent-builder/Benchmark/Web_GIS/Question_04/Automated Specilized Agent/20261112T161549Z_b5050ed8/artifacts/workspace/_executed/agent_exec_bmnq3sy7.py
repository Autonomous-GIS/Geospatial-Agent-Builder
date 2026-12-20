import shutil,os
for p in ['js','javascript','jsc','gjs','xpcshell','smjs','quickjs','qjs','bun','nodejs','mozjs']:
 print(p,shutil.which(p))