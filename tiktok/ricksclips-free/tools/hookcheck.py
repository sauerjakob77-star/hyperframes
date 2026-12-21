"""Checks a video's opening line against HOOKS.md, from audio/words.json.
usage: python3 hookcheck.py <project_dir>
"""
import json, os, re, sys

BAD_STARTS = ("in", "back", "did", "this is the story", "meet", "once", "so", "today", "have you")
words = json.load(open(os.path.join(sys.argv[1], "audio/words.json")))["words"]
end = next(i for i, w in enumerate(words) if re.search(r"[.?!]$", w["w"]) and not w["w"].endswith(".."))
line = " ".join(w["w"] for w in words[:end + 1]); dur = words[end]["t1"]
first = re.sub(r"[^a-z0-9 ]", "", " ".join(w["w"] for w in words[:4]).lower())
problems = []
if end + 1 > 11: problems.append("line 1 has %d words (max 11)" % (end + 1))
if dur > 2.5: problems.append("line 1 ends at %.2f s (max 2.5 s)" % dur)
if re.match(r"^(in )?\d{3,4}\b", first) or re.match(r"^in (the )?(year|\d)", first): problems.append("opens with a year: move the date into line 2")
elif any(first.startswith(b + " ") for b in BAD_STARTS): problems.append('opens with a lead-in ("%s"): start with the story' % first.split()[0])
if words[0]["t0"] > 0.1: problems.append("voice starts at %.2f s (start at 0)" % words[0]["t0"])
long0 = words[1]["t0"] - words[0]["t0"] if len(words) > 1 else 0
if long0 > 0.6: problems.append("the first word takes %.2f s" % long0)
print("line 1: %s  (%d words, %.2f s)" % (line, end + 1, dur))
print("\n".join("  - " + p for p in problems) if problems else "  hook ok")
