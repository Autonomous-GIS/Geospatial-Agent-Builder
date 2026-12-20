import shutil, importlib.util
print('node',shutil.which('node'),'chromium',shutil.which('chromium'),'firefox',shutil.which('firefox'))
for m in ['playwright','selenium','pyppeteer']:
 print(m, bool(importlib.util.find_spec(m)))