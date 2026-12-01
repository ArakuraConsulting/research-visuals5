import json, base64, sys, os, urllib.request, concurrent.futures as cf
MODEL = os.environ.get("MODEL", "gemini-3-pro-image")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, "images")
STYLE = ("Style: a warm, gentle picture-book illustration for a Jewish preschool storybook. Soft gouache and watercolor "
 "with clean, rounded shapes and smooth shading. Characters have sweet cherub-like faces: very round heads, full rosy "
 "cheeks, small button noses, big shining dark eyes, soft happy expressions. Bright, cheerful, wholesome colors with a "
 "cozy glow. Imagined scenes are painted in a softer, luminous, dreamy layer with a light sparkle so the reader can tell "
 "what is real and what Meir imagines. Absolutely no words, letters, captions, or text anywhere in the image.")
MEIR = ("Meir: a sturdy 4-year-old religious Jewish boy, exactly as in the approved character sheet. Round face, full rosy "
 "cheeks, warm brown eyes, and a wide happy grin showing small teeth. Short, straight dark-brown hair with a soft fringe over "
 "his forehead; no side curls. A small white crocheted kippah with a stitched rim. A white shirt with the sleeves rolled to "
 "the elbows, a beige buttoned vest, beige knee-length shorts, white tzitzis strings hanging at both sides, brown socks, "
 "and grey-beige loafers.")

RAFI = ("Rafi: Meir's little brother, about two and a half, clearly a little boy. Jewish boys traditionally do not cut their "
 "hair until age three, which is the only reason his hair is long; in every other way he looks like a boy: boy's clothes, no "
 "bows, no clips, no dresses, no pink. Very round, chubby face, full rosy cheeks, light olive skin, big sparkling dark-brown "
 "eyes, thick dark eyebrows, and a huge open-mouthed laugh showing small baby teeth; cheeky and full of mischief. Thick, wavy, "
 "dark-brown hair that would reach his shoulders, with a short fringe across his forehead; most of it is gathered into one "
 "small sprout on the very top of his head, tied with a hair bobble that has two little round beads on it, and shorter wisps "
 "fall loose around his face and neck. Sturdy, chubby toddler body with a round tummy, short legs, and dimpled hands; the top "
 "of his head reaches about Meir's shoulder. A soft mint-green T-shirt, dark navy shorts, and small white velcro sneakers. No kippah.")

def call(prompt, refs=(), aspect="4:3"):
    parts = []
    for r in refs:
        parts.append({"inline_data": {"mime_type": "image/png", "data": base64.b64encode(open(r,"rb").read()).decode()}})
    parts.append({"text": prompt})
    body = {"contents": [{"parts": parts}],
            "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": aspect}}}
    req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent",
        data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": "dummy"})
    d = json.load(urllib.request.urlopen(req, timeout=300))
    for p in d["candidates"][0]["content"]["parts"]:
        if "inlineData" in p: return base64.b64decode(p["inlineData"]["data"])
    raise RuntimeError(json.dumps(d)[:500])

def sheet():
    p = (f"Character reference sheet. {MEIR} Show Meir three times on a plain cream background: front view standing and "
         f"smiling, three-quarter view holding a red toy building brick, and sitting cross-legged looking delighted. {STYLE}")
    open(os.path.join(IMG, "meir_ref.png"), "wb").write(call(p, aspect="16:9"))

def page(pg):
    ref = os.path.join(IMG, "meir_ref.png")
    p = (f"Illustrate one page of a children's picture book. Keep Meir exactly as he looks in the reference image "
         f"(same face, hair, kippah, clothes, art style). {MEIR}\nScene: {pg['scene']}\n"
         f"Leave a calm, softly colored area near the top or one side where story text could be placed later. {STYLE}")
    for attempt in range(3):
        try:
            open(os.path.join(IMG, f"page{pg['id']}.png"), "wb").write(call(p, refs=[ref])); return pg['id'], "ok"
        except Exception as e: err = str(e)
    return pg['id'], "FAIL " + err[:300]

if __name__ == "__main__":
    if sys.argv[1] == "sheet": sheet(); print("sheet ok")
    else:
        story = json.load(open(os.path.join(ROOT, "story.json")))
        ids = sys.argv[2:] or [p["id"] for p in story["pages"]]
        with cf.ThreadPoolExecutor(6) as ex:
            for r in ex.map(page, [p for p in story["pages"] if p["id"] in ids]): print(*r, flush=True)
