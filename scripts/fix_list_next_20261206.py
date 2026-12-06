from pathlib import Path
import json,re,subprocess
p=Path("index.html")
s=p.read_text(encoding="utf-8")
old=s
def rep(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b,1)
rep('   startStudy([x]);','   startStudy(a.slice(Number(r.dataset.cardIndex)));')
rep('20261206-study-navigation-01','20261206-list-next-01')
js=re.findall(r"<script(?:\s[^>]*)?>(.*?)</script>",s,re.S|re.I)
assert len(js)==1
Path("/tmp/toeic-list-next.js").write_text(js[0],encoding="utf-8")
subprocess.run(["node","--check","/tmp/toeic-list-next.js"],check=True)
a=s.index('function returnFromStudy(){')
b=s.index('\nfunction renderHome()',a)
helper=s[a:b]
a=s.index('function finishOrNext(){')
b=s.index('\n$("deleteCurrent")',a)
finish=s[a:b]
test='''let listReturn={y:420},index=0,queue=[1,2,3],isDailySession=false,isExtraSession=false;
let next=0,home=0,done=0,scroll=-1;
const $=()=>({classList:{remove(){},add(){}}});
const renderHome=()=>home++,showCard=()=>next++,completeDailySession=()=>done++;
const requestAnimationFrame=f=>f(),window={scrollTo:(x,y)=>scroll=y};
'''+helper+finish+'''
finishOrNext();if(next!==1||home!==0||listReturn.y!==420)throw Error("next card");
finishOrNext();if(next!==2||home!==0)throw Error("second next");
returnFromStudy();if(scroll!==420||home!==1||listReturn!==null)throw Error("back scroll");
console.log("PASS list next and explicit back");
'''
Path("/tmp/toeic-list-next-test.js").write_text(test,encoding="utf-8")
subprocess.run(["node","/tmp/toeic-list-next-test.js"],check=True)
assert s.replace('   startStudy(a.slice(Number(r.dataset.cardIndex)));','   startStudy([x]);',1).replace('20261206-list-next-01','20261206-study-navigation-01',1)==old
p.write_text(s,encoding="utf-8")
Path("ui-version.json").write_text(json.dumps({"version":"20261206-list-next-01"}),encoding="utf-8")
