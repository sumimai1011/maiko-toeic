from pathlib import Path
import json,re,subprocess
p=Path("index.html")
s=p.read_text(encoding="utf-8")
targets=["advise A to do","be regarded as","at a later date","faculty","in light of ～","on the condition that","legislation","subordinate","jeopardize","set aside","theatrical","potential successor","provision","reservation","lucrative","expertise","scrape"]
def norm(x):
 return re.sub(r"[\s~～]+","",x).casefold()
st=s.index("const BASE=")+len("const BASE=")
base,_=json.JSONDecoder().raw_decode(s[st:])
a=s.index("BASE.push(")+len("BASE.push(")
b=s.index("\n);",a)
extra=json.loads("["+s[a:b].strip().strip(",")+"]")
cards=base+extra
for t in targets:
 matches=[(c["id"],c["front"]) for c in cards if norm(c["front"])==norm(t)]
 print(t,matches)
 assert len(matches)==1,(t,matches)
# Exclude approved cards from the active deck, preserving source records and
# startup overrides as well as all existing browser history.
old='function studyDeck(){return deck().filter(x=>x.type!=="POINT")}'
new='''const learnedRemoved20261206=new Set('''+json.dumps([norm(t) for t in targets],ensure_ascii=False)+''');
function studyDeck(){return deck().filter(x=>x.type!=="POINT"&&!learnedRemoved20261206.has(String(x.front).replace(/[\\s~～]+/g,"").toLowerCase()))}'''
assert s.count(old)==1
# var initialization must precede first call, and all card overrides remain intact.
s=s.replace(old,new,1)
assert s.count('20261203-srs-02')==1
s=s.replace('20261203-srs-02','20261206-delete17-01')
assert 'const gaps=[3,7,14,30];' in s
assert 'const DAILY_TARGET=80;' in s
js=re.findall(r"<script(?:\s[^>]*)?>(.*?)</script>",s,re.S|re.I)
assert len(js)==1
Path("/tmp/toeic-delete-check.js").write_text(js[0],encoding="utf-8")
subprocess.run(["node","--check","/tmp/toeic-delete-check.js"],check=True)
# Exercise real deck filtering on the embedded cards, including a control card.
test='const cards='+json.dumps([dict(id=c["id"],front=c["front"],type=c["type"]) for c in cards],ensure_ascii=False)+';\nconst deck=()=>cards;\n'+new+'\nconst before=deck().filter(x=>x.type!=="POINT");if(before.length-studyDeck().length!==17)throw Error("Unexpected deletion count");console.log("PASS active deck",before.length,"->",studyDeck().length);'
Path("/tmp/toeic-delete-test.js").write_text(test,encoding="utf-8")
subprocess.run(["node","/tmp/toeic-delete-test.js"],check=True)
p.write_text(s,encoding="utf-8")
Path("ui-version.json").write_text(json.dumps({"version":"20261206-delete17-01"}),encoding="utf-8")
print("SUCCESS: 17 approved cards excluded; stored progress unchanged")
