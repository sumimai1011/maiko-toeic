from pathlib import Path
import re,json,subprocess
p=Path("index.html");s=p.read_text(encoding="utf-8")
# Restore original face visibility rules: the added display overrides bypassed them.
for selector in ["#card .answerRow","#card .answer"]:
 pattern=re.escape(selector)+r"\{[^{}]*\}"
 matches=list(re.finditer(pattern,s))
 assert matches,selector
 for m in reversed(matches):
  old=m.group()
  if "display:" in old and "!important" in old:
   new=re.sub(r"display:[^;{}]+!important;?","",old)
   s=s[:m.start()]+new+s[m.end():]
   print("RESTORED",selector)
# Keep original layout on the question face; apply custom layout only when
# the existing reveal state actually makes the answer visible.
css=s.split("</style>",1)[0]
for m in re.finditer(r"[^{}]{0,180}\{[^{}]{0,800}\}",css):
 if re.search(r"\.answer(?:Row)?\b|\.rates\b|#rates|\.revealed\b|\.flipped\b",m.group()) and len(m.group())<980: print("RULE",m.group())
for m in re.finditer(r'(?:classList\.(?:add|remove|toggle)|style\.display)[^\n;]{0,180}',s):
 if re.search(r'answer|card|rates|reveal|show|flip',m.group(),re.I): print("STATE",m.group())
old=' #example{margin-top:10px!important}'
assert s.count(old)==1
s=s.replace(old,' #example{margin-top:12px!important}',1)
old='visible?"8px":"10px"'
assert s.count(old)==1
s=s.replace(old,'visible?"8px":"12px"',1)
s=s.replace("20261129-layout-06","20261129-layout-07")
js=re.findall(r"<script(?:\s[^>]*)?>(.*?)</script>",s,re.S|re.I)
assert len(js)==1
Path("/tmp/toeic-face.js").write_text(js[0],encoding="utf-8")
subprocess.run(["node","--check","/tmp/toeic-face.js"],check=True)
p.write_text(s,encoding="utf-8")
Path("ui-version.json").write_text(json.dumps({"version":"20261129-layout-07"}),encoding="utf-8")
print("SUCCESS: removed forced face display, 12px example spacing, progress unchanged.")
