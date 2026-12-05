"""Record every page with ONE model and ONE voice into audio/<OUT>/. Stops at the first quota error so voices never mix."""
import json, base64, os, sys, wave, subprocess, urllib.request, re, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
MODEL = os.environ.get("TTS_MODEL", "gemini-3.8-flash-tts"); VOICE = "Sulafat"; OUT = os.environ.get("OUT", "new")
DIR = ("Read this aloud as a bedtime picture book for a four-year-old. Warm, gentle, unhurried, with soft pauses between lines. "
       "Sound curious and tender, never sing-song; let the funny lines be a little playful. Pronounce Hebrew words the way a religious "
       "Jewish parent would: Meir as May-EER, Mashiach as Ma-SHEE-ach, Yerushalayim, Beis HaMikdash, tzitzis, navi.\n\n")
s = json.load(open("story.json"))
items = [("00", s["title"] + "\nBased on a true story.\nWritten by Yael Simon.")] + [(p["id"], p["text"]) for p in s["pages"]]
for pid, text in items:
    out = f"audio/{OUT}/page{pid}.mp3"
    if os.path.exists(out): continue
    body = {"contents": [{"parts": [{"text": (DIR if "3.8" not in MODEL else "") + text}]}],
            "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOICE}}}}}
    req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent",
        data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": "dummy"})
    d = None
    for attempt in range(8):
        try:
            d = json.load(urllib.request.urlopen(req, timeout=300)); break
        except urllib.error.HTTPError as e:
            msg = e.read().decode()
            if e.code == 429 and "PerMinute" in msg:
                delay = int((re.findall(r'"retryDelay": "(\d+)s"', msg) or ["60"])[0]) + 5
                print(pid, "waiting", delay, "s", flush=True); time.sleep(delay); continue
            print(pid, "STOP", e.code, re.findall(r"quotaId.: .([A-Za-z-]+)", msg), msg[:120].replace("\n", " "), flush=True); sys.exit(0)
    if d is None: print(pid, "STOP retries"); sys.exit(0)
    pcm = base64.b64decode(d["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
    w = wave.open("audio/" + OUT + "/tmp.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm); w.close()
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", "audio/" + OUT + "/tmp.wav", "-af",
        "silenceremove=stop_periods=-1:stop_duration=1.2:stop_threshold=-40dB:stop_silence=1.0", "-ac", "1", "-b:a", "64k", out], check=True)
    os.remove("audio/" + OUT + "/tmp.wav"); print(pid, "ok", round(len(pcm) / 48000), "s", flush=True)
print("DONE")
