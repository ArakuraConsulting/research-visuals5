"""Rebuild manuscript.md, gemini-prompts.md and the data inside book.html from story.json."""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from gen import STYLE, MEIR, RAFI
os.chdir(ROOT)
s = json.load(open("story.json"))
SHEET = (f"Create a character reference sheet for a children's picture book, landscape 16:9. {MEIR} Show Meir three times "
         f"on a plain cream background: front view standing and smiling, three-quarter view holding one red toy building brick, and one view from behind showing the beaded hood, "
         f"and sitting cross-legged looking delighted. {STYLE}")
RAFI_SHEET = (f"Create a character reference sheet for Meir's little brother Rafi, in exactly the same soft watercolor "
              f"picture-book style as Meir's attached character sheet, landscape 16:9, plain cream background. {RAFI} "
              f"Show Rafi four times: standing and laughing with his whole face; toddling forward holding one wooden block in "
              f"both hands; from behind, so the hair sprout and bobble are clearly visible; and sitting on the floor next to "
              f"Meir (exactly as in his attached sheet) so their sizes are clear. {STYLE}")
def page_prompt(p):
    jer = (" JERUSALEM RULE: whenever Jerusalem appears, show golden Jerusalem-stone walls, houses and the Kotel only. Never show "
           "the Dome of the Rock, Al-Aqsa, or any gold or silver dome, mosque, minaret or crescent." if re.search(r"Jerusalem|Yerushalayim|Beis HaMikdash", p["scene"]) else "")
    extra = " Rafi must look exactly like his character sheet." if "Rafi" in p["scene"] else ""
    return (f"Next page of the same picture book, widescreen 16:9. CHARACTER LOCK: the attached character sheets are the only "
            f"reference for how the children look. Copy Meir exactly from his sheet: a 4-year-old with a big round head, very round "
            f"face, full round cheeks, big round shining eyes, short chubby body and short legs (head about one quarter of his height), "
            f"very short dark-brown hair, a sky-blue cloth kippah, his blue beaded hoodie, black skinny jeans and black Chelsea boots. "
            f"Do not make him older, taller, slimmer, or give him a longer face. No readable words or letters on his clothes or beads. Scene: {p['scene']} Leave a calm, softly colored area near the top or one side "
            f"where story text will go.{extra}{jer} {STYLE}")
# prompts
L = [f"# {s['title']}: Gemini illustration prompts\n", "## How to use these in the Gemini app\n",
 "1. Open a **new** Gemini chat and choose **Create images** (Nano Banana Pro). Keep every page in this **same chat** so Meir stays consistent.",
 "2. Meir's character sheet is approved. In the same chat, keep going page by page; in a new chat, attach the approved sheet first.",
 "3. Paste each page prompt in order. If Meir starts to drift, **attach the saved character sheet** and add: *Keep Meir exactly like the attached reference.*",
 "4. If a picture is close but not right, reply in plain words (\"make him look more surprised\") rather than starting over.",
 "5. Download each finished page as `page01`, `page02`, and so on, and send them back to Claude.\n", "---\n",
 "## Prompt 0: Meir character sheet (approved)\n", "```", SHEET, "```\n",
 "## Prompt R: Rafi character sheet (make this before page 3; attach Meir's approved sheet)\n", "```", RAFI_SHEET, "```\n"]
for p in s["pages"]:
    L += [f"## Page {p['id']}  ({p['text'].splitlines()[0]})\n", "```", page_prompt(p), "```\n"]
open("gemini-prompts.md", "w").write("\n".join(L))
# manuscript
M = [f"# {s['title']}\n", "*Based on a true story*  \nWritten by Yael Simon\n", "*For Meir and Rafi*\n", f"*{s['epigraph']}*\n", "---\n"]
for p in s["pages"]:
    M += [f"### Page {p['id']}\n", "\n\n".join("  \n".join(st.split("\n")) for st in p["text"].split("\n\n")) + "\n"]
M.append(open("scripts/sources.md").read())
M.append("\n**" + open("scripts/hoodie_note.txt").read().strip().replace(":", ":**", 1) + "\n")
au = json.load(open("scripts/author.json"))
M.append("\n---\n\n## About the author\n\n**Back cover or final page:**\n\n" + au["back"] + "\n\n**Jacket flap or inside page:**\n\n" + au["flap"] + "\n")
open("manuscript.md", "w").write("\n".join(M))
# book.html data
pages = [dict(p, prompt=page_prompt(p)) for p in s["pages"]]
data = json.dumps({"title": s["title"], "epigraph": s["epigraph"], "sheet": SHEET, "rafi": RAFI_SHEET, "pages": pages}, ensure_ascii=False).replace("</", "<\\/")
h = open("book.html").read()
h = re.sub(r'(<script id="data" type="application/json">).*?(</script>)', lambda m: m.group(1) + data + m.group(2), h, count=1, flags=re.S)
open("book.html", "w").write(h)
print("built")
