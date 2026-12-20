import os,json
r=json.load(open(os.path.join(os.environ['AGENT_WORKSPACE'],'pa_data_test_report.json')))
print(json.dumps(r['metrics'],indent=2))