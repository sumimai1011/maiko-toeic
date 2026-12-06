from pathlib import Path
import json
p=Path("index.html")
s=p.read_text()
marker="/* Mobile list overflow fix v3 */"
css="""
/* Mobile list overflow fix v3 */
#panel,#list{width:100%!important;max-width:100%!important;min-width:0!important;box-sizing:border-box!important}
#list{grid-template-columns:minmax(0,1fr)!important}
#list .row{display:grid!important;grid-template-columns:minmax(0,1fr) auto!important;width:100%!important;max-width:100%!important;min-width:0!important;box-sizing:border-box!important;overflow:hidden!important}
#list .row .rt,#list .row .word,#list .row .meaning{min-width:0!important;max-width:100%!important;white-space:normal!important;overflow-wrap:anywhere!important;word-break:break-word!important}
#list .row .quietDelete{justify-self:end!important;max-width:100%!important;width:auto!important}
"""
if marker not in s:
    assert "</style>" in s
    s=s.replace("</style>",css+"</style>",1)
s=s.replace("20261206-personal-delete-02","20261206-personal-delete-03")
assert '20261206-personal-delete-03' in s
p.write_text(s)
Path("ui-version.json").write_text(json.dumps({"version":"20261206-personal-delete-03"}))
