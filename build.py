import json
from pathlib import Path
from datetime import date
p=Path(__file__).parent
d=json.loads((p/'data.json').read_text())
for key in ('news','fixtures','players','standings','sources'): assert isinstance(d[key],list),key
for key in ('news','fixtures'):
 ids=[r['id'] for r in d[key]]; assert len(ids)==len(set(ids)),key
for f in d['fixtures']:
 date.fromisoformat(f['date']); assert f['endDate'] is None or date.fromisoformat(f['endDate'])>=date.fromisoformat(f['date'])
 if f['time']: assert len(f['time'])==5 and 0<=int(f['time'][:2])<24 and 0<=int(f['time'][3:])<60
assert len(set(p['number'] for p in d['players']))==len(d['players'])
s=json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
(p/'index.html').write_text((p/'template.html').read_text().replace('__DATA__',s),encoding='utf-8')
print('Build OK',len(d['fixtures']),len(d['players']),len(d['news']))
