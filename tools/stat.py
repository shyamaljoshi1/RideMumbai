import pyarrow.parquet as pq, collections
s=pq.read_table('data/segment.parquet',columns=['subtype','class','level_rules','width_rules']).to_pylist()
print(collections.Counter((r['subtype'],r['class']) for r in s).most_common(40)); print([r['level_rules'] for r in s if r['level_rules']][:3])
b=pq.read_table('data/building.parquet',columns=['height','num_floors','class','names']).to_pylist()
print(len(b),sum(r['height'] is not None for r in b),sum(r['num_floors'] is not None for r in b),sum(r['names'] is not None for r in b));print(collections.Counter(r['class'] for r in b).most_common(20))
for f in('water','land_use','land','infra'):
  print(f,collections.Counter((r['subtype'],r['class']) for r in pq.read_table(f'data/{f}.parquet',columns=['subtype','class']).to_pylist()).most_common(35))
L=["Gateway of India","Chhatrapati Shivaji","Taj Mahal Palace","Rajabai","Antilia","Siddhivinayak","Haji Ali","Mount Mary","Wankhede","Sea Link","Palais Royale","Lokhandwala Minerva","World One","World View","DY Patil","D Y Patil","Municipal Corporation","Bombay Stock","Phiroze","Trident","Air India","Imperial"]
import pyarrow.compute as pc
from shapely import wkb
t=pq.read_table('data/building.parquet',columns=['names','height','num_floors','geometry']).filter(pc.is_valid(pc.field('names')))
for r in t.to_pylist():
  n=r['names']['primary']or''
  if any(x.lower() in n.lower() for x in L):
    c=wkb.loads(r['geometry']).centroid; print(n[:60],r['height'],r['num_floors'],round(c.x,5),round(c.y,5))
