import json,re,subprocess,unicodedata
from pathlib import Path
entries=json.loads("[[\"熟語\",\"command a view of ～\",\"～を一望できる\",\"The hotel commands a view of the ocean.\"],[\"熟語\",\"assume responsibility for ～\",\"～の責任を負う\",\"She will assume responsibility for the project.\"],[\"単語\",\"controversial\",\"物議を醸す\",\"The proposal was controversial.\"],[\"単語\",\"remarks\",\"発言\",\"The director's remarks surprised the staff.\"],[\"熟語\",\"be cleared of suspicion\",\"疑いが晴れる\",\"He was cleared of suspicion.\"],[\"単語\",\"ecologist\",\"生態学者\",\"An ecologist studied the local forest.\"],[\"単語\",\"authoritative\",\"権威のある\",\"This is an authoritative guide to the regulations.\"],[\"単語\",\"applicable\",\"適用できる\",\"The discount is applicable to all orders.\"],[\"単語\",\"administrator\",\"管理者\",\"Contact the system administrator.\"],[\"単語\",\"authority\",\"権威、権限\",\"The manager has the authority to approve requests.\"],[\"熟語\",\"pay raise\",\"昇給\",\"She received a pay raise.\"],[\"熟語\",\"construction work\",\"建設工事\",\"Construction work will begin on Monday.\"],[\"熟語\",\"performance evaluation\",\"業績評価（複合名詞）\",\"Annual performance evaluations begin next week.\"],[\"熟語\",\"on behalf of ～\",\"～の代理として\",\"I am writing on behalf of the director.\"],[\"熟語\",\"be eligible for ～\",\"～の資格がある\",\"All employees are eligible for the benefit.\"],[\"熟語\",\"sign off on ～\",\"署名して～を承認する\",\"The manager must sign off on the final report.\"],[\"単語\",\"initiative\",\"新構想\",\"The company launched a new initiative.\"],[\"単語\",\"site\",\"現場\",\"The engineer visited the construction site.\"],[\"単語\",\"mediocre\",\"平凡な\",\"The product received mediocre reviews.\"],[\"熟語\",\"behind the wheel\",\"運転中に\",\"Do not use your phone behind the wheel.\"],[\"単語\",\"protest\",\"抗議する\",\"Workers protested against the new policy.\"],[\"文法\",\"the ＋ 比較級 ＋ of the two\",\"2つのうち、より～な方（比較級でもtheが付く）\",\"This is the cheaper of the two.\"],[\"文法\",\"who ＋ 動詞\",\"関係代名詞・主格（人）\",\"The man who works here is Tom.（ここで働く男性はトムです。）\"],[\"文法\",\"whom ＋ S ＋ V\",\"関係代名詞・目的格（人）\",\"The woman whom I met is a doctor.（私が会った女性は医師です。）\"],[\"文法\",\"whose ＋ 名詞\",\"関係代名詞・所有格\",\"The man whose car broke down called us.（車が故障した男性が私たちに電話した。）\"],[\"文法\",\"名詞 ＋ which / that ＋ 動詞\",\"関係代名詞・主格（whichは物、thatは人・物。thatはカンマ直後不可）\",\"The book which is on the desk is mine. / The book that is on the desk is mine.（机の上にある本は私のです。）\"],[\"文法\",\"名詞 ＋ which / that ＋ S ＋ V\",\"関係代名詞・目的格（thatはカンマ直後不可）\",\"The book which I bought is new. / The book that I bought is new.（私が買った本は新品です。）\"],[\"文法\",\"be動詞 ＋ what ＋ S ＋ V / 動詞\",\"～するもの・こと（先行詞なし。be動詞以外の後にも使える）\",\"This is what I need.（これが私に必要なものです。） / This is what matters.（これが重要なことです。）\"],[\"文法\",\"他動詞とは？\",\"「何を？」と聞きたくなる動詞。後ろに目的語となる名詞などが必要（能動態の基本形）。\",\"She bought a book.（彼女は本を買った。何を？→ a book）\"]]")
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
aliases={"command a view of ～":["command a view of"],"assume responsibility for ～":["assume responsibility for"],"administrator":["administrators"],"on behalf of ～":["on behalf of","on one's behalf","on behalf of A"],"be eligible for ～":["be eligible for"],"sign off on ～":["sign off on"],"initiative":["an initiative"],"remarks":["remark"],"the ＋ 比較級 ＋ of the two":["the + 比較級 + of the two"]}
before=len(cards)
drop=set()
added=0
for i,(typ,front,meaning,example) in enumerate(entries,1):
 keys={norm(x) for x in [front]+aliases.get(front,[])}
 matches=[c for c in cards if norm(c["front"]) in keys and id(c) not in drop]
 if matches:
  keep=matches[0]
  print("MATCH",[(c["id"],c["front"]) for c in matches])
  keep.update(front=front,meaning=meaning,example=example)
  for c in matches[1:]: drop.add(id(c))
 else:
  cid="note_20261129_afternoon_"+str(i).zfill(2)
  assert cid not in {c["id"] for c in cards}
  c=dict(id=cid,type=typ,front=front,meaning=meaning,example=example,image="")
  extra.append(c);cards.append(c);added+=1
# Exact duplicate fronts and meanings only; preserve first ID, do not merge distinct senses.
seen=set()
for c in cards:
 if id(c) in drop: continue
 key=(norm(c["front"]),norm(c["meaning"]))
 if key in seen:
  print("EXACT DUPLICATE",c["id"],c["front"])
  drop.add(id(c))
 else: seen.add(key)
base=[c for c in base if id(c) not in drop]
extra=[c for c in extra if id(c) not in drop]
final=base+extra
s=s[:st]+json.dumps(base,ensure_ascii=False,separators=(",",":"))+s[st+used:]
a=s.index("BASE.push(")+len("BASE.push(")
b=s.index("\n);",a)
s=s[:a]+"\n"+",\n".join(json.dumps(c,ensure_ascii=False,separators=(",",":")) for c in extra)+s[b:]
assert all(cid in {c["id"] for c in final} for cid in re.findall(r'Object\.assign\(BASE\.find\(x=>x\.id==="([^"]+)"\)',s))
assert "const DAILY_TARGET=80;" in s
assert len(final)==before+added-len(drop)
for _,front,meaning,_ in entries:
 assert sum(c["front"]==front and c["meaning"]==meaning for c in final)==1
js=re.findall(r"<script(?:\s[^>]*)?>(.*?)</script>",s,re.S|re.I)
assert len(js)==1
Path("/tmp/toeic-check.js").write_text(js[0],encoding="utf-8")
subprocess.run(["node","--check","/tmp/toeic-check.js"],check=True)
p.write_text(s,encoding="utf-8")
print("SUCCESS before",before,"added",added,"removed duplicates",len(drop),"final",len(final))
