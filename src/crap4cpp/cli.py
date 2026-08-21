import argparse,json,subprocess
from pathlib import Path
from dataclasses import asdict
from .core import *
EXTS=('.cpp', '.cc', '.cxx', '.hpp', '.hh', '.hxx', '.h'); VERSION="0.1.0"
def main():
 p=argparse.ArgumentParser(prog="crap4cpp");p.add_argument("filters",nargs="*");p.add_argument("--root",default=".");p.add_argument("--coverage",default="target/coverage/lcov.info");p.add_argument("--test-command");p.add_argument("--no-test",action="store_true");p.add_argument("--json",action="store_true");p.add_argument("--fail-over",type=float);p.add_argument("--version",action="version",version="%(prog)s "+VERSION);a=p.parse_args();r=Path(a.root).resolve()
 if a.test_command and not a.no_test: subprocess.run(a.test_command,cwd=r,shell=True,check=True)
 cp=r/a.coverage; cov=load_lcov(cp) if cp.exists() else {}; ms=[]
 for f in discover(r,EXTS):
  rel=f.relative_to(r).as_posix()
  if a.filters and not any(x in rel for x in a.filters): continue
  for m in extract(f,r): m.coverage=covrange(cov,m.file,m.start_line,m.end_line) if cov else None;m.crap=score(m.complexity,m.coverage);ms.append(m)
 ms.sort(key=lambda x:(x.crap is None,-(x.crap or -1)))
 if a.json: print(json.dumps([asdict(m) for m in ms],indent=2))
 else:
  print("CRAP Report\n===========");[print(f"{m.name} {m.file} CC={m.complexity} Cov={m.coverage if m.coverage is not None else 'N/A'} CRAP={m.crap if m.crap is not None else 'N/A'}") for m in ms]
 return 2 if a.fail_over is not None and any(m.crap is not None and m.crap>a.fail_over for m in ms) else 0
