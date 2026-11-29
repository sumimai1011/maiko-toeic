import json,re,subprocess
from pathlib import Path
p=Path("index.html")
s=p.read_text(encoding="utf-8")
anchor="\nrenderHome();"
assert anchor in s
st=s.index("const BASE=")+len("const BASE=")
base,_=json.JSONDecoder().raw_decode(s[st:])
a=s.index("BASE.push(")+len("BASE.push(")
b=s.index("\n);",a)
cards=base+json.loads("["+s[a:b].strip().strip(",")+"]")
# Replay the second-batch edits for auditing, since they are applied at startup.
marker="// Approved second review batch; preserve original IDs and stored history."
pos=s.index(" of ",s.index("for(const [id,oldFront,fields]",s.index(marker)))+4
patches,_=json.JSONDecoder().raw_decode(s[pos:])
for id,old,fields in patches:
 found=[c for c in cards if c["id"]==id and c["front"]==old]
 assert len(found)==1,(id,old)
 found[0].update(fields)
cards=[c for c in cards if not(c["id"]=="s290" and c["front"]=="when ~ing")]
assert len(cards)==331,len(cards)
fixes=[
 ("look into","We will look into the issue.",["look into"]),
 ("object","She liked the red bag.",["the red bag"]),
 ("S + V, ~ing ...","She sat at her desk, reading a report.",["reading a report"]),
 ("most likely","The flight will most likely be delayed.",["most likely"]),
 ("only to do","He rushed to the station, only to miss the train.",["only to miss the train"])
]
changes=[]
for front,example,terms in fixes:
 found=[c for c in cards if c["front"]==front]
 assert len(found)==1,(front,[(c["id"],c["front"]) for c in found])
 c=found[0]
 old=c.get("example","")
 # Preserve the existing Japanese grammar note and supply a short example.
 if old.startswith("※"):
  example=old+"\n"+example
 fields=dict(example=example,reviewHighlights=terms)
 changes.append([c["id"],front,fields])
 c.update(fields)
patch="\n// Manually specified focus for the five examples that needed it.\nfor(const [id,front,fields] of "+json.dumps(changes,ensure_ascii=False)+"){\n const card=BASE.find(c=>c.id===id && c.front===front);\n if(card)Object.assign(card,fields);\n}\n"
s=s.replace(anchor,patch+anchor,1)
old="const at=exampleText.toLowerCase().indexOf(term.toLowerCase(),cursor);"
assert s.count(old)==1
s=s.replace(old,"const at=reviewMatchAt(exampleText,term,cursor);",1)
old="const pos=rest.toLowerCase().indexOf(t.toLowerCase());"
assert s.count(old)==1
s=s.replace(old,"const pos=reviewMatchAt(rest,t,0);",1)
matcher=r"""
function reviewMatchAt(text,term,start){
 const lower=text.toLowerCase(),needle=term.toLowerCase();
 if(!needle)return -1;
 const letter=c=>!!c&&/[a-z]/i.test(c);
 let i=lower.indexOf(needle,start);
 while(i>=0){
  if(!(letter(needle[0])&&letter(lower[i-1]))&&!(letter(needle[needle.length-1])&&letter(lower[i+needle.length])))return i;
  i=lower.indexOf(needle,i+1);
 }
 return -1;
}
"""
s=s.replace("function reviewTerms(x, text){",matcher+"\nfunction reviewTerms(x, text){",1)
# Ensure an old front renamed by a legacy startup override cannot prevent launch.
old='const card=BASE.find(c=>c.id===id && (c.front===oldFront||c.front===fields.front));'
assert s.count(old)==1
s=s.replace(old,old.replace(";", " || (BASE.filter(c=>c.id===id).length===1?BASE.find(c=>c.id===id):null);"),1)
js=re.findall(r"<script(?:\s[^>]*)?>(.*?)</script>",s,re.S|re.I)
assert len(js)==1
Path("/tmp/toeic-check.js").write_text(js[0],encoding="utf-8")
subprocess.run(["node","--check","/tmp/toeic-check.js"],check=True)
helper=s[s.index("function reviewMatchAt("):s.index("function reviewEmphasis(")]
sample=[{k:c.get(k,"") for k in ("front","example","reviewHighlights")} for c in cards]
audit=helper+"\nconst cards="+json.dumps(sample,ensure_ascii=False)+";\nlet n=0;for(const c of cards){const terms=reviewTerms(c,c.example);if(!terms.some(t=>reviewMatchAt(c.example,t,0)>=0)){console.log('UNMATCHED',c.front,JSON.stringify(c.example));n++;}}console.log('AUDIT',cards.length,'cards;',n,'unmatched');if(n)process.exit(1);"
Path("/tmp/toeic-audit.js").write_text(audit,encoding="utf-8")
subprocess.run(["node","/tmp/toeic-audit.js"],check=True)
p.write_text(s,encoding="utf-8")
print("SUCCESS: All 331 source cards contain an example with at least one matching red focus; learning storage unchanged.")
