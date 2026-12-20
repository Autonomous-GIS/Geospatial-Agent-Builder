import csv,os,collections,statistics
p=os.path.join(os.environ['AGENT_WORKSPACE'],'results.csv')
with open(p) as f: rows=list(csv.DictReader(f))
print('rows',len(rows),'unique ids',len(set(r['LINEARID'] for r in rows)),'codes',collections.Counter(r['county_geoid'] for r in rows).most_common(12))
lens=[float(r['within_county_length_m']) for r in rows]
print('zero',sum(x==0 for x in lens),'sum km',sum(lens)/1000,'minmax',min(lens),max(lens),'null ids',sum(not r['LINEARID'] for r in rows))
print('samples',rows[:3])