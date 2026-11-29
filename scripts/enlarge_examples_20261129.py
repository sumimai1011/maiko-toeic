import re,subprocess
from pathlib import Path
p=Path("index.html")
s=p.read_text(encoding="utf-8")
# Inspect CSS rules and scale the actual example font size, not the heading.
css=s.split("</style>",1)[0]
rules=re.findall(r'([^{}]+)\{([^{}]*)\}',css)
matches=[(sel,body) for sel,body in rules if re.search(r'(?<![\w-])(?:#example|\.example)(?![\w-])',sel)]
print("EXAMPLE CSS",matches)
# Scale the computed original size per device; restore before measuring each card.
anchor='exampleEl.style.whiteSpace="pre-line";'
assert s.count(anchor)==1
s=s.replace(anchor,anchor+'''
  exampleEl.style.fontSize="";
  const originalExampleSize=parseFloat(getComputedStyle(exampleEl).fontSize);
  if(Number.isFinite(originalExampleSize))exampleEl.style.fontSize=(originalExampleSize*1.8)+"px";
  exampleEl.style.lineHeight="1.4";
  exampleEl.style.marginTop="20px";
  exampleEl.style.overflowWrap="anywhere";
''',1)
old="自分で～する（再帰代名詞）"
assert old in s
# JSON literal newline, preserved by the existing pre-line rendering.
s=s.replace(old,r"自分で～する\n（再帰代名詞）")
# Avoid a blank margin when an example is absent, while retaining the existing layout.
s=s.replace('exampleEl.style.marginTop="20px";','exampleEl.style.marginTop=x.example ? "20px" : "";',1)
js=re.findall(r"<script(?:\s[^>]*)?>(.*?)</script>",s,re.S|re.I)
assert len(js)==1
Path("/tmp/toeic-example-layout.js").write_text(js[0],encoding="utf-8")
subprocess.run(["node","--check","/tmp/toeic-example-layout.js"],check=True)
p.write_text(s,encoding="utf-8")
print("SUCCESS: example font scaled 1.8x, 20px spacing, reflexive pronoun newline; no storage changes.")
