import json,re,unicodedata,subprocess
from pathlib import Path
rows=json.loads("[[\"downturn\",\"落ち込み、低迷\",\"The company survived the economic downturn.\"],[\"artifact\",\"工芸品、人工遺物\",\"The museum displays ancient artifacts.\"],[\"share price\",\"株価\",\"The company's share price rose sharply.\"],[\"occupant\",\"居住者、入居者\",\"All occupants must leave the building during the drill.\"],[\"engage in ～\",\"～に取り組む、従事する\",\"Employees are encouraged to engage in volunteer activities.\"],[\"irrational\",\"不合理な\",\"The manager rejected the irrational proposal.\"],[\"balance\",\"残高\",\"Please pay the outstanding balance by Friday.\"],[\"accountable\",\"責任がある\",\"Managers are accountable for their team's performance.\"],[\"overdue\",\"支払期限を過ぎた\",\"Your payment is overdue.\"],[\"terrain\",\"地形\",\"The equipment is designed for rough terrain.\"],[\"vertical\",\"垂直の\",\"The machine moves along a vertical axis.\"],[\"determination\",\"決断力、決意\",\"Her determination helped the team meet its goal.\"],[\"testimonial\",\"お客様の声、推薦文\",\"The website features customer testimonials.\"],[\"accreditation\",\"認定\",\"The institution received official accreditation.\"],[\"sample\",\"試す、試食する\",\"Visitors can sample our new products.\"],[\"report ～ing\",\"～したことを報告する\",\"Several customers reported receiving damaged items.\"],[\"identified\",\"特定した、確認した\",\"The technician identified the cause of the problem.\"],[\"intensified\",\"強まった、強化した\",\"Competition intensified in the local market.\"],[\"mergers and acquisitions (M&A)\",\"合併・買収\",\"The firm specializes in mergers and acquisitions.\"],[\"explosion\",\"爆発\",\"The explosion damaged the facility.\"],[\"experiment\",\"実験\",\"The researchers conducted an experiment.\"],[\"limit\",\"限界、制限\",\"There is a limit to the number of participants.\"],[\"in cooperation with ～\",\"～と協力して\",\"The event was organized in cooperation with local businesses.\"],[\"obedience\",\"服従、従うこと\",\"The training emphasizes obedience to safety rules.\"],[\"impressive\",\"印象的な\",\"The company reported impressive sales figures.\"],[\"intention\",\"意向、意図\",\"She announced her intention to retire.\"],[\"reveal\",\"明らかにする\",\"The survey revealed several problems.\"],[\"successive\",\"連続する\",\"Sales increased for three successive months.\"],[\"commitment\",\"公約、約束、献身\",\"The company reaffirmed its commitment to quality.\"],[\"be honored to ～\",\"～して光栄に思う\",\"We are honored to receive this award.\"],[\"mark\",\"記念する、祝う\",\"The event marks the company's tenth anniversary.\"],[\"step down\",\"辞任する\",\"The CEO will step down next month.\"],[\"breakdown\",\"故障、機能停止\",\"A mechanical breakdown delayed production.\"],[\"piling work\",\"杭打ち工事\",\"Piling work will begin on Monday.\"],[\"decking work\",\"床工事、デッキ施工\",\"Decking work is scheduled for next week.\"],[\"excluding ～\",\"～を除いて\",\"The price is $100, excluding tax.\"],[\"contraction\",\"短縮、収縮、縮小\",\"The report shows a contraction in demand.\"],[\"emergency responder\",\"緊急対応要員\",\"Emergency responders arrived at the scene.\"]]")
p=Path("index.html")
s=p.read_text(encoding="utf-8")
st=s.index("const BASE=")+len("const BASE=")
base,used=json.JSONDecoder().raw_decode(s[st:])
a=s.index("BASE.push(")+len("BASE.push(")
b=s.index("\n);",a)
extra=json.loads("["+s[a:b].strip().strip(",")+"]")
cards=base+extra
def norm(x):
 return re.sub(r"[\s~～]","",unicodedata.normalize("NFKC",x).casefold())
aliases={"artifact":["artifacts"],"occupant":["occupants"],"testimonial":["testimonials"],"identified":["identify"],"intensified":["intensify"],"mergers and acquisitions (M&A)":["merger and acquisition","mergers and acquisitions","merger and acquisition (M&A)","M&A"],"report ～ing":["report -ing","report ～ing","report doing"],"be honored to ～":["honored to"],"emergency responder":["emergency responders"]}
ids={c["id"] for c in cards}
print('Existing raw entries',len(cards),'unique IDs',len(ids))
added=[]
for i,(front,meaning,example) in enumerate(rows,1):
 keys={norm(x) for x in [front]+aliases.get(front,[])}
 matches=[c for c in cards if norm(c["front"]) in keys]
 if matches:
  print("SKIP",front,[(c["id"],c["front"],c["meaning"]) for c in matches])
  continue
 cid=f"note_20261203_{i:02d}"
 assert cid not in ids
 c=dict(id=cid,type="熟語" if " " in front else "単語",front=front,meaning=meaning,example=example,image="")
 added.append(c);cards.append(c);ids.add(cid)
 print("ADD",front)
if added:
 s=s[:b].rstrip().rstrip(",")+",\n"+",\n".join(json.dumps(c,ensure_ascii=False,separators=(",",":")) for c in added)+s[b:]
old="20261129-layout-10"
new="20261203-vocab-01"
if old in s:
 s=s.replace(old,new)
else:
 assert new in s
assert "const DAILY_TARGET=80;" in s
js=re.findall(r"<script(?:\s[^>]*)?>(.*?)</script>",s,re.S|re.I)
assert len(js)==1
Path("/tmp/toeic-check.js").write_text(js[0],encoding="utf-8")
subprocess.run(["node","--check","/tmp/toeic-check.js"],check=True)
p.write_text(s,encoding="utf-8")
Path("ui-version.json").write_text(json.dumps({"version":new}),encoding="utf-8")
print('SUCCESS before unique IDs',len(ids)-len(added),'added',len(added),'final unique IDs',len(ids))
