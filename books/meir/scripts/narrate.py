import json, base64, os, sys, time, wave, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL = os.environ.get("TTS_MODEL", "gemini-3.1-flash-tts-preview")
VOICE = os.environ.get("VOICE", "Sulafat")
DIRECTION = ("Read this aloud as a bedtime picture book for a four-year-old. Warm, gentle, unhurried, with soft pauses "
             "between lines. Sound curious and tender, never sing-song. Pronounce Hebrew words the way a religious "
             "Jewish parent would: Meir as May-EER, Mashiach as Ma-SHEE-ach, Beis HaMikdash, Yerushalayim, cheder, tzitzis.\n\n")
story = json.load(open(os.path.join(ROOT, "story.json")))
items = [("00", story["title"] + ".")] + [(p["id"], p["text"]) for p in story["pages"]]
only = sys.argv[1:]
for pid, text in items:
    if only and pid not in only: continue
    out = os.path.join(ROOT, "audio", f"page{pid}.wav")
    if os.path.exists(out): continue
    body = {"contents": [{"parts": [{"text": DIRECTION + text}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
              "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOICE}}}}}
    for attempt in range(4):
        try:
            req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent",
                data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": "dummy"})
            d = json.load(urllib.request.urlopen(req, timeout=300))
            pcm = base64.b64decode(d["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
            with wave.open(out, "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm)
            print(pid, "ok", flush=True); break
        except urllib.error.HTTPError as e:
            msg = e.read().decode()[:200]; print(pid, e.code, msg, flush=True); time.sleep(25)
        except Exception as e:
            print(pid, "err", e, flush=True); time.sleep(10)
