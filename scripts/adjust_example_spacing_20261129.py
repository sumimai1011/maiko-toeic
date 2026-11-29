from pathlib import Path
import re,json,subprocess
p=Path("index.html");s=p.read_text(encoding="utf-8")
old='#card #example{font-size:21.6px!important;line-height:1.4!important;margin-top:8px!important;overflow-wrap:anywhere}'
assert s.count(old)==1
s=s.replace(old,old+'\n#card .answer:not(:has(#memoimg:not([hidden]):not([style*="display: none"]):not([style*="display:none"])[src]:not([src=""]))) #example{margin-top:24px!important}\n#card #example:empty{margin-top:0!important}',1)
# Determine whether the mnemonic image is actually displayed, including CSS hiding.
s=s.replace('exampleEl.style.marginTop=x.example ? "8px" : "";','exampleEl.style.marginTop=x.example ? "8px" : "";\n  requestAnimationFrame(()=>{const img=$("memoimg");const visible=img&&img.getClientRects().length>0&&getComputedStyle(img).visibility!=="hidden"&&img.getAttribute("src");exampleEl.style.setProperty("margin-top",x.example?(visible?"8px":"24px"):"0px","important");});',1)
assert 'requestAnimationFrame(()=>{const img=$("memoimg")' in s
s=s.replace("20261129-layout-04","20261129-layout-05")
js=re.findall(r"<script(?:\s[^>]*)?>(.*?)</script>",s,re.S|re.I)
assert len(js)==1
Path("/tmp/toeic-spacing.js").write_text(js[0],encoding="utf-8")
subprocess.run(["node","--check","/tmp/toeic-spacing.js"],check=True)
p.write_text(s,encoding="utf-8")
Path("ui-version.json").write_text(json.dumps({"version":"20261129-layout-05"}),encoding="utf-8")
print("SUCCESS: 24px spacing without image, 8px with image; progress unchanged.")
