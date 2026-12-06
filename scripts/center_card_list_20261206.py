from pathlib import Path
import json,re,subprocess
p=Path("index.html")
s=p.read_text(encoding="utf-8")
assert s.count('<button id="showAll"')==1
assert '<button id="showPoints"' not in s
assert s.count("</style>")==1
s=s.replace("</style>",'/* Single remaining menu button: full width, centered on all screen sizes. */\n.menu{display:grid!important;grid-template-columns:minmax(0,1fr)!important;justify-items:stretch!important;width:100%;margin-left:auto;margin-right:auto}\n.menu #showAll{grid-column:1/-1;width:100%;max-width:none;text-align:center;justify-self:center}\n</style>',1)
assert s.count("20261206-point-cards-01")==1
s=s.replace("20261206-point-cards-01","20261206-menu-center-01")
assert "toeic_daily_actual_answers_v2" in s and "const gaps=[3,7,14,30];" in s
js=re.findall(r"<script(?:\s[^>]*)?>(.*?)</script>",s,re.S|re.I)
assert len(js)==1
Path("/tmp/toeic-menu.js").write_text(js[0],encoding="utf-8")
subprocess.run(["node","--check","/tmp/toeic-menu.js"],check=True)
p.write_text(s,encoding="utf-8")
Path("ui-version.json").write_text(json.dumps({"version":"20261206-menu-center-01"}),encoding="utf-8")
print("SUCCESS: card list button full width and centered; cards and study history unchanged")
