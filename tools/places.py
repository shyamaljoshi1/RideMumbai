import pyarrow.dataset as ds, pyarrow.compute as pc, pyarrow.fs as fs, json
R="overturemaps-us-west-2/release/2026-12-16.0"
F=fs.S3FileSystem(anonymous=True,region='us-west-2',connect_timeout=20,request_timeout=60)
d=ds.dataset(R+"/theme=places/type=place/",filesystem=F,format='parquet')
print(d.schema.names)
b=pc.field('bbox','xmin'),pc.field('bbox','xmax'),pc.field('bbox','ymin'),pc.field('bbox','ymax')
f=(b[0]>72.77)&(b[1]<73.14)&(b[2]>18.88)&(b[3]<19.30)
cols=[c for c in ['names','categories','taxonomy','basic_category','confidence','bbox','addresses','brand','operating_status'] if c in d.schema.names]
t=d.to_table(filter=f,columns=cols);print(t.num_rows)
import pyarrow.parquet as pq;pq.write_table(t,'work/places.parquet')
