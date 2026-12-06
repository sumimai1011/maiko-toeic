from pathlib import Path
import json,re,subprocess
p=Path("index.html")
s=p.read_text(encoding="utf-8")
rows=json.loads("[[\"名詞の役割は？\",\"主語・目的語・補語\",\"The manager approved the proposal.\",\"manager|proposal\"],[\"形容詞の役割は？\",\"名詞を修飾する\",\"We need additional staff.\",\"additional\"],[\"副詞の役割は？\",\"動詞・形容詞・副詞・文全体を修飾する\",\"Sales increased rapidly.\\nThe report is extremely useful.\",\"rapidly|extremely\"],[\"前置詞の後ろに来る形は？\",\"名詞 / 動名詞\",\"Thank you for attending the meeting.\",\"for attending\"],[\"接続詞の後ろに来る形は？\",\"S ＋ V\",\"We left because the meeting ended.\",\"because the meeting ended\"],[\"名詞・動詞の同形語\",\"increase / decrease / estimate / forecast / recruit / respect / order\",\"We forecast an increase in sales.\\nSales increased last month.\",\"forecast|increase|increased\"],[\"前置詞 ＋ 名詞：頻出表現\",\"rather than / aside from / despite / in spite of / in the event of\",\"Despite the delay, we met the deadline.\\nIn the event of rain, contact us.\",\"Despite|In the event of\"],[\"接続詞 ＋ S ＋ V：頻出表現\",\"because / since / when / while / as / as long as / in the event that\",\"You may use the room as long as it is available.\",\"as long as\"],[\"接続副詞：頻出表現\",\"therefore / thus / consequently / nevertheless / meanwhile / namely\",\"The demand fell; therefore, production was reduced.\",\"therefore\"],[\"thereby\",\"それによって（副詞）\",\"We automated the process, thereby reducing costs.\",\"thereby\"],[\"make / have / let ＋ 人 ＋ ？\",\"原形（使役動詞）\",\"The manager had us check the figures.\",\"had us check\"],[\"help ＋ 人 ＋ ？\",\"(to) ＋ 原形\",\"She helped me prepare the report.\",\"helped me prepare\"],[\"have ＋ 物 ＋ ？\",\"過去分詞（～してもらう）\",\"We had the equipment repaired.\",\"had the equipment repaired\"],[\"未来の予定を表す動詞の形\",\"be ＋ -ing\",\"We are meeting the client tomorrow.\",\"are meeting\"],[\"when / if 等の後の省略\",\"S ＋ be を省略できる場合がある\",\"When necessary, contact the supervisor.\",\"When necessary\"],[\"nor の後の語順\",\"nor ＋ 助動詞 ＋ 主語（倒置）\",\"He did not call, nor did he send an email.\",\"nor did he\"],[\"提案・要求の that 節\",\"suggest / propose / require / demand ＋ that ＋ S ＋ 原形\",\"We suggest that he attend the meeting.\",\"that he attend\"],[\"時・条件の副詞節（未来）\",\"when / if の後は現在形\",\"We will contact you when the order arrives.\",\"when the order arrives\"],[\"可算単数名詞につく語\",\"each / every / either / neither / another\",\"Each employee received a badge.\",\"Each employee\"],[\"可算複数名詞につく語\",\"many / few / a few / several / both\",\"Several employees attended the seminar.\",\"Several employees\"],[\"不可算名詞につく語\",\"much / little / a little\",\"We have little time left.\",\"little time\"],[\"可算複数・不可算の両方につく語\",\"all / most / some / any / enough\",\"We have enough time and enough chairs.\",\"enough time|enough chairs\"],[\"ほとんどない：可算 / 不可算\",\"few（可算）/ little（不可算）\",\"Few applicants had experience.\\nThere is little information available.\",\"Few applicants|little information\"],[\"少しある：可算 / 不可算\",\"a few（可算）/ a little（不可算）\",\"We have a few questions and a little time.\",\"a few questions|a little time\"],[\"代名詞：単数扱い\",\"someone / anyone / everyone / nobody / each / either / neither\",\"Everyone is ready.\",\"Everyone is\"],[\"代名詞：複数扱い\",\"both / many / few / several / others\",\"Both are available.\",\"Both are\"],[\"代名詞：単複は文脈による\",\"all / most / some / any / none\",\"Some of the equipment is new.\\nSome of the chairs are new.\",\"Some|is new|are new\"],[\"the other / the others\",\"the other ＋ 単数・複数名詞 / the others（残りの人・物）\",\"One office is open; the other is closed.\\nThe other employees arrived later.\",\"the other|The other employees\"],[\"until / by の違い\",\"until：～までずっと / by：～までに（期限）\",\"Stay until Friday.\\nSubmit the report by Friday.\",\"until Friday|by Friday\"],[\"自動詞 / 他動詞：頻出セット\",\"go to / arrive at ↔ discuss / attend（前置詞不要）\",\"We arrived at the office to discuss the plan.\",\"arrived at|discuss the plan\"],[\"as / as long as の違い\",\"as：～につれて / as long as：～する限り\",\"As demand rises, prices increase.\\nYou may stay as long as you like.\",\"As demand rises|as long as\"],[\"be ＋ ing / will の違い\",\"be ＋ ing：決まった予定 / will：意思・予測\",\"I am meeting the client tomorrow.\\nI will call you later.\",\"am meeting|will call\"]]")
st=s.index("const BASE=")+len("const BASE=")
base,_=json.JSONDecoder().raw_decode(s[st:])
a=s.index("BASE.push(")+len("BASE.push(")
b=s.index("\n);",a)
extra=json.loads("["+s[a:b].strip().strip(",")+"]")
cards=base+extra
def norm(x):return re.sub(r"[\s~～？?]+","",x).casefold()
aliases={
 "前置詞の後ろに来る形は？":["前置詞 ＋ 名詞","前置詞 + 名詞"],
 "接続詞の後ろに来る形は？":["接続詞 ＋ S ＋ V"],
 "when / if 等の後の省略":["接続詞 ＋ S ＋ be の省略","接続詞 + S + be動詞","When using this device, be careful."],
 "thereby":["thereby"],
 "代名詞：単数扱い":["代名詞・単数扱い"],
 "until / by の違い":["until / by"],
 "as / as long as の違い":["as / as long as"],
 "be ＋ ing / will の違い":["be＋ing / will"]
}
added=[]
ids={c["id"] for c in cards}
for i,(front,meaning,example,highlights) in enumerate(rows,1):
 keys={norm(x) for x in [front]+aliases.get(front,[])}
 matches=[c for c in cards if norm(c["front"]) in keys]
 # Only skip a card when it covers the same rule, not a single related word.
 if matches:
  print("EXISTING",front,[(c["id"],c["front"],c["meaning"]) for c in matches])
  if front=="when / if 等の後の省略" or any(norm(c["meaning"])==norm(meaning) for c in matches):
   continue
 cid=f"point_review_20261206_{i:02d}"
 assert cid not in ids
 added.append(dict(id=cid,type="文法",front=front,meaning=meaning,example=example,image="",reviewHighlights=highlights.split("|")))
 ids.add(cid)
 print("ADD",front)
s=s[:b].rstrip().rstrip(",")+",\n"+",\n".join(json.dumps(c,ensure_ascii=False,separators=(",",":")) for c in added)+s[b:]
old='<button id="showPoints" class="m3">POINT</button>'
assert s.count(old)==1
s=s.replace(old,"",1)
old='$("showPoints").onclick=openPointPage;'
assert s.count(old)==1
s=s.replace(old,"",1)
# Hide the old page by leaving it unreachable, retaining its original source.
assert s.count("20261206-actual-answers-01")==1
s=s.replace("20261206-actual-answers-01","20261206-point-cards-01")
assert "toeic_daily_actual_answers_v2" in s and "const gaps=[3,7,14,30];" in s and "learnedRemoved20261206" in s
js=re.findall(r"<script(?:\s[^>]*)?>(.*?)</script>",s,re.S|re.I)
assert len(js)==1
Path("/tmp/toeic-point-cards.js").write_text(js[0],encoding="utf-8")
subprocess.run(["node","--check","/tmp/toeic-point-cards.js"],check=True)
p.write_text(s,encoding="utf-8")
Path("ui-version.json").write_text(json.dumps({"version":"20261206-point-cards-01"}),encoding="utf-8")
print("SUCCESS added",len(added),"of",len(rows),"POINT topics")
