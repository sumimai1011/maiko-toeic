from pathlib import Path
import re,subprocess
p=Path("index.html")
s=p.read_text(encoding="utf-8")
old='exampleEl.style.marginTop=x.example ? "20px" : "";'
assert s.count(old)==1
s=s.replace(old,'exampleEl.style.marginTop=x.example ? "8px" : "";',1)
# Use CSS scaling on the actual element as well, so it is independent of
# whether the card is visible when showCard computes styles.
assert 'exampleEl.style.fontSize=(originalExampleSize*1.8)+"px";' in s
# Inspect relevant HTML/CSS for debugging without printing embedded images.
for m in re.finditer(r'<[^>]{0,500}\bid=["\x27]example["\x27][^>]{0,500}>',s): print("EXAMPLE ELEMENT",m.group())
for m in re.finditer(r'[^{}]{0,180}\{[^{}]{0,500}\}',s.split("</style>",1)[0]):
 if re.search(r'example|\.ex\b|cardExample',m.group(),re.I):print("STYLE",m.group())
# Add cache-control hint for standalone browser navigation (no storage reset).
if '<meta http-equiv="Cache-Control"' not in s:
 s=s.replace("<head>",'<head>\n<meta http-equiv="Cache-Control" content="no-cache">',1)
js=re.findall(r"<script(?:\s[^>]*)?>(.*?)</script>",s,re.S|re.I)
assert len(js)==1
Path("/tmp/check-example-position.js").write_text(js[0],encoding="utf-8")
subprocess.run(["node","--check","/tmp/check-example-position.js"],check=True)
p.write_text(s,encoding="utf-8")
print("SUCCESS: 8px example margin, 1.8x font retained; storage unchanged.")
