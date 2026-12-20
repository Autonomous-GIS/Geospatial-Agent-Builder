import os,pathlib,csv,json
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
print((w/'results.csv').read_text()[:2500])
print('script lines',len((w/'analysis.py').read_text().splitlines()))