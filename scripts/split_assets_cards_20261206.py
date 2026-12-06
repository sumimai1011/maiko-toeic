from pathlib import Path
import re,json,base64,hashlib,subprocess
p=Path("index.html")
s=p.read_text(encoding="utf-8")
old=s
assets=Path("assets/cards")
assets.mkdir(parents=True,exist_ok=True)
mapping={}
def extract(m):
    uri=m.group(0)
    if uri in mapping:return mapping[uri]
    mime,payload=uri.split(";base64,",1)
    ext={"png":"png","jpeg":"jpg","jpg":"jpg","webp":"webp","gif":"gif","svg+xml":"svg","avif":"avif"}.get(mime.split("/")[-1])
    assert ext, mime
    data=base64.b64decode(payload,validate=True)
    path=assets/(hashlib.sha256(data).hexdigest()[:32]+"."+ext)
    path.write_bytes(data)
    mapping[uri]=path.as_posix()
    return mapping[uri]
s=re.sub(r'data:image/(?:png|jpeg|jpg|webp|gif|svg\+xml|avif);base64,[A-Za-z0-9+/]+={0,2}',extract,s)
assert mapping, "No inline image assets found"
# Verify the transformation is lossless before changing data layout.
restored=s
for uri,path in mapping.items():restored=restored.replace(path,uri)
assert restored==old
assert len(s)<len(old)//2,(len(s),len(old))
# Keep execution order, IDs, overrides, storage keys and all app logic intact.
start=s.index("const BASE=")+len("const BASE=")
base,n=json.JSONDecoder().raw_decode(s[start:])
end=start+n
a=s.index("BASE.push(",end)+len("BASE.push(")
b=s.index("\n);",a)
extra=json.loads("["+s[a:b].strip().strip(",")+"]")
assert isinstance(base,list) and isinstance(extra,list)
folder=Path("data/cards")
folder.mkdir(parents=True,exist_ok=True)
tags=[]
for group,rows in [("base",base),("extra",extra)]:
    for i in range(0,len(rows),50):
        path=folder/f"{group}-{i//50+1:03d}.js"
        payload=json.dumps(rows[i:i+50],ensure_ascii=False,separators=(",",":")).replace("</","<\\/")
        assert json.loads(payload)==rows[i:i+50]
        path.write_text(f'globalThis.TOEIC_CARD_DATA.{group}.push(...'+payload+');\n',encoding="utf-8")
        tags.append(f'<script src="{path.as_posix()}"></script>')
s=s[:a]+"...globalThis.TOEIC_CARD_DATA.extra"+s[b:]
s=s[:start]+"globalThis.TOEIC_CARD_DATA.base.slice()"+s[end:]
anchor=re.search(r"<script(?:\s[^>]*)?>",s,re.I)
assert anchor
s=s[:anchor.start()]+'<script>globalThis.TOEIC_CARD_DATA={base:[],extra:[]};</script>\n'+"\n".join(tags)+"\n"+s[anchor.start():]
version="20261206-split-01"
assert s.count("20261206-list-next-01")==1
s=s.replace("20261206-list-next-01",version)
for i,js in enumerate(re.findall(r"<script(?:\s[^>]*)?>(.*?)</script>",s,re.S|re.I)):
    path=Path(f"/tmp/toeic-split-{i}.js")
    path.write_text(js,encoding="utf-8")
    subprocess.run(["node","--check",str(path)],check=True)
for path in folder.glob("*.js"):subprocess.run(["node","--check",str(path)],check=True)
p.write_text(s,encoding="utf-8")
Path("ui-version.json").write_text(json.dumps({"version":version}),encoding="utf-8")
print("PASS",len(old.encode()),"->",len(s.encode()),"HTML bytes;",len(mapping),"images;",len(base)+len(extra),"source records; IDs and app logic unchanged")
