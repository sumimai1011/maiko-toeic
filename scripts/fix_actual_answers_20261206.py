from pathlib import Path
import json,re,subprocess
p=Path("index.html")
s=p.read_text(encoding="utf-8")
def rep(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b,1)
# Separate the day's actual answers from legacy reservations. Preserve all progress.
rep('const EXTRA_DONE_KEY="toeic_daily_extra_seen_v1";','const EXTRA_DONE_KEY="toeic_daily_actual_answers_v2";')
rep('  if(!isDailySession && !isExtraSession)return;','  // All explicitly rated cards count, including individual review.')
rep('    // Prevent supplemental sessions later in the day from repeating these initial 80.\n    const rec=extraRecord();\n    const seen=new Set(rec.ids);\n    cards.forEach(x=>seen.add(String(x.id)+"|"+String(x.front)));\n    rec.ids=[...seen];\n    saveExtraRecord(rec);\n','')
rep('const scheduled=due().filter(x=>!dailyCompleted()||!seen.has(String(x.id)+"|"+String(x.front)))','const scheduled=due().filter(x=>!seen.has(String(x.id)+"|"+String(x.front)))')
rep('const needed=Math.max(0,DAILY_TARGET-scheduled.length);','const answered=studyDeck().filter(x=>seen.has(String(x.id)+"|"+String(x.front))).length;\n  const needed=Math.max(0,DAILY_TARGET-answered-scheduled.length);')
rep('const selected=new Set(scheduled.map(x=>x.id));','const selected=new Set(scheduled.map(x=>String(x.id)+"|"+String(x.front)));')
rep('studyDeck().filter(x=>!selected.has(x.id))','studyDeck().filter(x=>!selected.has(String(x.id)+"|"+String(x.front))&&!seen.has(String(x.id)+"|"+String(x.front)))')
rep('  $("start").textContent=todayCards.length?"学習スタート（"+todayCards.length+"枚）":"今日の学習完了 🎉";','  $("start").textContent=todayCards.length?"学習スタート（"+todayCards.length+"枚）":(extraCandidates().length?"今日の基本学習完了 🎉":"今日はすべて学習済み 🎉");')
rep('  const finished=dailyCompleted();','  const finished=dailyCompleted()||todayCards.length===0;')
rep('  if(!dailyCompleted())return;','  if(!dailyCompleted()&&dailyQueue().length!==0)return;')
rep('  progress[x.id]=st;','  st.lastAnsweredDate=ymd(0);\n  progress[x.id]=st;')
rep('20261206-vocab-02','20261206-actual-answers-01')
assert 'const gaps=[3,7,14,30];' in s
assert 'learnedRemoved20261206' in s
js=re.findall(r"<script(?:\s[^>]*)?>(.*?)</script>",s,re.S|re.I)
assert len(js)==1
Path("/tmp/toeic-actual.js").write_text(js[0],encoding="utf-8")
subprocess.run(["node","--check","/tmp/toeic-actual.js"],check=True)
# Test the actual daily and extra selection helpers.
start=s.index('const DAILY_TARGET=80;')
end=s.index('function esc(',start)
helpers=s[start:end]
test=r'''const localStorage={data:{},getItem(k){return this.data[k]||null},setItem(k,v){this.data[k]=v}};
const ymd=()=> "2026-12-06";
const cards=Array.from({length:372},(_,i)=>({id:"c"+i,front:"word"+i,next:i<10?"2026-12-06":"2026-12-07",level:i%5}));
const studyDeck=()=>cards;
const due=()=>cards.filter(c=>c.next<=ymd());
const startStudy=()=>{};
'''+helpers+r'''
const first=dailyQueue();
if(first.length!==80)throw Error("first queue");
isDailySession=true;
first.slice(0,20).forEach(recordStudiedCard);
if(extraCandidates().length!==352)throw Error("only answered count");
if(dailyQueue().length!==60)throw Error("resume count "+dailyQueue().length);
if(dailyQueue().some(c=>extraRecord().ids.includes(c.id+"|"+c.front)))throw Error("repeated answered");
dailyQueue().forEach(recordStudiedCard);
completeDailySession();
if(extraCandidates().length!==292)throw Error("extra remaining");
extraCandidates().slice(0,50).forEach(recordStudiedCard);
if(extraCandidates().length!==242)throw Error("extra interrupted");
extraCandidates().forEach(recordStudiedCard);
if(extraCandidates().length!==0)throw Error("all complete");
console.log("PASS: 372 cards, interrupted 20/80, resume 60, extra remaining 292, all complete only after explicit answers");
'''
Path("/tmp/toeic-actual-test.js").write_text(test,encoding="utf-8")
subprocess.run(["node","/tmp/toeic-actual-test.js"],check=True)
p.write_text(s,encoding="utf-8")
Path("ui-version.json").write_text(json.dumps({"version":"20261206-actual-answers-01"}),encoding="utf-8")
print("SUCCESS actual answer tracking; progress and card data unchanged")
