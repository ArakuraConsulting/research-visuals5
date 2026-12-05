"""Build hachai-submission.md (markdown view) and hachai-email.txt (plain text email body) from story.json."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
s = json.load(open("story.json"))
words = sum(len(p["text"].split()) for p in s["pages"])
approx = int(round(words, -1))
note = ("Meir is four, and to him everything is something: chairs become a train, a can of straws becomes a tree, the Shabbos lamps "
 "become a tower shining out to the world. When he hears in class that the whole world will be good when Mashiach comes, he starts to "
 "build it, using what the Torah tells us: shuls coming to Eretz Yisrael, gates of precious stones, the wolf with the lamb, a world "
 "with no sickness and no jealousy. Along the way he discovers that the one who is happy with what he has is truly rich, and he lets "
 "his little brother Rafi take a turn driving. The story ends with a gentle, open question for every child: when everything is "
 "already everything, what will we imagine?")
body = ["Dear Mrs. Rosenfeld,", "",
 f"I am submitting my picture book manuscript, What Will Meir Imagine?, for your consideration. It is about {approx} words, written for ages 3-6, and based on a true story.",
 "", note, "", json.load(open("scripts/author.json"))["about"], "", "The Torah sources behind each idea in the story are listed in a short note for parents at the end of the manuscript.", "",
 "Thank you for your time and consideration.", "", "Yael Simon", "", "----------", "",
 "WHAT WILL MEIR IMAGINE?", "Based on a true story", "by Yael Simon", "",
 "Yael Simon", "[Postal address]", "[Phone number]", "[Email address]", "",
 f"Approximately {approx} words. Ages 3-6.", "", "----------", "", "For Meir and Rafi", "", s["epigraph"], ""]
for p in s["pages"]:
    body += [f"[Page {int(p['id'])}]", ""] + p["text"].splitlines() + [""]
body += ["----------", "", "SOURCE NOTE FOR PARENTS", ""]
body += [l[2:].replace("**", "").replace("*", "") for l in open("scripts/sources.md").read().splitlines() if l.startswith("- ")]
txt = "\n".join(body) + "\n"
open("hachai-email.txt", "w").write(txt)
open("hachai-submission.md", "w").write("# Hachai submission email (paste into the body; no attachments)\n\n**To:** editor@hachai.com  \n"
 "**Subject:** Manuscript submission: What Will Meir Imagine? (picture book, ages 3-6)\n\n---\n\n" + txt)
print(words, "words")
