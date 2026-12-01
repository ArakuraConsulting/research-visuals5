import json, base64, sys, os, urllib.request, concurrent.futures as cf
MODEL = os.environ.get("MODEL", "gemini-3-pro-image")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, "images")
STYLE = ("Style: a warm, gentle picture-book illustration for a Jewish preschool storybook. Soft gouache and watercolor "
 "with clean, rounded shapes and smooth shading. Characters have sweet cherub-like faces: very round heads, full rosy "
 "cheeks, small button noses, big shining dark eyes, soft happy expressions. Bright, cheerful, wholesome colors with a "
 "cozy glow. Imagined scenes are painted in a softer, luminous, dreamy layer with a light sparkle so the reader can tell "
 "what is real and what Meir imagines. Absolutely no words, letters, captions, or text anywhere in the image.")
MEIR = ("Meir: a sturdy 4-year-old religious Jewish boy who clearly looks four, not a toddler. Round face, full rosy cheeks, "
 "warm hazel-brown eyes that crinkle when he smiles, and a wide, cheeky grin showing small teeth. Short, straight dark-brown "
 "hair, cut close on the sides, with a soft fringe falling forward over his forehead; no long curly side locks. A small white "
 "crocheted kippah sitting toward the back of his head. A white button shirt with the sleeves rolled to the elbows, a beige "
 "buttoned vest, beige knee-length shorts, white tzitzis strings hanging at his side, brown socks, and light grey-beige suede loafers.")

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
