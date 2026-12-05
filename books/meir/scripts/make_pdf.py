"""Build book.pdf: cover, epigraph, 18 story pages (text panel + illustration), sources note."""
import json, os, re, html, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
s = json.load(open("story.json"))
esc = html.escape
def img(id_):
    p = f"images/page{id_}.jpg"
    return f"file://{ROOT}/{p}" if os.path.exists(p) else None
cover = f"file://{ROOT}/images/cover.jpg" if os.path.exists("images/cover.jpg") else img("03")
def md_inline(t):
    t = esc(t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    return re.sub(r"\*(.+?)\*", r"<i>\1</i>", t)
src = [l[2:] for l in open("scripts/sources.md").read().splitlines() if l.startswith("- ")]
pages = []
pages.append(f'''<section class="pg"><div class="panel cover"><div class="bricks"><i></i><i></i><i></i></div>
<h1>What Will<br>Meir<br>Imagine?</h1><p class="true">Based on a true story</p><p class="by">Written by Yael Simon</p></div><div class="art"><img src="{cover}"></div></section>''')
pages.append('<section class="pg solo"><div class="ded"><p>For Meir and Rafi</p></div></section>')
pages.append(f'''<section class="pg solo"><div class="epi"><p>{esc(s["epigraph"].rsplit(" (",1)[0])}</p><p class="ref">{esc("(" + s["epigraph"].rsplit(" (",1)[1])}</p></div></section>''')
for p in s["pages"]:
    t = "".join(f"<p>{'<br>'.join(esc(l) for l in st.splitlines())}</p>" for st in p["text"].split("\n\n"))
    n = len(p["text"])
    size = "s3" if n > 330 else "s2" if n > 230 else "s1"
    im = img(p["id"])
    art = f'<img src="{im}">' if im else '<div class="todo">Illustration to come</div>'
    pages.append(f'''<section class="pg"><div class="panel {size}">{t}<span class="num">{int(p["id"])}</span></div><div class="art">{art}</div></section>''')
pages.append('<section class="pg solo notes"><div><h2>For grown-ups: the sources behind Meir\'s city</h2><p class="lead">Each thing Meir builds comes from a real source.</p><ul>'
             + "".join(f"<li>{md_inline(l)}</li>" for l in src) + "</ul>" + (lambda h: f'<p class="hoodie"><b>{esc(h.split(":",1)[0])}:</b>{esc(h.split(":",1)[1])}</p>')(open("scripts/hoodie_note.txt").read().strip()) + "</div></section>")
au = json.load(open("scripts/author.json"))
pages.append(f'<section class="pg solo"><div class="about"><h2>About the author</h2><p>{esc(au["back"])}</p></div></section>')
css = '''
@page { size: 16.25in 6.75in; margin: 0 }
* { box-sizing: border-box }
body { margin: 0; font-family: "Nunito", sans-serif; color: #2a2f45; -webkit-print-color-adjust: exact; print-color-adjust: exact }
.pg { width: 16.25in; height: 6.75in; display: flex; page-break-after: always; overflow: hidden; background: #fbf6ec }
.panel { width: 4.25in; padding: 0.55in 0.45in; display: flex; flex-direction: column; justify-content: center; gap: 0.16in; position: relative;
  font-family: "Fredoka", "Nunito", sans-serif; background: #fbf6ec }
.panel p { margin: 0 }
.s1 { font-size: 17pt; line-height: 1.42 } .s2 { font-size: 15pt; line-height: 1.38 } .s3 { font-size: 13pt; line-height: 1.34 }
.num { position: absolute; bottom: 0.3in; left: 0.45in; font: 600 10pt "Nunito", sans-serif; color: #c9473f }
.art { width: 12in; height: 6.75in; flex: none }
.art img { width: 100%; height: 100%; object-fit: cover; display: block }
.todo { width: 100%; height: 100%; display: grid; place-items: center; background: #efe6d4; color: #9a8f7a; font: 500 18pt "Fredoka", sans-serif }
.cover h1 { font-family: "Fredoka", sans-serif; font-weight: 600; font-size: 40pt; line-height: 1.05; margin: 0; color: #2a2f45 }

.true { font: italic 500 13pt "Nunito", sans-serif; color: #c9473f; margin-top: 0.12in }
.by { font: 500 15pt "Nunito", sans-serif; color: #6a6f85; margin-top: 0.1in }
.bricks { display: flex; gap: 6px } .bricks i { width: 34px; height: 20px; border-radius: 5px; background: #d8413a } .bricks i:nth-child(2){background:#f6c445} .bricks i:nth-child(3){background:#7fb6e6}
.solo { justify-content: center; align-items: center }
.ded { font: italic 500 24pt "Fredoka", sans-serif; text-align: center }
.epi { max-width: 8in; text-align: center; font: 500 22pt/1.4 "Fredoka", sans-serif } .epi .ref { font: 400 13pt "Nunito", sans-serif; color: #7a7f95; margin-top: 0.15in }
.about { max-width: 6.5in; text-align: center; font: 400 15pt/1.5 "Nunito", sans-serif } .about h2 { font: 600 20pt "Fredoka", sans-serif; margin: 0 0 0.2in }
.notes > div { width: 13in; columns: 2; column-gap: 0.6in; font-size: 10.5pt; line-height: 1.45 }
.notes h2 { column-span: all; font: 600 20pt "Fredoka", sans-serif; margin: 0 0 0.05in } .notes .lead { column-span: all; margin: 0 0 0.15in; color: #6a6f85 }
.notes .hoodie { column-span: all; margin: 0.15in 0 0; padding-top: 0.12in; border-top: 1px solid #e2d8c4 }
.notes ul { margin: 0; padding-left: 1.1em } .notes li { margin-bottom: 0.08in; break-inside: avoid }
'''
doc = f'''<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Fredoka:wght@400;500;600&family=Nunito:wght@400;600&display=swap" rel="stylesheet">
<style>{css}</style></head><body>{"".join(pages)}</body></html>'''
open("book-print.html", "w").write(doc)
js = f'''const {{chromium}} = require("playwright");
(async () => {{ const b = await chromium.launch(); const p = await b.newPage();
await p.goto("file://{ROOT}/book-print.html", {{waitUntil: "networkidle"}}); await p.evaluate(() => document.fonts.ready);
await p.pdf({{path: "{ROOT}/book.pdf", width: "16.25in", height: "6.75in", printBackground: true, preferCSSPageSize: true}}); await b.close(); }})();'''
subprocess.run(["node", "-e", js], check=True)
os.remove("book-print.html")
print("pdf ok")
