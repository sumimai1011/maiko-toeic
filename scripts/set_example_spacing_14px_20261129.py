from pathlib import Path
import re,json,subprocess
p=Path("index.html");s=p.read_text(encoding="utf-8")
for old,new in [(' #example{margin-top:12px!important}',' #example{margin-top:14px!important}'),('visible?"8px":"12px"','visible?"8px":"14px"'),('20261129-layout-07','20261129-layout-08')]:
 assert s.count(old)==1,(old,s.count(old))
 s=s.replace(old,new,1)
js=re.findall(r"<script(?:\s[^>]*)?>(.*?)</script>",s,re.S|re.I)
assert len(js)==1
Path("/tmp/toeic-spacing.js").write_text(js[0],encoding="utf-8")
subprocess.run(["node","--check","/tmp/toeic-spacing.js"],check=True)
p.write_text(s,encoding="utf-8")
Path("ui-version.json").write_text(json.dumps({"version":"20261129-layout-08"}),encoding="utf-8")
print("SUCCESS: 14px image-free, 8px image cards; no face visibility or storage changes.")
