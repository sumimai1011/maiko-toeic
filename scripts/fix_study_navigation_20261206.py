from pathlib import Path
import json,re,subprocess
p=Path("index.html")
s=p.read_text(encoding="utf-8")
def rep(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b,1)
rep('let repeatedThisSession=new Set();','''let repeatedThisSession=new Set();
let listReturn=null;
function returnFromStudy(){
 const restore=listReturn;
 listReturn=null;
 $("study").classList.remove("on");
 $("home").classList.remove("off");
 renderHome();
 if(restore){
   $("panel").classList.add("on");
   requestAnimationFrame(()=>window.scrollTo(0,restore.y));
 }
}''')
rep('r.onclick=()=>{if(!viewingDeleted){isDailySession=false;isExtraSession=false;startStudy([x]);}};', '''r.onclick=()=>{if(!viewingDeleted){
   isDailySession=false;isExtraSession=false;
   listReturn={y:window.scrollY};
   startStudy([x]);
 }};''')
rep('  queue=arr.slice();','  queue=arr.slice();\n  if(isDailySession||isExtraSession)listReturn=null;')
rep('  showCard();\n}\nfunction fitFrontText()', '  window.scrollTo(0,0);\n  showCard();\n}\nfunction fitFrontText()')
rep('    $("study").classList.remove("on");\n    $("home").classList.remove("off");\n    renderHome();','    returnFromStudy();')
rep('$("back").onclick=()=>{isDailySession=false;isExtraSession=false;$("study").classList.remove("on");$("home").classList.remove("off");renderHome()};','$("back").onclick=()=>{isDailySession=false;isExtraSession=false;returnFromStudy()};')
rep('  const x=queue[index];\n  const old=stateFor(x.id);','  const x=queue[index];\n  if(!x||!$("card").classList.contains("reveal"))return;\n  const old=stateFor(x.id);')
rep('  if(!info.version||info.version===TOEIC_UI_RELEASE)return;','  if(!info.version||info.version===TOEIC_UI_RELEASE)return;\n  if($("study").classList.contains("on"))return;')
rep('20261206-personal-delete-03','20261206-study-navigation-01')
js=re.findall(r"<script(?:\s[^>]*)?>(.*?)</script>",s,re.S|re.I)
assert len(js)==1
Path("/tmp/toeic-navigation.js").write_text(js[0],encoding="utf-8")
subprocess.run(["node","--check","/tmp/toeic-navigation.js"],check=True)
# Test real navigation functions using simulated DOM.
a=s.index('function returnFromStudy(){')
b=s.index('\nfunction renderHome()',a)
helper=s[a:b]
a=s.index('function finishOrNext(){')
b=s.index('\n$("deleteCurrent")',a)
finish=s[a:b]
test='''let listReturn=null,index=0,queue=[1,2],isDailySession=true,isExtraSession=false;
let next=0,home=0,done=0,scroll=-1;
const $=()=>({classList:{remove(){},add(){}}});
const renderHome=()=>home++,showCard=()=>next++,completeDailySession=()=>done++;
const requestAnimationFrame=f=>f(),window={scrollTo:(x,y)=>scroll=y};
'''+helper+finish+'''
finishOrNext();if(next!==1||home!==0)throw Error("premature return");
finishOrNext();if(home!==1||done!==1)throw Error("daily completion");
queue=[1];index=0;listReturn={y:420};finishOrNext();
if(scroll!==420||home!==2||listReturn!==null)throw Error("list position");
console.log("PASS daily next card, completion, list scroll restoration");
'''
Path("/tmp/toeic-navigation-test.js").write_text(test,encoding="utf-8")
subprocess.run(["node","/tmp/toeic-navigation-test.js"],check=True)
p.write_text(s,encoding="utf-8")
Path("ui-version.json").write_text(json.dumps({"version":"20261206-study-navigation-01"}),encoding="utf-8")
