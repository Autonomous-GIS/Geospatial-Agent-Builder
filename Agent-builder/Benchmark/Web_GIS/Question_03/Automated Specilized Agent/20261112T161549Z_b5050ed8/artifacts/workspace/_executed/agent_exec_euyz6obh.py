import os,pathlib,re,json,zipfile
W=pathlib.Path(os.environ['AGENT_WORKSPACE']);A=W/'brooklyn-webgis';p=A/'serve.py';s=p.read_text()
s=s.replace('[-74.0418964311, 40.5695299945, -73.8335592381, 40.7391279536]','[-74.04189643110396, 40.56952999448685, -73.83355923814358, 40.73912795363713]')
s=s.replace('[-74.0381030004, 40.5740289998, -73.86296099997, 40.7269700003]','[-74.0381030003599, 40.5740289997897, -73.8629609999692, 40.7269700002953]')
p.write_text(s)
# Check extent metadata literals against inspected source bounds
checks={'neighborhoods':[-74.04189643110396,40.56952999448685,-73.83355923814358,40.73912795363713],'schools':[-74.0381030003599,40.5740289997897,-73.8629609999692,40.7269700002953]}
assert str(checks['neighborhoods']) in s and str(checks['schools']) in s
z=W/'brooklyn-webgis.zip'
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as f:
 for fp in A.rglob('*'):
  if fp.is_file():f.write(fp,pathlib.Path('brooklyn-webgis')/fp.relative_to(A))
print('metadata extents replaced with source bounds; package refreshed',z.stat().st_size)
