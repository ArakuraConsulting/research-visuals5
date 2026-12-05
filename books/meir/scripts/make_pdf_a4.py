"""Build book-A4.pdf: A4 landscape for home printing. Picture on top, text band below, 8mm margins."""
import json, os, re, html, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
s = json.load(open("story.json")); esc = html.escape
def u(p): return f"file://{ROOT}/{p}"
def md(t):
    t = esc(t); t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t); return re.sub(r"\*(.+?)\*", r"<i>\1</i>", t)
au = json.load(open("scripts/author.json")); hood = open("scripts/hoodie_note.txt").read().strip()
src = [l[2:] for l in open("scripts/sources.md").read().splitlines() if l.startswith("- ")]
P = []
P.append(f'''<section class="pg"><img class="art" src="{u("images/cover.jpg")}"><div class="band cover"><div><h1>What Will Meir Imagine?</h1>
<p class="sub">Based on a true story</p></div><p class="by">Written by Yael Simon</p></div></section>''')
P.append('<section class="pg center"><p class="ded">For Meir and Rafi</p></section>')
ep, ref = s["epigraph"].rsplit(" (", 1)
P.append(f'<section class="pg center"><div class="epi"><p>{esc(ep)}</p><p class="ref">({esc(ref)}</p></div></section>')
for p in s["pages"]:
    st = "".join(f"<p>{'<br>'.join(esc(l) for l in x.splitlines())}</p>" for x in p["text"].split("\n\n"))
    P.append(f'<section class="pg"><img class="art" src="{u("images/page"+p["id"]+".jpg")}"><div class="band"><div class="txt">{st}</div><span class="num">{int(p["id"])}</span></div></section>')
P.append('<section class="pg notes"><h2>For grown-ups: the sources behind Meir\'s city</h2><p class="lead">Each thing Meir builds comes from a real source.</p><ul>'
         + "".join(f"<li>{md(l)}</li>" for l in src) + f'</ul><p class="hood"><b>{esc(hood.split(":",1)[0])}:</b>{esc(hood.split(":",1)[1])}</p></section>')
P.append(f'<section class="pg center"><div class="about"><h2>About the author</h2><p>{esc(au["back"])}</p></div></section>')
css = '''
@page { size: A4 landscape; margin: 0 }
* { box-sizing: border-box }
body { margin: 0; font-family: "Nunito", sans-serif; color: #2a2f45; -webkit-print-color-adjust: exact; print-color-adjust: exact }
.pg { width: 297mm; height: 210mm; padding: 8mm; display: flex; flex-direction: column; gap: 4mm; page-break-after: always; overflow: hidden; background: #fff }
.art { width: 281mm; height: 156.8mm; object-fit: cover; border-radius: 3mm; display: block; flex: none }
.band { flex: 1; position: relative; display: flex; align-items: center; min-height: 0; padding: 0 2mm }
.txt { width: 100%; height: 100%; column-count: 3; column-gap: 9mm; column-fill: balance; font-family: "Fredoka", sans-serif; font-size: 13pt; line-height: 1.3; overflow: hidden; padding-right: 8mm }
.txt p { margin: 0 0 1.6mm; break-inside: avoid }
.num { position: absolute; right: 1mm; bottom: 0; font: 600 9pt "Nunito"; color: #c9473f }
.cover { justify-content: space-between; align-items: center }
.cover h1 { font: 600 24pt "Fredoka", sans-serif; margin: 0 } .sub { margin: 1mm 0 0; font: italic 500 11pt "Nunito"; color: #c9473f } .by { margin: 0; font: 500 13pt "Nunito"; color: #6a6f85 }
.center { justify-content: center; align-items: center; text-align: center }
.ded { font: italic 500 26pt "Fredoka", sans-serif } .epi { max-width: 200mm; font: 500 22pt/1.4 "Fredoka", sans-serif } .ref { font: 400 13pt "Nunito"; color: #7a7f95 }
.about { max-width: 190mm; font: 400 15pt/1.5 "Nunito" } .about h2, .notes h2 { font: 600 20pt "Fredoka", sans-serif; margin: 0 0 4mm }
.notes { padding: 12mm 14mm; display: block } .notes .lead { color: #6a6f85; margin: 0 0 4mm } .notes ul { columns: 2; column-gap: 10mm; margin: 0; padding-left: 5mm; font-size: 10pt; line-height: 1.4 }
.notes li { margin-bottom: 2mm; break-inside: avoid } .hood { font-size: 10pt; margin: 4mm 0 0; padding-top: 3mm; border-top: 1px solid #e2d8c4 }
'''
fit = '''<script>document.fonts.ready.then(()=>{document.querySelectorAll('.txt').forEach(t=>{let s=13;
for(const n of [1,2,3,4]){t.style.columnCount=n; if(t.scrollWidth<=t.clientWidth+1 && t.scrollHeight<=t.clientHeight+1) break;}
while((t.scrollHeight>t.clientHeight+1||t.scrollWidth>t.clientWidth+1)&&s>8){s-=0.5;t.style.fontSize=s+'pt';}});document.body.dataset.ready=1;});</script>'''
doc = f'''<!doctype html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Fredoka:wght@400;500;600&family=Nunito:ital,wght@0,400;0,500;0,600;1,500&display=swap" rel="stylesheet">
<style>{css}</style></head><body>{"".join(P)}{fit}</body></html>'''
open("book-a4.html", "w").write(doc)
js = f'''const {{chromium}}=require("playwright");(async()=>{{const b=await chromium.launch();const p=await b.newPage();
await p.goto("file://{ROOT}/book-a4.html",{{waitUntil:"networkidle"}});await p.waitForSelector("body[data-ready]");
const r=await p.evaluate(()=>[...document.querySelectorAll('.txt')].map(t=>t.style.fontSize||'13pt').join(' '));console.log('sizes',r);
await p.pdf({{path:"{ROOT}/book-A4.pdf",format:"A4",landscape:true,printBackground:true,preferCSSPageSize:true}});await b.close();}})();'''
subprocess.run(["node", "-e", js], check=True); os.remove("book-a4.html"); print("a4 ok")
