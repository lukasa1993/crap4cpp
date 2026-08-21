from pathlib import Path
from crap4cpp.core import score,extract,load_lcov,covrange
def test_score(): assert score(10,50)==22.5
def test_extract(tmp_path):
 p=tmp_path/"a.cpp";p.write_text("int f(int x) { if(x) return 1; return 0; }\n");m=extract(p,tmp_path);assert len(m)==1 and m[0].complexity==2
def test_lcov(tmp_path):
 p=tmp_path/"x.info";p.write_text("SF:a.cpp\nDA:1,1\nDA:2,0\nend_of_record\n");c=load_lcov(p);assert covrange(c,"a.cpp",1,2)==50.0
