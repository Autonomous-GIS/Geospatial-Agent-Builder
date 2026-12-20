import os,pathlib,re
APP=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'brooklyn-webgis'
p=APP/'serve.py';s=p.read_text().replace('"fields": ["nta2020", "ntaname", "ntaabbrev", "ntatype", "cdta2020", "cdtaname", "boroname", "school_record_count"]','"fields": [":id", ":version", ":created_at", ":updated_at", "borocode", "boroname", "countyfips", "nta2020", "ntaname", "ntaabbrev", "ntatype", "cdta2020", "cdtaname", "shape_leng", "shape_area", "school_record_count"]')
p.write_text(s)
p=APP/'index.html';s=p.read_text().replace('<strong>12</strong><span>school district values</span>','<strong>12</strong><span>distinct Geographic values</span>')
s=s.replace("['School district',s.properties.Geographic]","['Geographic field',s.properties.Geographic]")
s=s.replace('School records include name, ATS, building/location codes, and school district.','School records include name, ATS, building/location codes, and the source Geographic field.')
p.write_text(s)
p=APP/'README.md';s=p.read_text().replace('school district, latitude, or longitude fields','Geographic field, latitude, or longitude fields').replace('school district. The school file','Geographic field. The school file').replace('12 school district values','12 distinct Geographic-field values')
s=s.replace('School records include name, ATS, building/location codes, and school district.','School records include name, ATS, building/location codes, and the source Geographic field.')
p.write_text(s)
print('updated descriptive labels')