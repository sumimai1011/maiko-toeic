from pathlib import Path
import re,json,subprocess
p=Path("index.html")
s=p.read_text(encoding="utf-8")
def rep(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b,1)
rep('class="quietDelete" type="button" aria-label="このカードを削除">削除</button>','class="quietDelete" type="button" aria-label="このカードを削除">🗑 削除</button>')
rep('(viewingDeleted?"復元":"🗑")','(viewingDeleted?"復元":"🗑 削除")')
rep('</style>','''/* Compact centered menu and visible removal controls */
.menu #showAll{width:76%!important;max-width:280px!important;min-width:0!important;justify-self:center!important}
.studybar #deleteCurrent{display:inline-flex!important;align-items:center;justify-content:center;visibility:visible!important;opacity:1!important;color:#a44b60;background:#fff1f3;border:1px solid #efcdd5;border-radius:10px;font-size:12px;font-weight:700;min-height:36px;padding:6px 9px;white-space:nowrap;flex:0 0 auto}
#list .row .quietDelete{display:inline-flex!important;align-items:center;justify-content:center;visibility:visible!important;opacity:1!important;background:#fff1f3;color:#a44b60;border:1px solid #efcdd5;border-radius:10px;font-size:12px;white-space:nowrap;padding:6px 8px}
#toggleDeleted{color:#795e70;text-decoration:underline}
</style>''')
rep('20261206-personal-delete-01','20261206-personal-delete-02')
assert '$("deleteCurrent").onclick=' in s and 'function changeDeleted(c,remove)' in s
assert 'word-point-progress-v10' in s and 'toeic_personal_deleted_v1' in s
js=re.findall(r"<script(?:\s[^>]*)?>(.*?)</script>",s,re.S|re.I)
assert len(js)==1
Path("/tmp/toeic-ui-check.js").write_text(js[0],encoding="utf-8")
subprocess.run(["node","--check","/tmp/toeic-ui-check.js"],check=True)
p.write_text(s,encoding="utf-8")
Path("ui-version.json").write_text(json.dumps({"version":"20261206-personal-delete-02"}),encoding="utf-8")
print("SUCCESS compact centered menu; visible delete controls; storage unchanged")
