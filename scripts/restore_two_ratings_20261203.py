from pathlib import Path
import re,json,subprocess
p=Path("index.html")
s=p.read_text(encoding="utf-8")
button='        <button class="r1" data-score="1">🤔 うろ覚え</button>\n'
assert s.count(button)==1
s=s.replace(button,"",1)
assert s.count('data-score="2"')==1 and s.count('data-score="0"')==1
assert 'const gaps=[3,7,14,30];' in s
assert 'requeueOnce(x,5);' in s
assert '20261203-srs-01' in s
s=s.replace('20261203-srs-01','20261203-srs-02')
js=re.findall(r"<script(?:\s[^>]*)?>(.*?)</script>",s,re.S|re.I)
assert len(js)==1
Path("/tmp/toeic-two-buttons.js").write_text(js[0],encoding="utf-8")
subprocess.run(["node","--check","/tmp/toeic-two-buttons.js"],check=True)
p.write_text(s,encoding="utf-8")
Path("ui-version.json").write_text(json.dumps({"version":"20261203-srs-02"}),encoding="utf-8")
print("SUCCESS: two buttons; spaced repetition and progress unchanged")
