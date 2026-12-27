
"""Rev C step B2: text-edit zone outlines (antenna keep-out moved under the relocated module, GND pour rectangle grown) and title block."""
import re, sys
src,dst=sys.argv[1],sys.argv[2]
t=open(src).read()
def set_pts(t, zone_start, pts):
    i=t.find('(polygon',zone_start); j=t.find('(pts',i); depth=0; k=j
    while True:
        if t[k]=='(': depth+=1
        elif t[k]==')':
            depth-=1
            if depth==0: break
        k+=1
    new='(pts\n'+''.join(f'\t\t\t\t(xy {x} {y})\n' for x,y in pts)+'\t\t\t)'
    return t[:j]+new+t[k+1:]
zs=[m.start() for m in re.finditer(r'\n\t\(zone\b',t)]
assert len(zs)==2, zs
# process in reverse so offsets stay valid
for z in reversed(zs):
    blk=t[z:z+600]
    if '(keepout' in t[z:t.find('(polygon',z)]:
        t=set_pts(t,z,[(95.0,109.8),(105.0,109.8),(105.0,118.5),(95.0,118.5)]); print('keepout moved')
    else:
        t=set_pts(t,z,[(60,60),(140,60),(140,140),(60,140)]); print('pour outline grown')
# drop stale filled polygons; KiCad refills
n=0
while True:
    i=t.find('(filled_polygon')
    if i<0: break
    depth=0;k=i
    while True:
        if t[k]=='(': depth+=1
        elif t[k]==')':
            depth-=1
            if depth==0: break
        k+=1
    ls=t.rfind('\n',0,i)+1; e=k+1
    if t[e:e+1]=='\n': e+=1
    t=t[:ls]+t[e:]; n+=1
print('filled polygons dropped',n)
t=re.sub(r'\(rev "[^"]*"\)','(rev "C")',t,count=1)
t=re.sub(r'\(date "[^"]*"\)','(date "2026-12-16")',t,count=1)
open(dst,'w').write(t)
