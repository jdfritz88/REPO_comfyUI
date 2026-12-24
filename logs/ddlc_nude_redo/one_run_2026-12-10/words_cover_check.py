"""Does 3c's word list say everything 2b to 3b answered - is any detail left out?

Every answer on the record has an owner step (the step that gave it). 3b's job is to state every one of those answers as
a sentence: a "not seen" or "hidden" answer becomes a sentence of what must stay hidden, a "seen" or given one becomes a
sentence of what must show. The three accessory answers are 3c's job instead (3c names the accessory from C12 and takes
its place from 2j), so they are looked for on 3c's own list.

Each answer gets the words it must appear as. An answer with nothing written down here is a gap, so a new answer cannot
slip through silently. Writes words_cover_check.txt; exit code 1 on any gap or contradiction.
"""
import json
import os
import re
import sys

B = os.path.dirname(os.path.abspath(__file__))
REC = os.path.join(B, "scan_record.json")
WORDS = sys.argv[1] if len(sys.argv) > 1 else os.path.join(B, "step03b_words.txt")
SPECS = os.path.join(B, "step03c_specs.txt")
REPORT = os.path.join(B, "words_cover_check.txt")

rec = json.load(open(REC, encoding="utf-8"))
items = rec["items"]

# what each answer must appear as, and (for a negative answer) what must not be said of it
MUST = {
    "far eye": (r"far eye is hidden", r"far eye is shown"),
    "far ear": (r"far ear is hidden", r"far ear is shown"),
    "far shoulder": (r"far shoulder is hidden", r"far shoulder is shown"),
    "far elbow": (r"far elbow is hidden", r"far elbow is shown"),
    "far wrist": (r"far wrist is hidden", r"far wrist is shown"),
    "far hand": (r"far hand is hidden", r"far hand is shown"),
    "near shoulder": (r"near shoulder is shown", r"near shoulder is hidden"),
    "near elbow": (r"near elbow is shown", r"near elbow is hidden"),
    "near wrist": (r"near wrist is shown", r"near wrist is hidden"),
    "near hand": (r"near hand shows", r"near hand is hidden"),
    "far breast": (r"far breast is hidden|far one does not show", r"far breast shows"),
    "mouth": (r"mouth stays as it is", r"mouth is hidden"),
    "hair over face": (r"hair lies over her face", r"hair over face is hidden"),
    "chin down / up": (r"chin is level", r"chin is (down|up)"),
    "crop": (r"whole body fits in the picture", r"she runs off the picture"),
    "mound": (r"mound (cannot|could not|is out of view|is in view)", r"mound shows"),
    "sitting": (r"standing upright", r"she is sitting"),
    "lying": (r"standing upright", r"she is lying"),
    "hip height": (r"hip joints sit at", r"hips tilt"),
    "hip width": (r"hip width|width across her hips|hips? (are|is) wide|widest", None),
    "near hip": (r"near hip", None),
    "far hip": (r"far hip", None),
    "near thigh": (r"near thigh", None),
    "far thigh": (r"far thigh", None),
    "turn side": (r"head is turned to the picture left", r"head is turned to the picture right"),
    "hair colour": (r"her hair is ", None),
    "hair length": (r"to her chest|to her shoulder|to her waist|to her hip|past her hip", None),
    "hair side": (r"falling on|falls down her back|down the back", None),
    "hair over face": (r"lies over her face", None),
    "hair over shoulder": (r"over a shoulder", None),
    "hair over breast": (r"over a breast", None),
    "hair down the back": (r"down her back", None),
    "hair strands": (r"loose strands", None),
    "hair spread": (r"masses", None),
    "hair direction": (r"masses are", None),
    "crotch": (r"crotch", None),
    "near toes": (r"near toes", r"near toes (is|are) hidden"),
    "near heel": (r"near heel", r"near heel is hidden"),
    "far toes": (r"far toes", r"far toes (shows|are shown)"),
    "far heel": (r"far heel", r"far heel shows"),
    "near toes on the ground": (r"near toes are (raised|down|not read)", None),
    "near heel on the ground": (r"near heel is (raised|down|not read)", None),
    "far toes on the ground": (r"far toes are (raised|down|not read)", None),
    "far heel on the ground": (r"far heel is (raised|down|not read)", None),
    "near foot pointing": (r"near foot pointing (is|cannot)", None),
    "far foot pointing": (r"far foot pointing (is|cannot)", None),
}

ACCESSORY_PLACE = {"left": "picture-left temple", "right": "picture-right temple", "top": "top of her head",
                   "throat": "throat", "back": "base of her ponytail"}

words = open(WORDS, encoding="utf-8").read()
w = words.lower()
specs = open(SPECS, encoding="utf-8").read().lower() if os.path.exists(SPECS) else ""

out = ["3b word coverage, %s" % __import__("datetime").datetime.now().isoformat(timespec="seconds"), ""]
faults = []
covered = 0

# every named place the record holds must be stated on 3c's list, with its own direction
places = rec.get("accessories") or []
place_bad = []
for p in places:
    where = ACCESSORY_PLACE.get(p.get("where", ""), p.get("where", ""))
    if p["state"] == "seen":
        ok = p.get("name", "").lower() in specs and "shows at" in specs and where in specs
        want = "shows at " + str(where)
    else:
        ok = p.get("name", "").lower() in specs and "is not seen" in specs and where in specs
        want = "is not seen at " + str(where)
    if not ok:
        place_bad.append(want)
if not places:
    place_bad.append("the record holds no accessory place at all")

for name in sorted(items):
    state = items[name].get("state", "")
    if name.startswith("accessory"):
        if place_bad:
            faults.append("%s: 3c does not state %s" % (name, ", ".join(place_bad)))
            out.append("  %-20s %-9s MISSING on 3c (%s)" % (name, state, ", ".join(place_bad)))
        else:
            covered += 1
            out.append("  %-20s %-9s on 3c: all %d places stated" % (name, state, len(places)))
        continue

    if name.startswith("drop, "):
        continue                       # a dropped joint is a map fact, checked in its own section below
    if name not in MUST:
        faults.append("%s: no words written down for it" % name)
        out.append("  %-20s %-9s NO WORDS EXPECTED YET" % (name, state))
        continue
    good, bad = MUST[name]
    hit = re.search(good, w)
    clash = re.search(bad, w) if bad else None
    if hit and not clash:
        covered += 1
        out.append("  %-20s %-9s said: %s" % (name, state, hit.group(0)))
    elif hit and clash:
        faults.append("%s: says both '%s' and '%s'" % (name, hit.group(0), clash.group(0)))
        out.append("  %-20s %-9s CONTRADICTION: '%s' and '%s'" % (name, state, hit.group(0), clash.group(0)))
    else:
        faults.append("%s (%s): nothing says it" % (name, state))
        out.append("  %-20s %-9s LEFT OUT" % (name, state))

# B20: the tagged parts must also stand in 3b's own block and in 3c's own block, never only in the carried lines
out.append("")
out.append("B20 - every tagged part in the own lines of 3b and 3c")
TAGS = ("unseen", "not seen", "hidden")
blocks3 = rec["say"]
b2l = [y for y in blocks3 if y["stage"] == "2l"][0]["lines"]
b3 = [y for y in blocks3 if y["stage"] == "3b"][0]["lines"]
b3c = [y for y in blocks3 if y["stage"] == "3c"][0]["lines"]
say3 = b3[len(b2l):]                 # 3b's own lines: everything after what it was handed
sayb = b3c[len(b3):]                 # 3c's own lines
b3d = [y for y in blocks3 if y["stage"] == "3d"][0]["lines"]
sayc = b3d[len(b3c):]                # 3d's own lines - it acknowledges the tagged set, forcing no spec
tagged = [k for k in items if items[k].get("state") in TAGS]
for name in sorted(tagged):
    for label, own in (("3b", say3), ("3c", sayb), ("3d", sayc)):
        hit = [ln for ln in own if (" " + name + " ") in ln and any(t in ln for t in TAGS)]
        if hit:
            covered += 1
        else:
            faults.append("%s: not in %s's own lines" % (name, label))
            out.append("  %-20s MISSING from %s's own lines" % (name, label))
out.append("  tagged parts: %d, each owed in all three blocks" % len(tagged))

# the drop rule: every joint off the map owes its compensation sentence, and 3b, 3c and 3d each owe its own line
out.append("")
drops = sorted(n for n in items if n.startswith("drop, "))
out.append("dropped joints: %d, each owed a compensation and an own line in 3b, 3c and 3d" % len(drops))
for name in drops:
    part = name[len("drop, "):]
    place = str((items[name].get("why") or "")).split(" - ")[0]
    sentence = "her %s is %s; nothing of it comes past her outline" % (part, place)
    if re.search(re.escape(sentence.lower()), w):
        covered += 1
    else:
        faults.append("%s: no compensation sentence" % name)
        out.append("  %-20s MISSING compensation: %s" % (name, sentence))
    for label, own, need in (("3b", say3, "dropped: " + part), ("3c", sayb, "compensation: Her " + part),
                             ("3d", sayc, "acknowledged, dropped and compensated: " + part)):
        if [ln for ln in own if need in ln]:
            covered += 1
        else:
            faults.append("%s: no own line in %s" % (name, label))
            out.append("  %-20s MISSING own line in %s" % (name, label))
if not drops:
    out.append("  nothing is off the map on this picture")


out.insert(1, "answers on the record: %d, each answered in the words or on 3c's list" % len(items))
out.append("")
out.append("places that carry an answer: %d (the %d answers above, plus their own-line places)" % (covered, len(items)))
out.append("VERDICT: %s" % ("PASS - every answer is said" if not faults else "FAIL - %d answers left out or contradicted"
                                                                  % len(faults)))
for f in faults:
    out.append("  " + f)
open(REPORT, "w", encoding="utf-8").write("\n".join(out) + "\n")
print("\n".join(out))
sys.exit(1 if faults else 0)
