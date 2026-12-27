
"""Rev D: the stock footprints' silkscreen collided with the dense layout. Remove silkscreen graphics of the new parts,
move their reference text to F.Fab (assembly drawing), and add one silkscreen dot marking D9 pin 1 (VDD)."""
import sys, re, uuid
src,dst=sys.argv[1],sys.argv[2]
t=open(src).read()
def block_end(t,s):
    d=0;k=s
    while True:
        if t[k]=='(': d+=1
        elif t[k]==')':
            d-=1
            if d==0: return k+1
        k+=1
for ref in ['D9','U3','R14','C6','C7']:
    m=re.search(r'\(property "Reference" "%s"'%ref,t); fs=t.rfind('(footprint',0,m.start()); fe=block_end(t,fs)
    fp=t[fs:fe]; out=[]; i=0; n=0
    pat=re.compile(r'\((fp_line|fp_poly|fp_circle|fp_arc|fp_rect)\b')
    while True:
        mm=pat.search(fp,i)
        if not mm: out.append(fp[i:]); break
        e=block_end(fp,mm.start()); blk=fp[mm.start():e]
        if '"F.SilkS"' in blk:
            ls=fp.rfind('\n',0,mm.start())+1; out.append(fp[i:ls]); i=e
            if fp[i:i+1]=='\n': i+=1
            n+=1
        else:
            out.append(fp[i:e]); i=e
    fp=''.join(out)
    pm=re.search(r'\(property "Reference" "%s"'%ref,fp); pe=block_end(fp,pm.start())
    fp=fp.replace('(layer "F.SilkS")','(layer "F.Fab")')   # reference + custom LCSC/MPN fields go to the assembly layer
    t=t[:fs]+fp+t[fe:]
    print(ref,'silk graphics removed',n)
# library copies that match the board footprints (avoids lib_footprint_mismatch)
import os
LIB=os.environ.get('LIBDIR')
if LIB:
    for ref in ['D9','U3','R14','C6','C7']:
        m=re.search(r'\(property "Reference" "%s"'%ref,t); fs=t.rfind('(footprint',0,m.start()); fe=block_end(t,fs); fp=t[fs:fe]
        at=re.search(r'\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)',fp); rot=float(at.group(3) or 0)
        body=fp[:at.start()]+fp[at.end():]
        def fix(mm):
            r=float(mm.group(3) or 0)-rot
            r=(r+180)%360-180
            return '(at %s %s%s)'%(mm.group(1),mm.group(2),'' if abs(r)<1e-6 else ' %g'%r)
        body=re.sub(r'\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)',fix,body)
        body=re.sub(r'\n\s*\(net "[^"]*"\)','',body)
        body=re.sub(r'\n\s*\(uuid "[^"]*"\)','',body)
        body=re.sub(r'^\(footprint "[^"]*"','(footprint "%s"\n\t(version 20250114)\n\t(generator "ir360_revd_tools")'%ref,body,count=1)
        body=body.replace('\n\t\t','\n\t')
        open(os.path.join(LIB,ref+'.kicad_mod'),'w').write(body+'\n'); print('lib',ref,'rot',rot)
dot=f'\t(gr_circle\n\t\t(center 95.9 74.9)\n\t\t(end 96.2 74.9)\n\t\t(stroke\n\t\t\t(width 0.15)\n\t\t\t(type solid)\n\t\t)\n\t\t(fill yes)\n\t\t(layer "F.SilkS")\n\t\t(uuid "{uuid.uuid4()}")\n\t)\n'
k=t.rfind('\t(embedded_fonts'); t=t[:k]+dot+t[k:]
t=re.sub(r'\(rev "[^"]*"\)','(rev "D")',t,count=1)
t=t.replace('IR 360 - REV C','IR 360 - REV D').replace('REV C - 5V USB','REV D - 5V USB')
open(dst,'w').write(t)
