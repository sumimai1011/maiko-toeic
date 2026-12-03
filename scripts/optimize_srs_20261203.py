from pathlib import Path
import re,json,subprocess
p=Path("index.html")
s=p.read_text(encoding="utf-8")
original=s
def replace(old,new):
 global s
 assert s.count(old)==1,(old,s.count(old))
 s=s.replace(old,new,1)
replace('<button class="r3" data-score="2">😊 覚えた</button>','<button class="r3" data-score="2">😊 覚えた</button>\n        <button class="r1" data-score="1">🤔 うろ覚え</button>')
replace('const gaps=[1,3,7,14,30,60,120,180];','const gaps=[3,7,14,30];')
replace('level=Math.min(level+1,gaps.length);','level=Math.min(Math.max(0,level)+1,gaps.length);')
replace('st.mastered=level>=6;','st.mastered=level>=gaps.length;')
replace('    // 覚えた：1→3→7→14→30→60→120→180日と間隔を広げる。','    // 覚えた：3→7→14→30日。早期復習では習熟度を水増ししない。')
replace('  if(score===2){','''  if(score===1){
    st.level=0;
    st.streak=0;
    st.mastered=false;
    st.next=ymd(1);
  }

  if(score===2){''')
replace('    level=Math.min(Math.max(0,level)+1,gaps.length);','''    const early=old.next && old.next>ymd(0) && !repeatedThisSession.has(x.id);
    if(early){
      st.next=old.next;
    }else{
      level=Math.min(Math.max(0,level)+1,gaps.length);''')
replace('    st.next=ymd(gaps[level-1]);','''      st.next=ymd(gaps[level-1]);
    }''')
replace('  const scheduled=due().sort((a,b)=>(a.next||"").localeCompare(b.next||""));','''  const seen=new Set(extraRecord().ids);
  const scheduled=due().filter(x=>!dailyCompleted()||!seen.has(String(x.id)+"|"+String(x.front))).sort((a,b)=>{
    const av=a.level||0,bv=b.level||0;
    return av-bv || (a.next||"").localeCompare(b.next||"") || (b.lapses||b.miss||0)-(a.lapses||a.miss||0);
  });''')
# Keep existing card data, CSS and localStorage keys.
assert s.count('20261203-vocab-01')>=1
s=s.replace('20261203-vocab-01','20261203-srs-01')
js=re.findall(r"<script(?:\s[^>]*)?>(.*?)</script>",s,re.S|re.I)
assert len(js)==1
Path("/tmp/toeic-srs.js").write_text(js[0],encoding="utf-8")
subprocess.run(["node","--check","/tmp/toeic-srs.js"],check=True)
# Test actual score handler with mocked state.
a=s.index('document.querySelectorAll("[data-score]").forEach(btn=>btn.onclick=()=>{')
b=s.index('\n});',a)+4
handler=s[a:b]
test='''let old={},progress={},queue=[{id:"x"}],index=0;
let repeatedThisSession=new Set(),requeued=0;
const buttons=[0,1,2].map(score=>({dataset:{score}}));
const document={querySelectorAll:()=>buttons};
const stateFor=()=>old;
const ymd=(n=0)=>"day"+String(n).padStart(2,"0");
const saveProgress=()=>{},recordStudiedCard=()=>{},finishOrNext=()=>{};
const requeueOnce=()=>{requeued++;repeatedThisSession.add("x")};
'''+handler+'''
function check(score,level,next,expectedLevel,expectedNext){
 old={level,streak:level,next};
 repeatedThisSession.clear();
 buttons[score].onclick();
 if(progress.x.level!==expectedLevel||progress.x.next!==expectedNext)throw Error(JSON.stringify(progress.x));
}
check(2,0,"day00",1,"day03");
check(2,1,"day00",2,"day07");
check(2,2,"day00",3,"day14");
check(2,3,"day00",4,"day30");
check(2,7,"day00",4,"day30");
check(2,2,"day07",2,"day07");
check(1,3,"day00",0,"day01");
check(0,3,"day00",0,"day01");
if(requeued!==1)throw Error("retry missing");
old=progress.x;buttons[2].onclick();
if(progress.x.next!=="day03")throw Error("retry success");
console.log("PASS score intervals, early review, same-day retry");
'''
Path("/tmp/toeic-srs-test.js").write_text(test,encoding="utf-8")
subprocess.run(["node","/tmp/toeic-srs-test.js"],check=True)
p.write_text(s,encoding="utf-8")
Path("ui-version.json").write_text(json.dumps({"version":"20261203-srs-01"}),encoding="utf-8")
print("SUCCESS: 3/7/14/30 day review intervals, uncertain next day, same-day retry; existing progress preserved")
