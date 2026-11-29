import json,re,subprocess,unicodedata
from pathlib import Path
entries=json.loads("[[\"単語\",\"nestled\",\"ひっそりと位置する\",\"The hotel is nestled in the hills.\"],[\"文法\",\"since ～ing\",\"～して以来\",\"Since joining the company, she has led several projects.\"],[\"単語\",\"fell\",\"fall（落ちる）の過去形\",\"Sales fell last month.\"],[\"文法\",\"単数扱いの3つの e\",\"every / each / either（単数名詞と使い、主語の中心なら単数扱い）\",\"Every employee is required to attend. Each of the applicants is qualified. Either option is acceptable.\"],[\"単語\",\"introduction\",\"導入\",\"The introduction of the new system improved efficiency.\"],[\"単語\",\"present（動詞）\",\"提示する\",\"We will present our findings tomorrow.\"],[\"文法\",\"名詞 ＋ present（形容詞）\",\"出席している～（形容詞の後置修飾）\",\"All employees present agreed to the proposal.\"],[\"単語\",\"contributor\",\"貢献者\",\"She is a major contributor to the project.\"],[\"単語\",\"ably（副詞）\",\"うまく\",\"He ably managed the transition.\"],[\"単語\",\"exposition\",\"展示会\",\"The company participated in the international exposition.\"],[\"単語\",\"orderly（形容詞）\",\"整然とした\",\"Please keep the files in an orderly manner.\"],[\"単語\",\"withdraw\",\"撤回する\",\"The firm decided to withdraw its offer.\"],[\"単語\",\"flatter\",\"お世辞を言う\",\"He tried to flatter his supervisor.\"],[\"単語\",\"stimulus\",\"刺激\",\"The investment provided a stimulus to the local economy.\"],[\"熟語\",\"take over\",\"引き継ぐ、買収する\",\"She will take over the department next month.\"]]")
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
aliases={"since ～ing":["since ~ing","since + ～ing","since + V-ing"],"present（動詞）":["present (動詞)"],"名詞 ＋ present（形容詞）":["名詞 + present","名詞 + present (形容詞)"],"ably（副詞）":["ably"],"orderly（形容詞）":["orderly"],"take over":["take over ～"]}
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
  cid="note_20261129_"+str(i).zfill(2)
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
