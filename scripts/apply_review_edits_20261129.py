import json,re,subprocess,unicodedata
from pathlib import Path
entries=json.loads("[[\"represent\",\"represent\",\"～を代表して、～に相当する\",\"I represent our company.\\nThis amount represents one month's salary.\",\"\",[],true],[\"be to blame\",\"be to blame\",\"責任がある\",\"He is to blame for the mistake.\",\"\",[],false],[\"assume\",\"assume responsibility for ～\",\"～の責任を負う\",\"She will assume responsibility for the project.\",\"※ assume には「引き受ける」「想定する」の意味がある。\",[],true],[\"conform\",\"conform to ～\",\"～に従う、適合する\",\"All products must conform to safety standards.\",\"\",[],false],[\"acquaint A with B / be acquainted with B\",\"acquaint A with B / be acquainted with B\",\"AにBを知らせる／Bをよく知っている\",\"The trainer acquainted new staff with the procedures.\\nShe is acquainted with the process.\",\"\",[],true],[\"recognition\",\"recognition\",\"認識、評価\",\"She received recognition for her outstanding work.\",\"※ 名詞\",[],false],[\"still と yet の位置の違い\",\"still と yet の位置の違い\",\"いずれも「彼はまだ決めていない」\",\"He still has not decided.\\nHe has not decided yet.\\nHe has not yet decided.\",\"\",[\"still\",\"yet\"],false],[\"過去分詞 ＋ 名詞\",\"approved ways\",\"承認された方法\",\"damaged goods\\nrevised schedule\",\"過去分詞 ＋ 名詞＝～された名詞\",[\"damaged\",\"revised\"],false],[\"単数扱いの3つの e\",\"単数扱いの3つの e\",\"every / each / either\",\"Every employee is busy.\\nEach student has a book.\\nEither option is acceptable.\",\"後ろに単数名詞が来る\",[\"Every\",\"Each\",\"Either\"],false],[\"名詞 ＋ present（形容詞）\",\"employees present\",\"出席している従業員\",\"All employees present agreed to the proposal.\",\"名詞 ＋ present（形容詞）\\n※ 形容詞の後置修飾\",[\"present\"],false],[\"performance evaluation\",\"performance evaluation\",\"業績評価\",\"Annual performance evaluations begin next week.\",\"\",[],false],[\"who ＋ 動詞\",\"名詞（人）＋ who ＋ 動詞\",\"関係代名詞・主格（人）\",\"The man who works here is Tom.\",\"\",[\"who works\"],false],[\"whom ＋ S ＋ V\",\"名詞（人）＋ whom ＋ S ＋ V\",\"関係代名詞・目的格（人）\",\"The woman whom I met is a doctor.\",\"\",[\"whom I met\"],false],[\"whose ＋ 名詞\",\"名詞 ＋ whose ＋ 名詞\",\"関係代名詞・所有格\",\"The man whose car broke down called us.\",\"\",[\"whose car\"],false],[\"名詞 ＋ which / that ＋ 動詞\",\"名詞 ＋ which / that ＋ 動詞\",\"関係代名詞・主格\",\"The book which is on the desk is mine.\\nThe book that is on the desk is mine.\",\"※ which：物\\n※ that：人・物\\n※ thatはカンマの直後に使えない\",[\"which is\",\"that is\"],false],[\"名詞 ＋ which / that ＋ S ＋ V\",\"名詞 ＋ which / that ＋ S ＋ V\",\"関係代名詞・目的格\",\"The book which I bought is new.\\nThe book that I bought is new.\",\"※ which：物\\n※ that：人・物\\n※ thatはカンマの直後に使えない\",[\"which I bought\",\"that I bought\"],false],[\"他動詞とは？\",\"他動詞とは？\",\"「何を？」と聞きたくなる動詞\",\"She bought a book.\\nHe opened the door.\\nWe discussed the problem.\",\"後ろに目的語（名詞など）が必要\\n※ 前置詞なしで目的語を取る。\",[\"a book\",\"the door\",\"the problem\"],false]]")
p=Path("index.html")
s=p.read_text(encoding="utf-8")
st=s.index("const BASE=")+len("const BASE=")
base,used=json.JSONDecoder().raw_decode(s[st:])
a=s.index("BASE.push(")+len("BASE.push(")
b=s.index("\n);",a)
extra=json.loads("["+s[a:b].strip().strip(",")+"]")
cards=base+extra
def norm(x):
 return re.sub(r"\s+","",unicodedata.normalize("NFKC",x).casefold().replace("’","'").replace("～","~"))

assert len(cards)==333, len(cards)
def get(front):
 matches=[c for c in cards if norm(c["front"])==norm(front)]
 assert len(matches)==1,(front,[(c["id"],c["front"]) for c in matches])
 return matches[0]
removed=get("assume responsibility for ～")
keep=get("assume")
rid,kid=removed["id"],keep["id"]
assert sum(c["id"]==rid for c in cards)==1
assert sum(c["id"]==kid for c in cards)==1
original_ids=[c["id"] for c in cards]
original_fronts={id(c):c["front"] for c in cards}
targets=[]
for oldfront,front,meaning,example,note,highlights,clear_image in entries:
 c=get(oldfront)
 assert c is not removed
 targets.append(c)
 c.update(front=front,meaning=meaning,example=example,note=note,reviewHighlights=highlights)
 if oldfront=="assume": c["type"]="熟語"
 if clear_image: c["image"]=""
 print("UPDATED",c["id"],oldfront,"=>",front)
base=[c for c in base if c is not removed]
extra=[c for c in extra if c is not removed]
final=base+extra
assert len(final)==332
assert [c["id"] for c in final]==[i for i in original_ids if i!=rid]
s=s[:st]+json.dumps(base,ensure_ascii=False,separators=(",",":"))+s[st+used:]
a=s.index("BASE.push(")+len("BASE.push(")
b=s.index("\n);",a)
s=s[:a]+"\n"+",\n".join(json.dumps(c,ensure_ascii=False,separators=(",",":")) for c in extra)+s[b:]
# Existing startup overrides can replace the edited values; reapply the approved
# fields after all BASE initialization, before progress and rendering.
# Exclude image payloads for cards whose image was not changed.
patches=[]
for c,entry in zip(targets,entries):
 oldfront,front,meaning,example,note,highlights,clear_image=entry
 fields={k:c[k] for k in ("front","meaning","example","note","reviewHighlights","type")}
 if clear_image: fields["image"]=""
 patches.append([c["id"],front,fields])
# At the start of deck() apply no mutations; instead install data overrides
# once directly before the first renderHome() call, using front as well as ID.
anchor="\nrenderHome();"
assert anchor in s
patch_js="\n// Approved review edits (2026-11-29).\nfor(const [id,front,fields] of "+json.dumps(patches,ensure_ascii=False)+"){\n const card=BASE.find(c=>c.id===id && c.front===front) || BASE.find(c=>c.id===id && c.front===fields.front);\n if(card)Object.assign(card,fields);\n}\n"
# Some legacy startup overrides may rename a front. Match original front as well.
patches2=[]
for c,entry in zip(targets,entries):
 patches2.append([c["id"],entry[0],c["front"],{k:c[k] for k in ("front","meaning","example","note","reviewHighlights","type")}|({"image":""} if entry[-1] else {})])
patch_js="\n// Approved review edits (2026-11-29).\nfor(const [id,oldFront,newFront,fields] of "+json.dumps(patches2,ensure_ascii=False)+"){\n const card=BASE.find(c=>c.id===id && (c.front===oldFront || c.front===newFront));\n if(card)Object.assign(card,fields);\n}\n"
s=s.replace(anchor,patch_js+anchor,1)
# Preserve both original progress records. Copy the newer duplicate's progress
# only when the kept original has none, or retain the earlier due date when both exist.
migration="\n(function migrateAssumeReview(){\n const removed="+json.dumps(rid)+",kept="+json.dumps(kid)+";\n const old=progress[removed],current=progress[kept];\n if(!old)return;\n const flag='toeic_assume_merge_20261129_v1';\n try{if(localStorage.getItem(flag))return;}catch(e){}\n if(!current)progress[kept]={...old};\n else{\n  const a=stateFor(kept),b=stateFor(removed);\n  const conservative=(a.level||0)<=(b.level||0)?a:b;\n  progress[kept]={...current,...conservative,miss:Math.max(a.miss||0,b.miss||0),lapses:Math.max(a.lapses||0,b.lapses||0),next:[a.next,b.next].filter(Boolean).sort()[0]};\n }\n saveProgress();\n try{localStorage.setItem(flag,'1')}catch(e){}\n})();\n"
s=s.replace(anchor,migration+anchor,1)
# Render highlights safely using escaped text and DOM text nodes.
old_line='$("example").textContent=x.example||"";'
assert s.count(old_line)==1
new_line="""const exampleEl=$("example");
  exampleEl.textContent="";
  exampleEl.style.whiteSpace=x.reviewHighlights ? "pre-line" : "";
  const exampleText=x.example||"";
  const highlights=x.reviewHighlights||[];
  let cursor=0;
  while(cursor<exampleText.length){
    let best=-1,word="";
    for(const term of highlights){
      const at=exampleText.indexOf(term,cursor);
      if(at>=0&&(best<0||at<best)){best=at;word=term;}
    }
    if(best<0){exampleEl.appendChild(document.createTextNode(exampleText.slice(cursor)));break;}
    if(best>cursor)exampleEl.appendChild(document.createTextNode(exampleText.slice(cursor,best)));
    const mark=document.createElement("strong");
    mark.style.color="#c73748";mark.textContent=word;exampleEl.appendChild(mark);
    cursor=best+word.length;
  }"""
s=s.replace(old_line,new_line,1)
# still/yet: display the three English lines before the Japanese explanation
# without duplicating the examples.
old_mean='$("meaning").innerHTML=esc(x.meaning) + (noteText ? \'<span class="cardNote">\'+esc(noteText)+\'</span>\' : "");'
assert s.count(old_mean)==1
s=s.replace(old_mean,old_mean+"""
  $("meaning").style.whiteSpace=x.reviewHighlights ? "pre-line" : "";
  $("meaning").style.fontSize="";
  if(x.front==="still と yet の位置の違い"){
    $("meaning").style.fontSize="0.8em";
  }""",1)
# The existing note is a span; allow line breaks for notes on the edited cards.
assert "</style>" in s
s=s.replace("</style>",".cardNote{white-space:pre-line;display:block;}\n</style>",1)
assert all(cid in {c["id"] for c in final} for cid in re.findall(r'Object\.assign\(BASE\.find\(x=>x\.id==="([^"]+)"\)',s))
assert "const DAILY_TARGET=80;" in s
js=re.findall(r"<script(?:\s[^>]*)?>(.*?)</script>",s,re.S|re.I)
assert len(js)==1
Path("/tmp/toeic-review-check.js").write_text(js[0],encoding="utf-8")
subprocess.run(["node","--check","/tmp/toeic-review-check.js"],check=True)
p.write_text(s,encoding="utf-8")
print("SUCCESS: 18 source cards, 17 final cards; 333 ->",len(final),"merged ID",rid,"into",kid)
