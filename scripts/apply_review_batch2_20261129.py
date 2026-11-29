import json,re,subprocess,unicodedata
from pathlib import Path
p=Path("index.html")
s=p.read_text(encoding="utf-8")
entries=json.loads("[[\"③主語＋動詞＋○○self\",\"S ＋ V ＋ 〇〇self\",\"自分で～する（再帰代名詞）\",\"He repaired the car himself.\",\"\",[\"himself\"]],[\"cause + 名詞\",\"cause delays\",\"cause ＋ 名詞\\n～を引き起こす\",\"Heavy rain may cause delays.\",\"\",[\"cause delays\"]],[\"接続詞 + S + be動詞\",\"When using this device, be careful.\",\"接続詞の後ろのSが主節のSと同じ場合、S＋be動詞を省略できる。\",\"省略前\\nWhen you are using this device, be careful.\\n省略後\\nWhen using this device, be careful.\",\"\",[\"you are\"]],[\"how + 形容詞／副詞 + S + V\",\"how quickly the team responded\",\"how ＋ 形容詞／副詞 ＋ S ＋ V\\nどれほど～なのか\",\"I know how quickly he works.（副詞）\\nI know how busy he is.（形容詞）\",\"\",[\"how quickly\",\"how busy\"]],[\"recognition\",\"recognition\",\"認識、表彰\",\"She received recognition for her outstanding work.\",\"\",[\"recognition\"]],[\"practices\",\"practices\",\"慣行、実践\",\"We follow standard business practices.\\nThe company promotes safe working practices.\",\"\",[\"practices\"]],[\"still と yet の位置の違い\",\"still と yet\",\"\",\"He still has not decided.\\nHe has not decided yet.\\nHe has not yet decided.\",\"\",[\"still\",\"yet\"]],[\"have since been\",\"have since been ＋ P.P.\",\"それ以来ずっと～されている\",\"The building has since been used as a museum.\",\"\",[\"has since been used\"]],[\"implication\",\"implication\",\"影響、含意\",\"The decision has serious implications for our business.\\nI understood the implication of his words.\",\"\",[\"implications\",\"implication\"]],[\"engagement\",\"engagement\",\"約束、予定\",\"I have a prior engagement.\",\"prior engagement：先約\",[\"prior engagement\"]],[\"handout\",\"handout\",\"配布資料\",\"Please read the handout before the meeting.\",\"\",[\"handout\"]]]")
st=s.index("const BASE=")+len("const BASE=")
base,used=json.JSONDecoder().raw_decode(s[st:])
a=s.index("BASE.push(")+len("BASE.push(")
b=s.index("\n);",a)
extra=json.loads("["+s[a:b].strip().strip(",")+"]")
cards=base+extra
def norm(x):
 return re.sub(r"[\s③④]","",unicodedata.normalize("NFKC",x).casefold().replace("〇","○").replace("～","~"))
def get(front):
 n=norm(front)
 found=[c for c in cards if c["front"]==front]
 if not found: found=[c for c in cards if norm(c["front"])==n]
 if not found and "self" in n: found=[c for c in cards if c["id"]=="mnemonic_20261126_3"]
 if not found and n.startswith("接続詞"): found=[c for c in cards if "接続詞" in c["front"] and "be" in c["front"].lower()]
 if not found and n.startswith("how+"): found=[c for c in cards if c["front"].lower().startswith("how") and "形容詞" in c["front"]]
 if not found and n.startswith("cause+"): found=[c for c in cards if c["front"].lower().startswith("cause") and "名詞" in c["front"]]
 assert len(found)==1,(front,[(c["id"],c["front"]) for c in found],[(c["id"],c["front"]) for c in cards if any(t in c["front"].lower() for t in ["self","接続詞","cause","how","still","when","since","practices"])])
 return found[0]
assert len(cards)==332,len(cards)
removed=get("when ～ing")
patches=[]
for old,front,meaning,example,note,highlights in entries:
 c=get(old)
 fields=dict(front=front,meaning=meaning,example=example,note=note,reviewHighlights=highlights)
 # Keep existing illustration unless explicitly requested otherwise.
 patches.append([c["id"],c["front"],fields])
 print("UPDATED",c["id"],c["front"],"=>",front)
assert len({(x[0],x[1]) for x in patches})==11
anchor="\nrenderHome();"
assert anchor in s
patch_js="""
// Approved second review batch; preserve original IDs and stored history.
for(const [id,oldFront,fields] of """+json.dumps(patches,ensure_ascii=False)+"""){
 const card=BASE.find(c=>c.id===id && (c.front===oldFront||c.front===fields.front));
 if(!card)throw new Error("Missing review card "+oldFront);
 Object.assign(card,fields);
}
{
 const i=BASE.findIndex(c=>c.id==="""+json.dumps(removed["id"])+""" && c.front==="""+json.dumps(removed["front"],ensure_ascii=False)+""");
 if(i>=0)BASE.splice(i,1);
}
"""
# Apply after existing startup overrides and before UI starts.
s=s.replace(anchor,patch_js+anchor,1)
# Whole-deck keyword highlighting, with explicit reviewed spans taking priority.
old='const highlights=x.reviewHighlights||[];'
assert s.count(old)==1
s=s.replace(old,'const highlights=reviewTerms(x,exampleText);',1)
# case-insensitive exact match and whole word boundaries; avoid partial highlighting of plurals
s=s.replace('const at=exampleText.indexOf(term,cursor);','const at=exampleText.toLowerCase().indexOf(term.toLowerCase(),cursor);',1)
s=s.replace('if(at>=0&&(best<0||at<best)){best=at;word=term;}','if(at>=0&&(best<0||at<best||(at===best&&term.length>word.length))){best=at;word=exampleText.slice(at,at+term.length);}',1)
s=s.replace('exampleEl.style.whiteSpace=x.reviewHighlights ? "pre-line" : "";','exampleEl.style.whiteSpace="pre-line";',1)
s=s.replace('mark.style.color="#c73748"','mark.style.color="#c52232"',1)
helper=r'''
function reviewTerms(x, text){
 const explicit=(x.reviewHighlights||[]).filter(Boolean);
 if(explicit.length)return explicit;
 const front=(x.front||"").normalize("NFKC").toLowerCase();
 const tokens=front.match(/[a-z]+(?:[-'][a-z]+)*/g)||[];
 const ignore=new Set(["s","v","o","a","b","x","p","pp","ing","noun","verb","adj","adv","etc"]);
 const irregular={be:"am is are was were been being",have:"has had having",do:"does did done doing",take:"takes took taken taking",give:"gives gave given giving",go:"goes went gone going",get:"gets got gotten getting",make:"makes made making",come:"comes came coming",run:"runs ran running",draw:"draws drew drawn drawing",write:"writes wrote written writing",seek:"seeks sought seeking",stand:"stands stood standing",throw:"throws threw thrown throwing",hold:"holds held holding",bring:"brings brought bringing",find:"finds found finding",lead:"leads led leading",pay:"pays paid paying",buy:"buys bought buying",leave:"leaves left leaving",read:"reads reading",say:"says said saying",weave:"weaves wove woven weaving",meet:"meets met meeting",send:"sends sent sending",set:"sets setting",put:"puts putting",rise:"rises rose risen rising",fall:"falls fell fallen falling"};
 function forms(w){
  const a=[w,w+"s",w+"es",w+"ed",w+"ing"];
  if(w.endsWith("e"))a.push(w+"d",w.slice(0,-1)+"ing");
  if(w.endsWith("y"))a.push(w.slice(0,-1)+"ies",w.slice(0,-1)+"ied");
  if(w.length>2)a.push(w+w.slice(-1)+"ed",w+w.slice(-1)+"ing");
  if(irregular[w])a.push(...irregular[w].split(" "));
  return a;
 }
 const focus=tokens.filter(w=>!ignore.has(w));
 const stop=new Set(["the","a","an","of","to","in","on","at","for","with","by","as","and","or","is","are","be","been","have","has","had","it","that","this","from","not"]);
 const content=focus.filter(w=>!stop.has(w));
 const key=content.length?content:focus;
 const all=new Set(focus.flatMap(forms)), essential=new Set(key.flatMap(forms));
 const hits=[];
 // Match real words, including inflections, rather than substrings.
 for(const line of text.split("\n")){
  const words=[...line.matchAll(/[A-Za-z]+(?:[-'][A-Za-z]+)*/g)];
  for(let i=0;i<words.length;i++){
   const w=words[i][0].toLowerCase();
   if(!essential.has(w))continue;
   let l=i,r=i;
   while(l>0&&all.has(words[l-1][0].toLowerCase()))l--;
   while(r+1<words.length&&all.has(words[r+1][0].toLowerCase()))r++;
   hits.push(line.slice(words[l].index,words[r].index+words[r][0].length));
   i=r;
  }
 }
 return [...new Set(hits)].sort((a,b)=>b.length-a.length);
}
'''
# Safe HTML for meaning/note, using explicit grammar focus.
helper+=r'''
function reviewEmphasis(value,terms){
 let out="",rest=String(value||"");
 while(rest.length){
  let best=-1,term="";
  for(const t of terms){
   if(!t)continue;
   const pos=rest.toLowerCase().indexOf(t.toLowerCase());
   if(pos>=0&&(best<0||pos<best||(pos===best&&t.length>term.length))){best=pos;term=t;}
  }
  if(best<0){out+=esc(rest);break;}
  out+=esc(rest.slice(0,best))+'<strong class="reviewFocus">'+esc(rest.slice(best,best+term.length))+'</strong>';
  rest=rest.slice(best+term.length);
 }
 return out;
}
'''
s=s.replace(anchor,"\n"+helper+anchor,1)
old_mean='$("meaning").innerHTML=esc(x.meaning) + (noteText ? \'<span class="cardNote">\'+esc(noteText)+\'</span>\' : "");'
assert s.count(old_mean)==1
s=s.replace(old_mean,r'''const meaningFocus=x.front==="When using this device, be careful."?["S＋be動詞を省略できる。"]:x.front==="cause delays"?["cause ＋ 名詞"]:x.front==="how quickly the team responded"?["how ＋ 形容詞／副詞 ＋ S ＋ V"]:[];
  const noteFocus=x.front==="engagement"?["prior engagement"]:reviewTerms(x,noteText||"");
  $("meaning").innerHTML=reviewEmphasis(x.meaning,meaningFocus)+(noteText?'<span class="cardNote">'+reviewEmphasis(noteText,noteFocus)+'</span>':"");''',1)
s=s.replace('$("meaning").style.whiteSpace=x.reviewHighlights ? "pre-line" : "";','$("meaning").style.whiteSpace="pre-line";',1)
s=s.replace('if(x.front==="still と yet の位置の違い"){','if(x.front==="still と yet"){',1)
s=s.replace("</style>",".reviewFocus{color:#c52232;font-weight:700;}\n</style>",1)
# Check source and syntax before writing.
js=re.findall(r"<script(?:\s[^>]*)?>(.*?)</script>",s,re.S|re.I)
assert len(js)==1
Path("/tmp/toeic-review-check.js").write_text(js[0],encoding="utf-8")
subprocess.run(["node","--check","/tmp/toeic-review-check.js"],check=True)
assert "const DAILY_TARGET=80;" in s
# Audit the actual data against the highlighter, printing all unmatched example text.
for c in cards:
 if c is removed:continue
 for id,old,fields in patches:
  if c["id"]==id and c["front"]==old:c.update(fields)
sample=[{k:c.get(k,"") for k in ("front","example","reviewHighlights","meaning","note")} for c in cards if c is not removed]
audit=helper.split("function reviewEmphasis")[0]+"\nconst cards="+json.dumps(sample,ensure_ascii=False)+";\nlet n=0;for(const c of cards){if(c.example&&!reviewTerms(c,c.example).length){console.log('UNMATCHED',c.front,JSON.stringify(c.example));n++;}else if(!c.example){console.log('NO_EXAMPLE',c.front);}}console.log('AUDIT',cards.length,'unmatched',n);"
Path("/tmp/toeic-audit.js").write_text(audit,encoding="utf-8")
subprocess.run(["node","/tmp/toeic-audit.js"],check=True)
p.write_text(s,encoding="utf-8")
print("SUCCESS: 332 -> 331 active cards; 11 edits, one duplicate removed. Original stored progress untouched.")
