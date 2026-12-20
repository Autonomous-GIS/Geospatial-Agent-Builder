import pathlib,os
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'fl_county_poverty.csv'
print(p.read_text().splitlines()[:4])