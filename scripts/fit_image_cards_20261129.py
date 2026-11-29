from pathlib import Path
import re,subprocess,json
p=Path("index.html")
s=p.read_text(encoding="utf-8")
# Obtain actual ancestor markup, not inferred class names. Strip large inline assets.
m=re.search(r'<div id="example" class="ex">',s)
assert m
print("CARD MARKUP",re.sub(r'data:[^"\x27 ]{100,}',"[asset]",s[max(0,m.start()-2200):m.end()+2200]))
# Make the existing card contents fit a scrollable region, leaving action controls untouched.
# The example element and its ancestor are discovered in the rendered DOM.
css=r"""
/* 2026-11-29: compact mnemonic images and scrollable card text. */
#example{flex-shrink:0;overflow-wrap:anywhere}
.toeicStudyContent{min-height:0!important;overflow-y:auto!important;overflow-x:hidden!important;-webkit-overflow-scrolling:touch;overscroll-behavior-y:contain}
.toeicStudyContent img.toeicMnemonic{max-width:70%!important;max-height:min(22dvh,190px)!important;object-fit:contain!important;width:auto!important;height:auto!important;flex-shrink:1!important}
.toeicStudyActions{flex-shrink:0!important;position:relative!important;z-index:2}
.toeicStudyShell{min-height:0!important}
"""
assert "</style>" in s
s=s.replace("</style>",css+"\n</style>",1)
anchor='exampleEl.style.overflowWrap="anywhere";'
assert s.count(anchor)==1
s=s.replace(anchor,anchor+"\n  requestAnimationFrame(fitToeicStudyCard);",1)
helper=r"""
function fitToeicStudyCard(){
 const ex=$("example");
 if(!ex||!ex.getClientRects().length)return;
 const buttons=[...document.querySelectorAll("button")].filter(b=>b.getClientRects().length&&(/まだ|覚えた/.test(b.textContent||"")));
 const miss=buttons.find(b=>(b.textContent||"").includes("まだ"));
 const got=buttons.find(b=>(b.textContent||"").includes("覚えた"));
 if(!miss||!got)return;
 let actions=miss.parentElement;
 while(actions&&!actions.contains(got))actions=actions.parentElement;
 if(!actions)return;
 let shell=ex.parentElement;
 while(shell&&!shell.contains(actions))shell=shell.parentElement;
 if(!shell||shell===document.body)return;
 // Keep all card content together, but outside the answer buttons.
 let content=ex;
 while(content.parentElement!==shell)content=content.parentElement;
 let actionBranch=actions;
 while(actionBranch.parentElement!==shell)actionBranch=actionBranch.parentElement;
 if(content===actionBranch)return;
 shell.classList.add("toeicStudyShell");
 actionBranch.classList.add("toeicStudyActions");
 content.classList.add("toeicStudyContent");
 // If the example itself is a direct child, wrap the preceding content siblings.
 if(content===ex){
  let wrap=shell.querySelector(":scope > .toeicStudyWrapped");
  if(!wrap){
   wrap=document.createElement("div");
   wrap.className="toeicStudyWrapped toeicStudyContent";
   const before=[...shell.children].filter(el=>el!==actionBranch&&(el===ex||Boolean(el.compareDocumentPosition(ex)&Node.DOCUMENT_POSITION_FOLLOWING)));
   shell.insertBefore(wrap,before[0]||actionBranch);
   for(const el of before)wrap.appendChild(el);
  }
  ex.classList.remove("toeicStudyContent");
  content=wrap;
 }
 for(const img of shell.querySelectorAll("img")){
  if(!actionBranch.contains(img)){
   img.classList.add("toeicMnemonic");
   // Scale relative to its established display width, preserving aspect ratio.
   if(!img.dataset.toeicSized&&img.getBoundingClientRect().width>0){
    img.dataset.toeicSized="1";
    img.style.setProperty("max-width",Math.floor(img.getBoundingClientRect().width*.7)+"px","important");
   }
  }
 }
 // Calculate available space using the action buttons' actual top edge.
 // Avoid changing the shell or button placement.
 const c=content.getBoundingClientRect(),a=actionBranch.getBoundingClientRect();
 const available=Math.floor(a.top-c.top-12);
 if(available>60){
  content.style.setProperty("max-height",available+"px","important");
  content.style.setProperty("overflow-y","auto","important");
 }
 content.scrollTop=0;
}
window.addEventListener("resize",()=>requestAnimationFrame(fitToeicStudyCard));
"""
anchor="\nrenderHome();"
assert anchor in s
s=s.replace(anchor,"\n"+helper+anchor,1)
# Add a same-origin version check. On standalone activation fetch just a tiny
# version file, and navigate only if a newer version is confirmed. Never clear storage.
version="20261129-layout-03"
update=r"""
const TOEIC_UI_RELEASE=__VERSION__;
async function checkToeicUiRelease(){
 try{
  const response=await fetch(new URL("ui-version.json",location.href),{cache:"no-store"});
  if(!response.ok)return;
  const info=await response.json();
  if(!info.version||info.version===TOEIC_UI_RELEASE)return;
  // One attempted refresh per version per running page; avoid a reload loop
  // if the server/CDN has not yet finished publishing the HTML.
  if(sessionStorage.getItem("toeic_ui_refresh_attempt")===info.version)return;
  sessionStorage.setItem("toeic_ui_refresh_attempt",info.version);
  const url=new URL(location.href);
  url.searchParams.set("ui",info.version);
  location.replace(url.href);
 }catch(e){}
}
window.addEventListener("pageshow",checkToeicUiRelease);
document.addEventListener("visibilitychange",()=>{if(!document.hidden)checkToeicUiRelease();});
""".replace("__VERSION__",json.dumps(version))
s=s.replace(anchor,"\n"+update+anchor,1)
# Print any existing refresh or service worker mechanism for inspection.
print("CACHE MECHANISMS",[(m.group(),s[max(0,m.start()-70):m.end()+100]) for m in re.finditer(r'serviceWorker|location\.reload|manifest|apple-mobile-web-app-capable',s,re.I)][:20])
js=re.findall(r"<script(?:\s[^>]*)?>(.*?)</script>",s,re.S|re.I)
assert len(js)==1
Path("/tmp/toeic-layout-check.js").write_text(js[0],encoding="utf-8")
subprocess.run(["node","--check","/tmp/toeic-layout-check.js"],check=True)
p.write_text(s,encoding="utf-8")
Path("ui-version.json").write_text(json.dumps({"version":version}),encoding="utf-8")
print("SUCCESS: image sizing, scrollable content, version check; no progress storage changes.")
