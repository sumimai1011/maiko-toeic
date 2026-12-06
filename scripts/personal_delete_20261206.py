from pathlib import Path
import json,re,subprocess
p=Path("index.html")
s=p.read_text(encoding="utf-8")
def rep(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b,1)
rep('function studyDeck(){return deck().filter(x=>x.type!=="POINT"&&!learnedRemoved20261206.has(String(x.front).replace(/[\\s~～]+/g,"").toLowerCase()))}', '''const DELETED_KEY="toeic_personal_deleted_v1";
let deletedCards=new Set();
try{const saved=JSON.parse(localStorage.getItem(DELETED_KEY)||"[]");if(Array.isArray(saved))deletedCards=new Set(saved);}catch(e){}
function cardKey(c){return String(c.id)+"|"+String(c.front)}
function availableCards(){return deck().filter(x=>x.type!=="POINT"&&!learnedRemoved20261206.has(String(x.front).replace(/[\\s~～]+/g,"").toLowerCase()))}
function studyDeck(){return availableCards().filter(x=>!deletedCards.has(cardKey(x)))}
function changeDeleted(c,remove){
 const next=new Set(deletedCards);
 if(remove)next.add(cardKey(c));else next.delete(cardKey(c));
 try{localStorage.setItem(DELETED_KEY,JSON.stringify([...next]));}catch(e){alert("保存できませんでした。");return false;}
 deletedCards=next;
 return true;
}
function deleteCard(c){
 return !!c&&confirm("「"+c.front+"」を学習対象から削除しますか？\\n後から復元できます。")&&changeDeleted(c,true);
}''')
rep('<input id="search" class="search" placeholder="単語・熟語を検索">','<input id="search" class="search" placeholder="単語・熟語を検索">\n  <button id="toggleDeleted" class="quietDelete" type="button">削除済みカード</button>')
rep('<span id="nTotal">1</span></div></div>','<span id="nTotal">1</span></div><button id="deleteCurrent" class="quietDelete" type="button" aria-label="このカードを削除">削除</button></div>')
rep('</style>','''/* Personal card removal controls */
.quietDelete{border:0;background:transparent;color:var(--muted);font-size:12px;padding:8px;cursor:pointer}
#toggleDeleted{display:block;margin:4px 0 4px auto}
#list .row{display:flex;align-items:center;gap:8px}
#list .row .rt{flex:1;min-width:0}
#list .row .quietDelete{flex:none;min-width:44px;min-height:44px;color:#95616a}
#deleteCurrent{min-height:36px;flex:none}
</style>''')
a=s.index('function renderList(){')
b=s.index('\nconst POINT_TOPICS=',a)
s=s[:a]+'''let viewingDeleted=false;
function renderList(){
 const q=$("search").value.trim().toLowerCase();
 const source=viewingDeleted?availableCards().filter(x=>deletedCards.has(cardKey(x))):studyDeck();
 const a=source.filter(x=>!q||(x.front+" "+x.meaning).toLowerCase().includes(q));
 $("panelTitle").textContent=viewingDeleted?"削除済みカード":"カード一覧";
 $("toggleDeleted").textContent=viewingDeleted?"カード一覧に戻る":"削除済みカード（"+availableCards().filter(x=>deletedCards.has(cardKey(x))).length+"枚）";
 $("panelCount").textContent=a.length+"件";
 $("list").innerHTML=a.map((x,i)=>{
   const adjNote=["costly","lively","timely"].includes(x.front.toLowerCase())?"　※形容詞（副詞ではない）":"";
   return '<div class="row" data-card-index="'+i+'"><div class="rt"><div class="word">'+esc(x.front)+'</div><div class="meaning">'+esc(x.meaning)+adjNote+'</div></div><button type="button" class="quietDelete" aria-label="'+(viewingDeleted?"復元":"削除")+'">'+(viewingDeleted?"復元":"🗑")+'</button></div>';
 }).join("");
 $("list").querySelectorAll("[data-card-index]").forEach(r=>{
  const x=a[Number(r.dataset.cardIndex)];
  r.querySelector("button").onclick=e=>{
   e.stopPropagation();
   if(viewingDeleted?changeDeleted(x,false):deleteCard(x))renderHome();
  };
  r.onclick=()=>{if(!viewingDeleted){isDailySession=false;isExtraSession=false;startStudy([x]);}};
 });
}
$("toggleDeleted").onclick=()=>{viewingDeleted=!viewingDeleted;renderList();};
''' +s[b:]
rep('$("showAll").onclick=()=>{listMode="all";','$("showAll").onclick=()=>{viewingDeleted=false;listMode="all";')
rep('function requeueOnce(card, distance=5){','''$("deleteCurrent").onclick=()=>{
 const c=queue[index];
 if(!deleteCard(c))return;
 queue=queue.filter((x,i)=>i<=index||cardKey(x)!==cardKey(c));
 finishOrNext();
};
function requeueOnce(card, distance=5){''')
rep('new Set(queue.map(x=>String(x.id)+"|"+String(x.front))).size','new Set(queue.filter(x=>extraRecord().ids.includes(cardKey(x))&&!deletedCards.has(cardKey(x))).map(cardKey)).size')
rep('20261206-menu-center-01','20261206-personal-delete-01')
assert 'const gaps=[3,7,14,30];' in s and 'toeic_daily_actual_answers_v2' in s
js=re.findall(r"<script(?:\s[^>]*)?>(.*?)</script>",s,re.S|re.I)
assert len(js)==1
Path("/tmp/toeic-delete.js").write_text(js[0],encoding="utf-8")
subprocess.run(["node","--check","/tmp/toeic-delete.js"],check=True)
a=s.index('const DELETED_KEY=')
b=s.index('function pointDeck()',a)
test='''const localStorage={data:{},getItem(k){return this.data[k]||null},setItem(k,v){this.data[k]=v}};
const learnedRemoved20261206=new Set(["old"]);
const cards=[{id:"a",front:"one"},{id:"a",front:"two"},{id:"b",front:"old"},{id:"c",front:"three"}];
const deck=()=>cards;
const confirm=()=>true,alert=()=>{};
'''+s[a:b]+'''
if(studyDeck().length!==3)throw Error("initial");
if(!deleteCard(cards[0])||studyDeck().length!==2||!studyDeck().includes(cards[1]))throw Error("delete");
deletedCards=new Set(JSON.parse(localStorage.getItem(DELETED_KEY)));
if(studyDeck().length!==2)throw Error("persist");
if(!changeDeleted(cards[0],false)||studyDeck().length!==3)throw Error("restore");
console.log("PASS delete, persist, restore, duplicate ID isolation");
'''
Path("/tmp/toeic-delete-test.js").write_text(test,encoding="utf-8")
subprocess.run(["node","/tmp/toeic-delete-test.js"],check=True)
p.write_text(s,encoding="utf-8")
Path("ui-version.json").write_text(json.dumps({"version":"20261206-personal-delete-01"}),encoding="utf-8")
print("SUCCESS personal deletion and restoration; existing progress storage untouched")
