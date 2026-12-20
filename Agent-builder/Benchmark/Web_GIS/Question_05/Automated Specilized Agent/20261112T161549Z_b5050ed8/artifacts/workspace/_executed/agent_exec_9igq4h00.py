import zipfile, pathlib, os, json
W=pathlib.Path(os.environ['AGENT_WORKSPACE']);z=zipfile.ZipFile(W/'brooklyn_park_school_explorer.zip')
print('zip test',z.testzip(),'members',len(z.namelist()),'files',z.namelist())
r=json.loads((W/'evaluation_report.json').read_text());print('status:',r['status']);print('coordinate counts',r['integrity_checks']['coordinate_counts']);print('payload',r['integrity_checks']['payload_bytes'])