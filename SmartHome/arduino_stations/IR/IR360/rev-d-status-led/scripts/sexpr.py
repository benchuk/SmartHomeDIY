
"""Round-trip S-expression reader/writer for KiCad files (keeps quoted strings quoted)."""
import re
class Q(str): pass
def tokenize(s): return re.findall(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()]+', s)
def loads(text):
    toks=tokenize(text); pos=0
    def rec():
        nonlocal pos
        pos+=1; out=[]
        while toks[pos]!=')':
            if toks[pos]=='(': out.append(rec())
            else:
                t=toks[pos]
                out.append(Q(t[1:-1].replace('\\"','"').replace('\\\\','\\')) if t.startswith('"') else t); pos+=1
        pos+=1; return out
    return rec()
def q(s): return '"'+str(s).replace('\\','\\\\').replace('"','\\"')+'"'
def dumps(n,ind=0):
    if not isinstance(n,list): return q(n) if isinstance(n,Q) else str(n)
    simple=all(not isinstance(c,list) for c in n)
    if simple: return '('+' '.join(dumps(c) for c in n)+')'
    head=[]; i=0
    while i<len(n) and not isinstance(n[i],list): head.append(dumps(n[i])); i+=1
    s='('+' '.join(head)
    for c in n[i:]: s+='\n'+'\t'*(ind+1)+dumps(c,ind+1)
    return s+'\n'+'\t'*ind+')'
def kids(n,key): return [c for c in n if isinstance(c,list) and c and c[0]==key]
def kid(n,key):
    k=kids(n,key); return k[0] if k else None
