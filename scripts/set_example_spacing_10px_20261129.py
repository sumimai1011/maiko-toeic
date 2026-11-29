from pathlib import Path
import re,json,subprocess
p=Path("index.html");s=p.read_text(encoding="utf-8")
old=' #example{margin-top:24px!important}'
assert s.count(old)==1
s=s.replace(old,' #example{margin-top:10px!important}',1)
old='visible?"8px":"24px"'
assert s.count(old)==1
s=s.replace(old,'visible?"8px":"10px"',1)
assert '20261129-layout-05' in s
s=s.replace('20261129-layout-05','20261129-layout-06')
js=re.findall(r"<script(?:\s[^>]*)?>(.*?)</script>",s,re.S|re.I)
assert len(js)==1
Path("/tmp/toeic-spacing-check.js").write_text(js[0],encoding="utf-8")
subprocess.run(["node","--check","/tmp/toeic-spacing-check.js"],check=True)
p.write_text(s,encoding="utf-8")
Path("ui-version.json").write_text(json.dumps({"version":"20261129-layout-06"}),encoding="utf-8")
print("SUCCESS: 10px image-free, 8px image cards, all other settings and progress unchanged.")
