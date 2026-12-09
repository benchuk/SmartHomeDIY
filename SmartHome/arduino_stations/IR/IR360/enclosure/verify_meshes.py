"""Check delivered binary STLs using standard Python, independently of the CAD mesh exporter."""
import json, math, struct
from collections import Counter
from pathlib import Path
root=Path(__file__).resolve().parent
results={}
for file in sorted((root/'exports').glob('*.stl')):
    blob=file.read_bytes();count=struct.unpack_from('<I',blob,80)[0]
    assert len(blob)==84+50*count, f'Unexpected STL layout: {file.name}'
    edges=Counter();balance=Counter();volume=0.;vertices=[];degenerate=0
    for i in range(count):
        coords=struct.unpack_from('<12fH',blob,84+50*i)
        tri=[tuple(round(x,5) for x in coords[j:j+3]) for j in [3,6,9]]
        assert all(math.isfinite(x) for p in tri for x in p)
        a,b,c=tri;vertices.extend(tri)
        cross=((b[1]-a[1])*(c[2]-a[2])-(b[2]-a[2])*(c[1]-a[1]),
            (b[2]-a[2])*(c[0]-a[0])-(b[0]-a[0])*(c[2]-a[2]),
            (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))
        if sum(x*x for x in cross)<1e-14:degenerate+=1
        volume+=(a[0]*(b[1]*c[2]-b[2]*c[1])+a[1]*(b[2]*c[0]-b[0]*c[2])+a[2]*(b[0]*c[1]-b[1]*c[0]))/6
        for p,q in [(a,b),(b,c),(c,a)]:
            k=tuple(sorted((p,q)));edges[k]+=1;balance[k]+=1 if p<q else -1
    bad=sum(x!=2 for x in edges.values());inconsistent=sum(x!=0 for x in balance.values())
    minimum=[min(p[i] for p in vertices) for i in range(3)];maximum=[max(p[i] for p in vertices) for i in range(3)]
    assert bad==0 and inconsistent==0 and volume>0 and degenerate==0, (file.name,bad,inconsistent,volume,degenerate)
    assert abs(minimum[2])<.001, f'{file.name} is not flat on the print bed'
    results[file.name]={'triangles':count,'non_manifold_edges':bad,'inconsistent_edges':inconsistent,'degenerate_triangles':degenerate,
        'signed_volume_mm3':volume,'minimum_mm':minimum,'maximum_mm':maximum,'print_bed_z_zero':True}
(root/'evidence/stl-readback.json').write_text(json.dumps(results,indent=2)+'\n')
print(json.dumps(results,indent=2))
