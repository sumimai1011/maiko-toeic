from pathlib import Path
import re,subprocess,json
p=Path("index.html");s=p.read_text(encoding="utf-8")
# The inspected DOM has .answer and #rates as siblings inside .answerRow.
# Use CSS directly so layout does not depend on button visibility or JS timing.
s=s.replace("  requestAnimationFrame(fitToeicStudyCard);","",1)
s=s.replace('window.addEventListener("resize",()=>requestAnimationFrame(fitToeicStudyCard));',"",1)
css=r"""
/* Stable study layout: answer scrolls independently of fixed rating controls. */
#card .answerRow{display:flex!important;flex-direction:column!important;min-height:0!important;flex:1 1 auto!important;position:relative!important;overflow:hidden!important}
#card .answer{position:relative!important;inset:auto!important;transform:none!important;flex:1 1 0!important;min-height:0!important;height:auto!important;max-height:none!important;overflow-y:auto!important;overflow-x:hidden!important;display:block!important;-webkit-overflow-scrolling:touch;padding-bottom:12px!important;box-sizing:border-box!important}
#card #rates{position:relative!important;inset:auto!important;transform:none!important;flex:0 0 auto!important;margin-top:8px!important;z-index:2}
#card #memoimg{max-width:70%!important;max-height:min(22dvh,190px)!important;width:auto!important;height:auto!important;object-fit:contain!important}
#card #example{font-size:21.6px!important;line-height:1.4!important;margin-top:8px!important;overflow-wrap:anywhere}
"""
s=s.replace("</style>",css+"\n</style>",1)
s=s.replace('20261129-layout-03','20261129-layout-04')
# Provide an explicit update control in the app home view, keeping the same origin and storage.
old='<div class="note"><span id="registered">0</span>カード登録済み</div>'
assert old in s
s=s.replace(old,old+'<button id="toeicRefresh" type="button" style="font-size:12px;background:transparent;border:0;color:var(--muted);padding:8px">最新版に更新</button>',1)
anchor="\nrenderHome();"
assert anchor in s
s=s.replace(anchor,r'''
$("toeicRefresh").addEventListener("click",()=>{
 const url=new URL(location.href);
 url.searchParams.set("ui",Date.now().toString());
 location.replace(url.href);
});
'''+anchor,1)
js=re.findall(r"<script(?:\s[^>]*)?>(.*?)</script>",s,re.S|re.I)
assert len(js)==1
Path("/tmp/toeic-final-layout.js").write_text(js[0],encoding="utf-8")
subprocess.run(["node","--check","/tmp/toeic-final-layout.js"],check=True)
p.write_text(s,encoding="utf-8")
Path("ui-version.json").write_text(json.dumps({"version":"20261129-layout-04"}),encoding="utf-8")
print("SUCCESS: stable scrollable answer and separate buttons, 21.6px example font, manual refresh control")
