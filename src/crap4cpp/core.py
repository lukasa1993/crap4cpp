from pathlib import Path
EXCLUDED={".git","build","dist","target","vendor",".venv","venv","node_modules"}
def discover(root, exts):
    return sorted(p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in exts and not any(x in EXCLUDED for x in p.parts))

from dataclasses import dataclass,asdict
import re,json
@dataclass
class Metric:
    name:str; file:str; start_line:int; end_line:int; complexity:int; coverage:float|None=None; crap:float|None=None
def score(cc,cov):
    if cov is None:return None
    u=1-cov/100
    return cc*cc*u*u*u+cc
def clean(s):
    s=re.sub(r'/\*.*?\*/',lambda m:'\n'*m.group(0).count('\n'),s,flags=re.S)
    s=re.sub(r'//[^\n]*','',s); s=re.sub(r'"(?:\\.|[^"\\])*"','""',s)
    return s
def matchbrace(s,o):
    d=0
    for i in range(o,len(s)):
        d += s[i]=='{'; d -= s[i]=='}'
        if d==0:return i
    return len(s)-1
def extract(path,root):
    s=clean(path.read_text(errors="ignore")); out=[]
    pat=re.compile(r'(?m)^[ \t]*(?:(?:static|inline|constexpr|extern|virtual|friend|explicit)\s+)*(?:[\w:<>&*~,]+\s+)+(?P<n>[~A-Za-z_]\w*(?:::\w+)*)\s*\([^;{}]*\)\s*(?:const\s*)?(?:noexcept\s*)?\{')
    for m in pat.finditer(s):
        o=s.find('{',m.start(),m.end()); e=matchbrace(s,o); b=s[o:e+1]
        cc=1+len(re.findall(r'\bif\s*\(',b))+len(re.findall(r'\bfor\s*\(',b))+len(re.findall(r'\bwhile\s*\(',b))+len(re.findall(r'\bcase\b',b))+len(re.findall(r'\bcatch\s*\(',b))+b.count('&&')+b.count('||')+b.count('?')
        out.append(Metric(m.group('n'),path.relative_to(root).as_posix(),s.count('\n',0,m.start())+1,s.count('\n',0,e)+1,cc))
    return out
def load_lcov(path):
    out={}; cur=None
    for line in path.read_text(errors="ignore").splitlines():
        if line.startswith("SF:"):cur=line[3:].replace("\\","/");out.setdefault(cur,{})
        elif cur and line.startswith("DA:"):
            a=line[3:].split(",")
            try:out[cur][int(a[0])]=int(a[1])
            except:pass
    return out
def covrange(cov,file,a,b):
    hits=[v for k,v in cov.items() if k==file or k.endswith("/"+file)]
    if len(hits)!=1:return None
    vals=[c for ln,c in hits[0].items() if a<=ln<=b]
    return 0.0 if not vals else 100*sum(c>0 for c in vals)/len(vals)
