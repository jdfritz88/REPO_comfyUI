# =============================================================================
# FREEDOM SYSTEM - STEP 8b picture sizes for one model (user, 2026-11-08, Q127 = 1)
#
# Add checkpoint/model (model_adder.py run_job) gives this file what it already gathered for the model, and gets
# back every picture size it found, one of them marked as the "default/preferred/commonly used" size. The sizes are
# saved as STEP 8b's presets for that model in user/default/canvas_sizes/<model>.json:
#   {"checkpoint", "label", "default": "896x1152", "sizes": [{"w", "h", "default", "where": [plain sentences]}],
#    "counted", "sources", "_saved"}   (+ "substitute": true when ComfyUI's own default stands in)
# Load checkpoint/model (web/checkpoint_picker.js) puts the default into 8b; 8b's menu (web/canvas_presets.js)
# lists every size and has the two buttons (user_default / user_add below); the STEP 7e WATCHER
# (web/checkpoint_prefix.js) checks both.
#
# Where sizes are looked for - every place a size was found in the research of 2026-11-08:
#   1. the maker's words: the version page and model page on Civitai, the Hugging Face model card with the same
#      file, and the maker's linked documents (the same texts the STEP 9b preset is read from). A size list with
#      picture counts (bigASP: "832x1216: 2229287") is ranked by its counts.
#   2. the maker's own example pictures of this exact version on Civitai: the size saved in the picture's settings,
#      else the starting size in its saved ComfyUI workflow, else the posted size worked back to its starting size.
#   3. other people's pictures of this exact version (the same pictures the STEP 9b counts use), found the same way.
# The default, in the same order as the STEP 9b presets: the maker's stated size (most-trained when counts are
# given, else the first one named); else the size most used in the maker's example pictures; else the size most
# used in other people's pictures; else - only when every look-up answered - ComfyUI's own default size.
#
# The sentence that says where the default came from (user, 2026-11-08, Q131 = 1, Q132 = 1): one template per
# origin, filled in with the facts. The origins counted on 2026-11-08 (session record section 27):
#   A. the maker's training list with picture counts      -> "because the maker trained it on more pictures ..."
#      (+ the most-trained size when it was left out)
#   B. the first size the maker writes                     -> "because it is the first size the maker writes ..."
#      (+ any size the maker wrote before it that was left out)
#   C. the maker's own example pictures                    -> "... so the maker's own example pictures decide"
#      (+ how their sizes were read: saved settings, saved ComfyUI workflow, posted size worked back)
#   C2. other people's pictures, the same way              -> "... so other people's pictures decide"
#   D. nothing found anywhere (Q132's fourth explanation)  -> "could not be determined ... ComfyUI's own default"
#   + one line naming any other size the maker wrote that was left out, and why.
# =============================================================================
import json
import os
import re
from collections import Counter

FACTORS = (1, 1.25, 1.3, 1.5, 2, 2.5, 3, 4)          # how much a posted picture may have been enlarged
# a size is not part of a longer number or a decimal ("1.1024x768", "1024x768.5"); a full stop after it is fine
# ("Use 1024x768." - missed until 2026-11-08, found by the template test)
SIZE_RE = re.compile(r"(?<!\d)(?<!\d\.)(\d{3,4})\s*[x×*]\s*(\d{3,4})(?!\d)(?!\.\d)")
COUNT_RE = re.compile(r"(?<!\d)(?<!\d\.)(\d{3,4})\s*[x×*]\s*(\d{3,4})\s*[:=-]\s*([\d,]{3,})")
DEFAULT_WORDS = "default/preferred/commonly used"
# how one picture's starting size was read (picture_size's third answer), in plain words, in this order
HOW = {"settings": "the size saved in the picture's own settings",
       "workflow": "the starting size in the ComfyUI workflow saved inside the picture",
       "posted": "the picture's posted size, divided back by the exact amount it had been enlarged"}
NUMBER_WORDS = {2: "two", 3: "three"}


def _start_size(w, h):
    """A size a model starts a picture at: both sides a multiple of 8, about one megapixel (SDXL keeps its training
    pictures near 1024 x 1024 pixels in count - SDXL paper, section 2.3)."""
    return w % 8 == 0 and h % 8 == 0 and 0.55e6 <= w * h <= 1.7e6 and 512 <= min(w, h) and max(w, h) <= 2048


def _left_out_because(w, h):
    """Why a written size was left out: "steps" (ComfyUI cannot set it) or "range" (not a starting size)."""
    return "steps" if (w % 8 or h % 8) else "range"


def _traced(w, h):
    """A posted picture's starting size: itself, or itself made smaller by one of FACTORS with no remainder. A posted
    picture carries no settings, so its starting size must be close to SDXL's one million pixels (0.75 to 1.3
    million, as in the count of 2026-11-08): an enlarged picture of about 1.5 million pixels (LUSTIFY's 1072 x 1376)
    is not taken for a starting size."""
    for f in FACTORS:
        bw, bh = w / f, h / f
        if bw == int(bw) and bh == int(bh) and _start_size(int(bw), int(bh)) and 0.75e6 <= bw * bh <= 1.3e6:
            return int(bw), int(bh)
    return None


def _from_workflow(meta):
    """The starting size inside a picture's saved ComfyUI workflow (meta["comfy"]), or None."""
    c = meta.get("comfy")
    if not c:
        return None
    try:
        c = json.loads(c) if isinstance(c, str) else c
    except Exception:
        return None
    nodes = (c.get("prompt") if isinstance(c, dict) and isinstance(c.get("prompt"), dict) else c) or {}
    if not isinstance(nodes, dict):
        return None
    for n in nodes.values():
        if not isinstance(n, dict) or "Latent" not in str(n.get("class_type", "")):
            continue
        i = n.get("inputs") or {}
        m = re.match(r"\s*(\d{3,4})\s*x\s*(\d{3,4})", str(i.get("resolution", "")))
        w, h = (int(m.group(1)), int(m.group(2))) if m else (i.get("width"), i.get("height"))
        if isinstance(w, int) and isinstance(h, int) and _start_size(w, h):
            return w, h
    return None


def picture_size(item):
    """(w, h, how) for one Civitai picture, or None. how: "settings", "workflow" or "posted"."""
    meta = item.get("meta") or {}
    m = re.match(r"\s*(\d{3,4})\s*x\s*(\d{3,4})\s*$", str(meta.get("Size", "")))
    if m and _start_size(int(m.group(1)), int(m.group(2))):
        return int(m.group(1)), int(m.group(2)), "settings"
    wf = _from_workflow(meta)
    if wf:
        return wf[0], wf[1], "workflow"
    if item.get("width") and item.get("height"):
        t = _traced(int(item["width"]), int(item["height"]))
        if t:
            return t[0], t[1], "posted"
    return None


def read_words(sources):
    """Every size the maker writes, in the order Add model reads the pages, each once:
    [{"w", "h", "page", "count" (training pictures, or None), "kept", "because" ("steps"/"range" when left out)}]."""
    out, seen = [], set()
    for lines, page in sources:
        text = " ".join(lines or [])
        counted = {(int(a), int(b)): int(c.replace(",", "")) for a, b, c in COUNT_RE.findall(text)}
        for a, b in SIZE_RE.findall(text):
            w, h = int(a), int(b)
            if (w, h) in seen:
                continue
            seen.add((w, h))
            keep = _start_size(w, h)
            out.append({"w": w, "h": h, "page": page, "count": counted.get((w, h)), "kept": keep,
                        "because": None if keep else _left_out_because(w, h)})
    return out


def from_text(sources):
    """The sizes the maker names that are kept, in order. sources: [(lines, page)]. Returns [(w, h, page, count)]."""
    return [(x["w"], x["h"], x["page"], x["count"]) for x in read_words(sources) if x["kept"]]


def count_pictures(items):
    """Counter of starting sizes, how many pictures were read, how many could be traced, and for each size a
    Counter of how its pictures' sizes were read ("settings" / "workflow" / "posted")."""
    c, hows = Counter(), {}
    for it in items:
        s = picture_size(it)
        if s:
            c[(s[0], s[1])] += 1
            hows.setdefault((s[0], s[1]), Counter())[s[2]] += 1
    return c, len(items), sum(c.values()), hows


# ----------------------------------------------------------------------------- the sentences
def _size(w, h):
    return "%d x %d" % (w, h)


def _join(parts):
    parts = list(parts)
    return parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " and " + parts[-1]


def _left_out_clause(group, because):
    """The end of a sentence saying why these written sizes were left out."""
    one = len(group) == 1
    if because == "steps":
        return ("ComfyUI's size box only takes sizes in steps of 8, so ComfyUI cannot set %s, and %s left out"
                % ("that size" if one else "those sizes", "it was" if one else "they were"))
    return ("%s outside what Add model accepts as a starting size (about 0.55 to 1.7 million pixels, each side 512 "
            "to 2048 pixels), so %s left out" % ("that size is" if one else "those sizes are",
                                                   "it was" if one else "they were"))


def _left_out_sentences(left, lead, after=""):
    """One sentence per reason: '<lead> 1200 x 900<after>, but ComfyUI's size box ...'."""
    out = []
    for because in ("steps", "range"):
        g = [x for x in left if x["because"] == because]
        if g:
            out.append("%s %s%s, but %s." % (lead, _join(_size(x["w"], x["h"]) for x in g), after,
                                              _left_out_clause(g, because)))
    return out


def _how_sentence(c):
    """How the deciding pictures' sizes were read."""
    n = sum(c.values())
    if len(c) == 1:
        m = next(iter(c))
        return ("Its size was read from %s." if n == 1 else "Each one's size was read from %s.") % HOW[m]
    parts = ["%d from %s" % (c[m], HOW[m]) for m in HOW if c.get(m)]
    return "Their sizes were read %s ways: %s." % (NUMBER_WORDS.get(len(c), str(len(c))), _join(parts))


def _decided_by(counter, default, whose, t, read, version, hows):
    """'<n> of the maker's <t> example pictures of <version> started at this size, more than at any other size.
    Each one's size was read from ...' (+ the pictures whose size could not be found, + a tie)."""
    n = counter[default]
    tie = [s for s, k in counter.items() if k == n and s != default]
    found = " whose starting size could be found" if read > t else ""
    if whose == "maker":
        part = ("all %d of the maker's example pictures of %s%s started at this size" % (n, version, found) if n == t and n > 1
                else "the maker's only example picture of %s%s started at this size" % (version, found)
                if n == t else "%d of the maker's %d example pictures of %s%s started at this size" % (n, t, version, found))
    else:
        part = ("all %d of other people's pictures of %s%s started at this size" % (n, version, found) if n == t and n > 1
                else "the only picture by other people of %s%s started at this size" % (version, found)
                if n == t else "%d of %d other people's pictures of %s%s started at this size" % (n, t, version, found))
    if tie:
        part += ". %s had just as many, and this size was found first, so it was picked" % _join(_size(*s) for s in tie)
    elif n < t:
        part += ", more than at any other size"
    out = part + ". " + _how_sentence(hows.get(default) or Counter())
    if read > t:
        out += " For %d more of %s, no starting size could be found." % (
            read - t, "the maker's pictures" if whose == "maker" else "other people's pictures")
    return out


def _cap(s):
    return s[:1].upper() + s[1:]


def _no_words(words):
    """The start of a sentence about the maker's words when none of them gives a starting size."""
    return "the maker writes no picture size" if not words else "the maker writes no picture size Add model can use"


def build(model_label, sources, maker_items, people_items, version_label):
    """Every size found, the default marked, with the sentence that says where the default came from. Returns the
    record for canvas_sizes/<model>.json (without the checkpoint name), or None when no size was found anywhere
    (Add model then asks substitute() for ComfyUI's own default, when every look-up answered)."""
    words = read_words(sources)
    said = [x for x in words if x["kept"]]
    left = [x for x in words if not x["kept"]]
    mk, mk_n, mk_t, mk_how = count_pictures(maker_items)
    pp, pp_n, pp_t, pp_how = count_pictures(people_items)
    sizes = {}

    def entry(w, h):
        return sizes.setdefault((w, h), {"w": w, "h": h, "default": False, "where": []})

    for x in said:
        entry(x["w"], x["h"])["where"].append("The maker names it on %s%s." % (
            x["page"], (" (%s training pictures)" % format(x["count"], ",")) if x["count"] else ""))
    for (w, h), n in mk.most_common():
        entry(w, h)["where"].append("%d of the maker's %d example pictures of %s started at this size." % (n, mk_t, version_label))
    for (w, h), n in pp.most_common():
        entry(w, h)["where"].append("%d of %d other people's pictures of %s started at this size." % (n, pp_t, version_label))
    if not sizes:
        return None

    start = "This is %s's %s size" % (model_label, DEFAULT_WORDS)
    told = []                                            # left-out sizes already named in the reason sentence
    counted = [x for x in said if x["count"]]
    if counted:                                          # A. the maker's training list
        best = max(counted, key=lambda x: x["count"])
        default = (best["w"], best["h"])
        tie = [x for x in counted if x["count"] == best["count"] and x is not best]
        more = [x for x in left if x["count"] and x["count"] > best["count"]]
        how_much = ("of the sizes Add model can use, the maker trained it on the most pictures" if more else
                    "the maker trained it on the most pictures" if tie else
                    "the maker trained it on more pictures at this size than at any other")
        why = "%s because %s: %s training pictures, in the maker's list on %s." % (
            start, how_much, format(best["count"], ","), best["page"])
        if tie:
            why += " %s %s the same count; this size comes first in the maker's list." % (
                _join(_size(x["w"], x["h"]) for x in tie), "has" if len(tie) == 1 else "have")
        if more:
            top = max(more, key=lambda x: x["count"])
            why += " The maker trained on more pictures at %s (%s), but %s." % (
                _size(top["w"], top["h"]), format(top["count"], ","), _left_out_clause([top], top["because"]))
            told.append(top)
    elif said:                                           # B. the first size the maker writes
        first = said[0]
        default = (first["w"], first["h"])
        why = "%s because it is the first size the maker writes, on %s." % (start, first["page"])
        before = words[:words.index(first)]              # all left out, or the first kept one would be earlier
        if before:
            why += " " + " ".join(_left_out_sentences(before, "The maker wrote", " before it"))
            told += before
    elif mk:                                             # C. the maker's own example pictures
        default = mk.most_common(1)[0][0]
        why = "%s. %s, so the maker's own example pictures decide: %s" % (
            start, _cap(_no_words(words)),
            _decided_by(mk, default, "maker", mk_t, mk_n, version_label, mk_how))
    else:                                                # C2. other people's pictures
        default = pp.most_common(1)[0][0]
        maker = ("no example pictures by the maker were found" if not mk_n else
                 "none of the maker's %d example pictures showed a starting size" % mk_n)
        why = "%s. %s and %s, so other people's pictures decide: %s" % (
            start, _cap(_no_words(words)), maker,
            _decided_by(pp, default, "people", pp_t, pp_n, version_label, pp_how))
    sizes[default]["default"] = True
    rest = [x for x in left if x not in told]
    sizes[default]["where"][:0] = [why] + _left_out_sentences(rest, "The maker also wrote" if said else "The maker wrote")

    def order(s):
        return (not s["default"], -len([x for x in s["where"] if x.startswith("The maker names")]),
                -mk.get((s["w"], s["h"]), 0), -pp.get((s["w"], s["h"]), 0))

    return {"label": model_label, "default": "%dx%d" % default, "sizes": sorted(sizes.values(), key=order),
            "counted": {"maker_pictures_read": mk_n, "maker_pictures_traced": mk_t,
                        "people_pictures_read": pp_n, "people_pictures_traced": pp_t}}


def comfy_default():
    """ComfyUI's own default size: the width and height its Empty Latent Image box starts with, read from ComfyUI's
    code (nodes.py EmptyLatentImage, 1024 x 1024 in this install on 2026-11-08), so an update that changes it is
    followed. Raises when it cannot be read - never guessed."""
    import nodes
    req = nodes.EmptyLatentImage.INPUT_TYPES()["required"]
    return int(req["width"][1]["default"]), int(req["height"][1]["default"])


def substitute(model_label, sources, maker_items, people_items, version_label, on_civitai, on_hf=True):
    """Q132's fourth explanation: no size was found anywhere and every look-up answered, so ComfyUI's own default
    size stands in. The record is marked "substitute": a later Add checkpoint/model that finds real sizes replaces it
    (model_adder.py write_canvas); a change made with 8b's buttons ends that."""
    w, h = comfy_default()
    words = read_words(sources)
    if not on_civitai and not on_hf:
        facts = "%s is not on Civitai or Hugging Face, so there were no maker's words or pictures to read" % model_label
    else:
        facts = [_no_words(words) if sources else "no page by the maker was found"]
        if not on_civitai:
            facts.append("%s is not on Civitai, so there were no pictures to read" % model_label)
        else:
            mk_n = len(maker_items)
            pp_n = len(people_items)
            facts.append("no example pictures by the maker of %s were found" % version_label if not mk_n else
                         "none of the maker's %d example pictures of %s showed a starting size" % (mk_n, version_label))
            facts.append("no other people's pictures of %s were found" % version_label if not pp_n else
                         "none of the %d other people's pictures of %s showed a starting size" % (pp_n, version_label))
        facts = _join(facts)
    why = ("%s's %s size could not be determined: %s. So ComfyUI's own default size, %s, is used in its place. It is "
           "the size ComfyUI's Empty Latent Image box starts with." % (model_label, DEFAULT_WORDS, facts, _size(w, h)))
    left = [x for x in words if not x["kept"]]
    return {"label": model_label, "default": "%dx%d" % (w, h), "substitute": True,
            "sizes": [{"w": w, "h": h, "default": True, "where": [why] + _left_out_sentences(left, "The maker wrote")}],
            "counted": {"maker_pictures_read": len(maker_items), "maker_pictures_traced": 0,
                        "people_pictures_read": len(people_items), "people_pictures_traced": 0}}


# ----------------------------------------------------------------------------- 8b's two buttons
def label_of(rec, stem):
    """The model's name as the sentences use it: the record's "label", else read from the default's reason
    sentence (files saved before 2026-11-08's templates), else the file name."""
    if rec.get("label"):
        return rec["label"]
    for s in rec.get("sizes") or []:
        if s.get("default") and s.get("where"):
            m = re.match(r"(?:This is )?(.+?)'s default/preferred/commonly used size", s["where"][0])
            if m and not s["where"][0].startswith("This size was"):
                return m.group(1)
    return re.sub(r"\.safetensors$", "", stem, flags=re.I)


def _find(rec, w, h):
    return next((s for s in rec.get("sizes") or [] if s.get("w") == w and s.get("h") == h), None)


def user_default(rec, stem, w, h, day):
    """"Make this size the default" (user, 2026-11-08, Q132): w x h becomes the default; it is added first when it is
    not in the menu yet. The old default keeps its reason, quoted, as history. Returns (rec, None) or (rec, why not)."""
    rec = json.loads(json.dumps(rec))
    label = label_of(rec, stem)
    sizes = rec.setdefault("sizes", [])
    target, old = _find(rec, w, h), next((s for s in sizes if s.get("default")), None)
    if target is not None and target is old:
        if not rec.get("substitute"):
            return rec, "%s is already %s's %s size" % (_size(w, h), label, DEFAULT_WORDS)
        # ComfyUI's own default was only standing in: pressing the button makes it your own choice
        reason = target["where"][0] if target.get("where") else ""
        target["where"][:1] = [
            "This is %s's %s size because you made it the default on %s with the \"Make this size the default\" "
            "button." % (label, DEFAULT_WORDS, day),
            "Before that, ComfyUI's own default stood in here. The reason it stood in: \"%s\"" % reason]
        rec["label"] = label
        rec.pop("substitute", None)
        return rec, None
    if target is None:
        target = {"w": w, "h": h, "default": False,
                  "where": ["You added this size yourself on %s; Add model did not find it." % day]}
        sizes.append(target)
    if old is not None:
        old["default"] = False
        reason = old["where"][0] if old.get("where") else ""
        hist = ("This size was the %s size until %s, when you made %s the default instead." % (DEFAULT_WORDS, day, _size(w, h))
                + (" The reason it had been the default: \"%s\"" % reason if reason else ""))
        if old.get("where"):
            old["where"][0] = hist
        else:
            old["where"] = [hist]
    target["default"] = True
    target["where"].insert(0, "This is %s's %s size because you made it the default on %s with the \"Make this size "
                              "the default\" button." % (label, DEFAULT_WORDS, day))
    sizes.remove(target)
    sizes.insert(0, target)
    rec["default"] = "%dx%d" % (w, h)
    rec["label"] = label
    rec.pop("substitute", None)
    return rec, None


def user_add(rec, stem, w, h, day):
    """"Add this size to the menu" (user, 2026-11-08, Q132): w x h becomes a new choice right under the default.
    Returns (rec, None) or (rec, why not)."""
    rec = json.loads(json.dumps(rec))
    label = label_of(rec, stem)
    if _find(rec, w, h) is not None:
        return rec, "%s is already in %s's menu" % (_size(w, h), label)
    sizes = rec.setdefault("sizes", [])
    at = 1 if sizes and sizes[0].get("default") else 0
    sizes.insert(at, {"w": w, "h": h, "default": False,
                      "where": ["You added this size to the menu on %s with the \"Add this size to the menu\" button." % day]})
    rec["label"] = label
    rec.pop("substitute", None)
    return rec, None
