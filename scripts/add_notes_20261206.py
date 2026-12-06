from pathlib import Path
import re,json,unicodedata,subprocess
p=Path("index.html")
s=p.read_text(encoding="utf-8")
rows=json.loads("[[\"文法\",\"接続詞 ＋ S ＋ be の省略\",\"主節と従属節の主語が同じ場合など、従属節の主語＋beを省略できる。頻出：although tired / while ～ing / when ～ing / if needed / when necessary\",\"Although tired, she continued working.\\nWhen necessary, contact the supervisor.\",\"Although tired|When necessary\"],[\"文法\",\"avoid ～ing\",\"～することを避ける\",\"Avoid using personal devices during meetings.\",\"Avoid using\"],[\"文法\",\"prevent A from ～ing\",\"Aが～するのを防ぐ\",\"The policy prevents employees from sharing confidential information.\",\"prevents|from sharing\"],[\"単語\",\"curator\",\"学芸員\",\"The curator organized a new exhibition.\",\"curator\"],[\"単語\",\"conceal\",\"隠す\",\"The company did not conceal the error.\",\"conceal\"],[\"単語\",\"destruction\",\"破壊\",\"The storm caused the destruction of several buildings.\",\"destruction\"],[\"単語\",\"purposely\",\"意図的に\",\"He purposely omitted the details from the report.\",\"purposely\"],[\"文法\",\"the single ＋ 最上級\",\"最も～なものを一つに強調する（singleは最上級を強調）\",\"This is the single most important factor.\",\"the single most important\"],[\"単語\",\"physics\",\"物理学\",\"She teaches physics at a university.\",\"physics\"],[\"単語\",\"exotic\",\"異国の、珍しい\",\"The restaurant serves exotic dishes.\",\"exotic\"],[\"文法\",\"advance to ～ / be promoted to ～\",\"～に昇進する（advance：自動詞、promote：他動詞なので受動態）\",\"She advanced to a senior position.\\nHe was promoted to department manager.\",\"advanced to|was promoted to\"],[\"単語\",\"display\",\"展示する／展示（動詞・名詞同形）\",\"The museum displays local artwork.\\nThe display attracted many visitors.\",\"displays|display\"],[\"熟語\",\"on a rotating two-year basis\",\"2年ごとの持ち回り制で（rotating・two-year：形容詞的修飾、basis：名詞）\",\"Members serve on a rotating two-year basis.\",\"on a rotating two-year basis\"],[\"熟語\",\"pass legislation\",\"法律を可決する\",\"The government passed legislation to protect consumers.\",\"passed legislation\"],[\"単語\",\"outlet\",\"販売店、コンセント\",\"The retailer opened a new outlet.\\nPlug the device into an electrical outlet.\",\"outlet\"],[\"熟語\",\"be out of production\",\"生産中止になっている\",\"This model is out of production.\",\"is out of production\"],[\"熟語\",\"run into trouble\",\"困難にぶつかる\",\"The project ran into trouble last month.\",\"ran into trouble\"],[\"熟語\",\"What is suggested about ～?\",\"～について何が示唆されていますか？（TOEICの推測問題）\",\"What is suggested about the new store?\",\"What is suggested about\"],[\"熟語\",\"landline phone\",\"固定電話\",\"Please contact us on our landline phone.\",\"landline phone\"],[\"熟語\",\"come to one's attention\",\"～の知るところとなる\",\"The issue came to the manager's attention.\",\"came to|attention\"],[\"単語\",\"toddler\",\"歩き始めの幼児\",\"The center offers activities for toddlers.\",\"toddlers\"],[\"単語\",\"turmoil\",\"騒動、混乱\",\"The sudden announcement caused turmoil in the market.\",\"turmoil\"]]")
st=s.index("const BASE=")+len("const BASE=")
base,_=json.JSONDecoder().raw_decode(s[st:])
a=s.index("BASE.push(")+len("BASE.push(")
b=s.index("\n);",a)
extra=json.loads("["+s[a:b].strip().strip(",")+"]")
cards=base+extra
def norm(x):
 return re.sub(r"[\s~～?？]+","",unicodedata.normalize("NFKC",x).casefold().replace("’","'"))
aliases={"avoid ～ing":["avoid -ing","avoid doing"],"prevent A from ～ing":["prevent A from -ing","prevent A from doing"],"landline phone":["landline"],"What is suggested about ～?":["what is suggested about"],"come to one's attention":["come to A's attention"],"advance to ～ / be promoted to ～":["advance to / be promoted to"],"接続詞 ＋ S ＋ be の省略":["接続詞 + S + be動詞","When using this device, be careful."]}
ids={c["id"] for c in cards}
added=[]
updated=[]
for i,(typ,front,meaning,example,highlights) in enumerate(rows,1):
 keys={norm(x) for x in [front]+aliases.get(front,[])}
 matches=[c for c in cards if norm(c["front"]) in keys]
 if matches:
  print("EXISTING",front,[(c["id"],c["front"],c["meaning"]) for c in matches])
  # Add a separate card only when an existing entry cannot cover the requested meaning.
  if front not in ["接続詞 ＋ S ＋ be の省略","display","outlet","landline phone"]:
   continue
  # Apply after existing review overrides, preserving original ID and any image.
  if len(matches)==1:
   updated.append([matches[0]["id"],matches[0]["front"],dict(type=typ,front=front,meaning=meaning,example=example,reviewHighlights=highlights.split("|"))])
   continue
  continue
 cid=f"note_20261206_{i:02d}"
 assert cid not in ids
 c=dict(id=cid,type=typ,front=front,meaning=meaning,example=example,image="",reviewHighlights=highlights.split("|"))
 added.append(c);cards.append(c);ids.add(cid)
 print("ADD",front)
if added:
 s=s[:b].rstrip().rstrip(",")+",\n"+",\n".join(json.dumps(c,ensure_ascii=False,separators=(",",":")) for c in added)+s[b:]
# Existing card overrides execute before final render. Apply requested refinements last.
if updated:
 anchor="</script>"
 assert s.count(anchor)==1
 patch="\nfor(const [id,oldFront,fields] of "+json.dumps(updated,ensure_ascii=False)+"){const c=BASE.find(x=>x.id===id && (x.front===oldFront || x.front===fields.front)) || (BASE.filter(x=>x.id===id).length===1?BASE.find(x=>x.id===id):null);if(c)Object.assign(c,fields);}\nrenderHome();\n"
 s=s.replace(anchor,patch+anchor,1)
assert s.count("20261206-delete17-01")==1
s=s.replace("20261206-delete17-01","20261206-vocab-02")
assert "learnedRemoved20261206" in s and "const gaps=[3,7,14,30];" in s and "const DAILY_TARGET=80;" in s
js=re.findall(r"<script(?:\s[^>]*)?>(.*?)</script>",s,re.S|re.I)
assert len(js)==1
Path("/tmp/toeic-check.js").write_text(js[0],encoding="utf-8")
subprocess.run(["node","--check","/tmp/toeic-check.js"],check=True)
p.write_text(s,encoding="utf-8")
Path("ui-version.json").write_text(json.dumps({"version":"20261206-vocab-02"}),encoding="utf-8")
print("SUCCESS added",len(added),"updated",len(updated),"raw cards",len(cards))
