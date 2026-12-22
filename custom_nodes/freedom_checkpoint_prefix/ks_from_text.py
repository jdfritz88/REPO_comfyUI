# =============================================================================
# FREEDOM SYSTEM - the Make-the-picture preset (STEP 9b) from the maker's own words
# (user, 2026-10-04, for models brought in with the "Add model" button):
#   - a range or a list of numbers ("3-6 steps", "30+", "CFG 2.0 or 3.0"): the FIRST number
#   - a choice of named methods ("DPM++ 2M SDE or DPM++ 3M SDE"): the FIRST one named
#   - nothing said: the old 9b setting (Euler a, normal, 30 steps, CFG 5 - user's answer 3, 2026-10-03)
#   - the hints spell out the maker's whole range in plain words.
# Only the maker's text is read here (Civitai version page first, then the model page, then the
# Hugging Face card and linked documentation). Lines about hires fix, upscaling, refiners, face
# fixers, inpainting or training are skipped - they are about a second pass, not this box.
# No ComfyUI imports, so it can be tested on saved pages.
# =============================================================================
import re

OLD_9B = {"sampler_name": "euler_ancestral", "scheduler": "normal", "steps": 30, "cfg": 5.0}

SKIP = re.compile(r"(?i)hi-?res|highres|upscal|refiner|adetailer|detailer|inpaint|\btrain|second pass|2nd pass|img2img")

# A1111 / Civitai names -> ComfyUI names, longest first so "DPM++ 2M SDE" is not read as "DPM++ 2M"
SAMPLERS = [
    (r"dpm\+\+\s*2m\s*sde\s*heun|dpmpp_2m_sde_heun(?:_gpu)?", "dpmpp_2m_sde_heun"),
    (r"dpm\+\+\s*2m\s*sde|dpmpp_2m_sde(?:_gpu)?", "dpmpp_2m_sde"),
    (r"dpm\+\+\s*3m\s*sde|dpmpp_3m_sde(?:_gpu)?", "dpmpp_3m_sde"),
    (r"dpm\+\+\s*2s\s*a(?:ncestral)?\b|dpmpp_2s_ancestral", "dpmpp_2s_ancestral"),
    (r"dpm\+\+\s*2m\b|dpmpp_2m\b", "dpmpp_2m"),
    (r"dpm\+\+\s*sde|dpmpp_sde(?:_gpu)?", "dpmpp_sde"),
    (r"euler\s*a\b|euler\s*ancestral|euler_ancestral", "euler_ancestral"),
    (r"\beuler\b", "euler"),
    (r"\blcm\b", "lcm"),
    (r"\bddim\b", "ddim"),
    (r"\buni_?pc\b", "uni_pc"),
    (r"\bdpm2\s*a\b|dpm_2_ancestral", "dpm_2_ancestral"),
    (r"\bdpm2\b|\bdpm_2\b", "dpm_2"),
    (r"\bheun\b", "heun"),
    (r"\blms\b", "lms"),
]
SCHEDULERS = [(r"karras|kerras", "karras"), (r"exponential", "exponential"), (r"sgm[ _]?uniform", "sgm_uniform"),
              (r"\bsimple\b", "simple"), (r"\bbeta\b", "beta"), (r"\bnormal\b", "normal")]
NUM = r"\d+(?:\.\d+)?"


def _num(x):
    v = float(x)
    return int(v) if v.is_integer() else v


def _find_steps(line):
    """(first number, the maker's words, what the maker allows) or None. Allowed is
    {"lo", "hi"} for a range ("3-6"; "30+" has no "hi") or a single value (lo == hi)."""
    pats = [
        (r"steps?\s*[:=]\s*(%s)\s*(?:-|–|to)\s*(%s)" % (NUM, NUM), "range"),
        (r"(%s)\s*(?:-|–|to)\s*(%s)\s*(?:sampling\s*)?steps" % (NUM, NUM), "range"),
        (r"steps?\s*[:=]\s*(%s)\s*\+" % NUM, "plus"),
        (r"(%s)\s*\+\s*(?:sampling\s*)?steps" % NUM, "plus"),
        (r"steps?\s*[:=]\s*(%s)" % NUM, "one"),
        (r"(%s)\s*(?:sampling\s*)?steps" % NUM, "one"),
    ]
    for p, kind in pats:
        m = re.search(p, line, re.I)
        if m:
            lo = _num(m.group(1))
            hi = _num(m.group(2)) if kind == "range" else (None if kind == "plus" else lo)
            return lo, m.group(0).strip(), {"lo": lo, "hi": hi}
    return None


def _find_cfg(line):
    """(first number, the maker's words, what the maker allows): a range ("1-2") as {"lo", "hi"},
    a choice ("2.0 or 3.0") as {"list"}, one value as lo == hi."""
    m = re.search(r"cfg(?:\s*scale)?\s*(?:[:=]|of|at)?\s*(%s)((?:\s*(?:-|–|to|or|/|,)\s*%s)*)" % (NUM, NUM), line, re.I)
    if m:
        first, rest = _num(m.group(1)), m.group(2) or ""
        more = [_num(x) for x in re.findall(NUM, rest)]
        if len(more) == 1 and re.search(r"-|–|\bto\b", rest):
            allowed = {"lo": first, "hi": more[0]}
        elif more:
            allowed = {"list": [first] + more}
        else:
            allowed = {"lo": first, "hi": first}
        return first, m.group(0).strip(), allowed
    m = re.search(r"(%s)\s*(?:-|–|to)\s*(%s)\s*cfg" % (NUM, NUM), line, re.I)
    if m:
        return _num(m.group(1)), m.group(0).strip(), {"lo": _num(m.group(1)), "hi": _num(m.group(2))}
    return None


def _find_samplers(line):
    """Every method named in the line, in the order written: [(sampler, scheduler or None, words)]."""
    hits = []
    for pat, name in SAMPLERS:
        for m in re.finditer(pat, line, re.I):
            if any(m.start() < e and s < m.end() for s, e, *_ in hits):
                continue                                    # part of a longer name already found
            end, sch = m.end(), None
            for p, v in SCHEDULERS:                         # "DPM++ SDE Karras": the schedule written right after
                t = re.match(r"\s*(?:%s)" % p, line[m.end():], re.I)
                if t:
                    end, sch = m.end() + t.end(), v
                    break
            hits.append((m.start(), end, name, sch))
    hits.sort()
    return [(name, sch, line[a:b].strip()) for a, b, name, sch in hits]


_WARN_SENT = re.compile(r"\b(never|avoid|don'?t|do not|garbage|broken|NOT)\b")


def _find_schedule_line(line):
    """Every schedule a "Schedule: Karras or Exponential" line names, in the order written. A schedule named
    only in a warning sentence ("Normal schedule will cause garbage outputs") is NOT a choice - it is the one
    to avoid (found 2026-10-04: bigASP's Normal was listed as a choice)."""
    if not re.search(r"(?i)schedul", line):
        return []
    hits = []
    for sent in re.split(r"(?<=[.!?])\s+", line):
        if _WARN_SENT.search(sent):
            continue
        for p, v in SCHEDULERS:
            m = re.search(p, sent, re.I)
            if m and v not in [h[1] for h in hits]:
                hits.append((line.find(sent) + m.start(), v))
    return [v for _, v in sorted(hits)]


def avoided_schedules(line):
    """Schedules a warning sentence in the line says to stay away from."""
    out = []
    for sent in re.split(r"(?<=[.!?])\s+", line or ""):
        if _WARN_SENT.search(sent):
            out += [v for p, v in SCHEDULERS if re.search(p, sent, re.I) and v not in out]
    return out


# Fast versions of a model (Turbo, Lightning, ...) need very different settings, and one maker page often
# lists them all ("Use Turbo models with ... 4-10 steps", "Use Lightning models with ... 4-6 steps").
# A line naming a kind this version is not is skipped; lines naming this version's kind are read first.
VARIANTS = ("turbo", "lightning", "hyper", "lcm", "dmd", "flash")


def _variants(text):
    return {v for v in VARIANTS if re.search(r"(?i)(?<![a-z])" + v, text or "")}


def read_settings(sources, version_text=""):
    """sources: [(lines, source label)] in order of trust; version_text: this version's name and file name.
    Returns {"values", "found", "choices"} where found[k] is (the maker's line, source, the words used)
    or None when the maker said nothing about it."""
    found = {"steps": None, "cfg": None, "sampler_name": None, "scheduler": None}
    choices = []
    sched_choices = []
    mine = _variants(version_text)
    ordered = []
    for lines, src in sources:
        for line in lines:
            if SKIP.search(line) or (_variants(line) - mine):
                continue
            ordered.append((line, src))
    if mine:                                                # this version's own lines first
        ordered = [x for x in ordered if _variants(x[0])] + [x for x in ordered if not _variants(x[0])]
    for line, src in ordered:
        if found["steps"] is None and re.search(r"(?i)step", line):
            r = _find_steps(line)
            if r:
                found["steps"] = (line, src, r)
        if found["cfg"] is None and re.search(r"(?i)cfg", line):
            r = _find_cfg(line)
            if r:
                found["cfg"] = (line, src, r)
        if found["sampler_name"] is None and re.search(r"(?i)sampl|method|dpm|euler|use .* with", line):
            s = _find_samplers(line)
            if s:
                found["sampler_name"] = (line, src, s[0])
                choices = s
                if s[0][1]:
                    found["scheduler"] = (line, src, (s[0][1], s[0][2]))
        if found["scheduler"] is None and found["sampler_name"] is not None:
            v = _find_schedule_line(line)
            if v:
                found["scheduler"] = (line, src, (v[0], line))
                sched_choices = v
    values = dict(OLD_9B)
    if found["steps"]:
        values["steps"] = int(found["steps"][2][0])
    if found["cfg"]:
        values["cfg"] = float(found["cfg"][2][0])
    if found["sampler_name"]:
        values["sampler_name"] = found["sampler_name"][2][0]
    if found["scheduler"]:
        values["scheduler"] = found["scheduler"][2][0]
    return {"values": values, "found": found, "choices": choices, "sched_choices": sched_choices, "picked": {}}


# --------------------------------------------------------------------------- #
# Other people's pictures (user, 2026-10-04, answer 1): when the maker gives a range or a choice,
# count the settings in other people's pictures of this exact model version on Civitai
# (api/v1/images?modelVersionId=..&withMeta=true - the settings come only with withMeta=true)
# and use the most-used value INSIDE the maker's range. Nothing counted -> the first number /
# first one named stays, and the hints say so.
# A picture made in A1111 that names no schedule used A1111's own default for its sampler
# (A1111 modules/sd_samplers_kdiffusion.py, samplers_k_diffusion) - counted as that schedule.
# --------------------------------------------------------------------------- #
A1111_DEFAULT = {"dpmpp_2m": "karras", "dpmpp_sde": "karras", "dpmpp_2m_sde": "exponential",
                 "dpmpp_2m_sde_heun": "exponential", "dpmpp_2s_ancestral": "karras", "dpmpp_3m_sde": "exponential",
                 "euler_ancestral": "normal", "euler": "normal", "lms": "normal", "heun": "normal",
                 "dpm_2": "karras", "dpm_2_ancestral": "karras"}


def normalize_meta(meta):
    """A picture's settings -> (sampler, scheduler, steps, cfg) in ComfyUI's names; None for unknown."""
    raw = str(meta.get("sampler") or "").strip()
    s = raw.lower()
    sch = str(meta.get("scheduler") or meta.get("Schedule type") or "").strip().lower().replace(" ", "_")
    for p, v in SCHEDULERS:                                  # "DPM++ SDE Karras" -> sampler + schedule
        m = re.search(r"\s+(?:%s)$" % p, s)
        if m:
            sch = sch or v
            s = s[:m.start()].strip()
            break
    s = re.sub(r"_gpu$", "", s)
    name = next((n for p, n in SAMPLERS if re.fullmatch(r"(?:%s)" % p, s, re.I)), None)
    if sch in ("", "automatic", "auto"):
        a1111 = bool(re.search(r"[A-Z+ ]", raw)) and "_" not in raw
        sch = A1111_DEFAULT.get(name) if (a1111 and name) else None
    else:
        sch = next((v for p, v in SCHEDULERS if re.fullmatch(r"(?:%s)" % p, sch, re.I)), sch)
    def num(x):
        try:
            return _num(x)
        except Exception:
            return None
    return name, sch, num(meta.get("steps")), num(meta.get("cfgScale"))


def _inside(v, allowed):
    if v is None or not allowed:
        return False
    if "list" in allowed:
        return any(abs(float(v) - float(x)) < 1e-6 for x in allowed["list"])
    lo, hi = allowed.get("lo"), allowed.get("hi")
    return float(v) >= float(lo) - 1e-6 and (hi is None or float(v) <= float(hi) + 1e-6)


def _top(counts, order):
    """Most-used; a tie goes to the one the maker named first (or the lowest number)."""
    if not counts:
        return None
    best = max(counts.values())
    tied = [k for k, n in counts.items() if n == best]
    for k in order:
        if k in tied:
            return k
    return sorted(tied)[0]


def apply_community(res, metas, source):
    """Change the preset values to the community's most-used inside the maker's range, where the
    maker gave a range or a choice. Writes what was counted into res["picked"]."""
    rows = [normalize_meta(m) for m in metas if isinstance(m, dict) and (m.get("sampler") or m.get("steps"))]
    res["community"] = {"source": source, "pictures": len(metas), "with_settings": len(rows)}
    f, v = res["found"], res["values"]
    method_steps = None
    if len(res["choices"]) > 1:                              # a choice of methods - decided first
        _pick_method(res, rows)
        # "DPM++ SDE Karras (30+ steps) or DPM++ 2M Karras (50+ steps)": the steps written right after the
        # method that won are that method's own range, and only pictures made with it are counted
        line = f["sampler_name"][0]
        words = [c[2] for c in res["choices"]]
        win_words = next((c[2] for c in res["choices"] if c[0] == v["sampler_name"]), None)
        if win_words and win_words in line:
            a = line.index(win_words)
            later = [line.index(w, a + 1) for w in words if w != win_words and w in line[a + 1:]]
            seg = line[a:min(later)] if later else line[a:a + 60]
            r = _find_steps(seg)
            if r:
                f["steps"] = (line, f["sampler_name"][1], r)
                v["steps"] = int(r[0])
                method_steps = v["sampler_name"]
    for key, idx, cast in (("steps", 2, int), ("cfg", 3, float)):
        if not f[key]:
            continue
        allowed = f[key][2][2]
        if "list" not in allowed and allowed.get("lo") == allowed.get("hi"):
            continue                                         # one value: the maker's own number
        counts = {}
        for r in rows:
            if key == "steps" and method_steps and r[0] != method_steps:
                continue
            if _inside(r[idx], allowed):
                counts[r[idx]] = counts.get(r[idx], 0) + 1
        order = allowed.get("list") or sorted(counts)
        win = _top(counts, order)
        if win is not None:
            v[key] = cast(win)
        res["picked"][key] = {"counts": counts, "winner": win}
    _pick_schedule(res, rows)
    return res


def _pick_method(res, rows):
    f, v = res["found"], res["values"]
    names = [c[0] for c in res["choices"]]
    counts = {}
    for r in rows:
        if r[0] in names:
            counts[r[0]] = counts.get(r[0], 0) + 1
    win = _top(counts, names)
    if win is not None and win != v["sampler_name"]:
        v["sampler_name"] = win
        hit = next(c for c in res["choices"] if c[0] == win)
        if hit[1]:                                       # "DPM++ 2M Karras": its own schedule
            v["scheduler"] = hit[1]
            line, src = f["sampler_name"][0], f["sampler_name"][1]
            f["scheduler"] = (line, src, (hit[1], hit[2]))
        elif not res["sched_choices"]:                   # "Euler a": the maker names no schedule for it
            v["scheduler"] = OLD_9B["scheduler"]
            f["scheduler"] = None
    res["picked"]["sampler_name"] = {"counts": counts, "winner": win}


def _pick_schedule(res, rows):
    v = res["values"]
    if len(res["sched_choices"]) > 1:                        # a choice of schedules
        counts = {}
        for r in rows:
            if r[0] == v["sampler_name"] and r[1] in res["sched_choices"]:
                counts[r[1]] = counts.get(r[1], 0) + 1
        win = _top(counts, res["sched_choices"])
        if win is not None:
            v["scheduler"] = win
        res["picked"]["scheduler"] = {"counts": counts, "winner": win}
    return res


# --------------------------------------------------------------------------- #
# The maker's own example pictures (user, 2026-11-10, Q148 = 1: "add this to the add model process for future
# checkpoint/models"): a setting the maker's WORDS do not name is taken from the settings saved in the maker's own
# example pictures of this version on Civitai - the most-used value. Run after apply_community, so a value the maker
# writes, and the counting of other people's pictures inside a maker's range, are never changed by it. Only when no
# example picture shows the setting does the old 9b setting stay (as Big Lust's and LUSTIFY's presets were made by hand
# on 2026-10-03: Big Lust's 10 example pictures all used 50 steps, CFG 7, DPM++ 2M SDE, sgm_uniform).
# --------------------------------------------------------------------------- #
def apply_maker_pictures(res, metas, source):
    rows = [normalize_meta(m) for m in metas if isinstance(m, dict) and (m.get("sampler") or m.get("steps"))]
    mp = res["maker_pics"] = {"source": source, "pictures": len(metas), "with_settings": len(rows), "keys": {}}
    if not rows:
        return res
    f, v = res["found"], res["values"]

    def take(key, values, cast=lambda x: x):
        counts = {}
        for x in values:
            if x is not None:
                counts[x] = counts.get(x, 0) + 1
        win = _top(counts, [])
        if win is not None:
            v[key] = cast(win)
            mp["keys"][key] = {"counts": counts, "winner": win, "of": sum(counts.values())}

    if not f["sampler_name"]:
        take("sampler_name", [r[0] for r in rows])
    if not f["scheduler"]:
        # only the schedule of the pictures made with the method in use: a schedule belongs with its method (a first
        # version also counted the other methods' pictures, and gave CyberRealistic Pony's Euler a the Karras of its
        # maker's DPM++ pictures, 2026-11-10). None made with that method -> the old setting stays.
        take("scheduler", [r[1] for r in rows if r[0] == v["sampler_name"] and r[1]])
    for key, idx, cast in (("steps", 2, int), ("cfg", 3, float)):
        if not f[key]:
            take(key, [r[idx] for r in rows], cast)
    return res


def _maker_pics_text(res, key, model, val):
    """The 9b row's words for a value taken from the maker's example pictures (Q148), or None."""
    mp = res.get("maker_pics") or {}
    k = (mp.get("keys") or {}).get(key)
    if not k:
        return None
    name = {"steps": "steps", "cfg": "CFG", "sampler_name": "method", "scheduler": "schedule"}[key]
    n, of = k["counts"][k["winner"]], k["of"]
    used = ("all %d of them used %s" % (of, val)) if n == of else (
        "%d of %d used %s (the counts: %s)" % (n, of, val, ", ".join("%s in %d" % (x, c) for x, c in
                                                                  sorted(k["counts"].items(), key=lambda kv: -kv[1]))))
    return ("The people who made %s give no %s on their pages, but they posted example pictures of this version that "
            "show their settings, and %s. So the preset uses %s. %s You don't need to do anything: picking %s in STEP "
            "1c puts %s into STEP 9b for you. If you change it by hand, the makers give no range to stay inside. "
            "(Source: %s)" % (model, name, used, val, WHAT[key], model, val, mp.get("source", "")))


def _cut(t, n=220):
    return t if len(t) <= n else t[:n - 3] + "..."




# --------------------------------------------------------------------------- #
# The rows Add model writes for the hints and STEP 9b (user, 2026-10-04): each row says WHO said it
# ("the people who made <model>"), marks a WARNING as a warning, says WHY the setting matters, and
# says WHAT TO DO ("If you change it by hand, then ..."). Elementary school language for adults.
# --------------------------------------------------------------------------- #
WHAT = {
    "steps": "Steps are how many rounds of clean-up the picture gets while it forms. More rounds take longer "
             "and can add detail. Too few leave the picture rough or blurry.",
    "cfg": "CFG is how strictly the picture follows your words. Too low and the picture drifts away from what "
           "you wrote. Too high and colors look harsh and burnt.",
    "sampler_name": "The method (called the sampler) is the way the picture is cleaned up out of random noise. "
                    "Models are made and tested with certain methods; other methods can give odd or worse pictures.",
    "scheduler": "The schedule is how big each clean-up step is while the picture forms. A schedule that doesn't "
                 "suit the model can leave pictures blotchy or broken.",
}
TITLE = {"steps": "Steps", "cfg": "CFG", "sampler_name": "Method", "scheduler": "Schedule"}
# real warning language only (2026-10-04: "not only" and "If you don't" were marked WARNING by mistake)
WARN = re.compile(r"(?i)\bwarning\b|\bnever\b|^\W*avoid\b|garbage|will cause|do not use|don'?t use|\bonly with\b")


def _warning(line):
    """The maker's own sentence that warns, if the line has one."""
    for s in re.split(r"(?<=[.!?])\s+", line or ""):
        if WARN.search(s):
            return s.strip()
    return None


def _allowed_text(key, allowed, choices):
    if key in ("sampler_name", "scheduler"):
        return ("pick one of: " + ", ".join(choices)) if len(choices) > 1 else ""
    if not allowed:
        return ""
    if "list" in allowed:
        return "use " + " or ".join(str(x) for x in allowed["list"])
    lo, hi = allowed.get("lo"), allowed.get("hi")
    if hi is None:
        return "use %s or more" % lo
    if lo != hi:
        return "stay between %s and %s" % (lo, hi)
    return ""


def _counts_text(res, key, model):
    p = res.get("picked", {}).get(key)
    if p is None:
        return ""
    if p["winner"] is None:
        return (" None of the pictures other people made with %s and shared on Civitai used a value the makers name, "
                "so the preset uses the first one they name." % model)
    parts = ["%s in %d" % (k, n) for k, n in sorted(p["counts"].items(), key=lambda kv: -kv[1])]
    return (" Of the pictures other people made with %s and shared on Civitai, the counts were: %s. The preset uses "
            "the most used." % (model, ", ".join(parts)))


def plain_rows(res, model="this model"):
    """Hint rows for the four STEP 9b settings, in the style the user asked for (see above)."""
    v, f = res["values"], res["found"]
    rows = []
    for key in ("steps", "cfg", "sampler_name", "scheduler"):
        val = v[key]
        found = f[key]
        nothing = "You don't need to do anything: picking %s in STEP 1c puts %s into STEP 9b for you." % (model, val)
        if found:
            line, src = found[0], found[1]
            if key == "sampler_name":
                words = " / ".join(w for _, _, w in res["choices"])
                allowed = None
                choice_names = [w for _, _, w in res["choices"]]
            elif key == "scheduler":
                words = _cut(found[2][1], 120)
                allowed = None
                choice_names = res.get("sched_choices") or []
            else:
                words = found[2][1]
                allowed = found[2][2]
                choice_names = []
            warn = _warning(line)
            label = "%s: %s" % (TITLE[key], val) + (" - WARNING" if warn else "")
            text = ("Warning from the people who made %s: \"%s\" " % (model, _cut(warn, 200)) if warn else "")
            if warn and warn in words:                         # say the warning once, not twice
                words = words.replace(warn, "").strip()
            words = words.rstrip(". ")                         # the sentence's own full stop comes after the quote
            text += "The people who made %s say \"%s\".%s %s %s" % (model, words, _counts_text(res, key, model),
                                                                    WHAT[key], nothing)
            todo = _allowed_text(key, allowed, choice_names)
            if todo:
                text += " If you change it by hand, %s." % todo
            if key == "scheduler":
                never = [s for s in avoided_schedules(line) if s not in choice_names]
                if never:
                    text += " Never pick %s with %s." % (" or ".join(never), model)
            text += " (Source: %s)" % src
        elif _maker_pics_text(res, key, model, val):           # Q148: from the maker's own example pictures
            label = "%s: %s" % (TITLE[key], val)
            text = _maker_pics_text(res, key, model, val)
        else:
            label = "%s: %s" % (TITLE[key], val)
            text = ("The people who made %s give no %s, so the preset uses %s, the setting this box had before "
                    "presets existed. %s %s If you change it by hand, the makers give no range to stay inside."
                    % (model, TITLE[key].lower() if key != "sampler_name" else "method", val, WHAT[key], nothing))
        if key == "cfg" and abs(float(val) - 1.0) < 1e-6:     # comfy/samplers.py sampling_function, cond_scale 1.0
            label += "" if label.endswith("WARNING") else " - WARNING"
            text += (" Warning: at CFG 1, ComfyUI ignores your don't-want words completely (ComfyUI's own code, "
                     "comfy/samplers.py). If your don't-want words matter, then raise CFG a little.")
        rows.append("%s | %s" % (label, text))
    com = res.get("community")
    if com is not None and com.get("error"):
        rows.append("Other people's pictures | Could not be read from Civitai (%s). So for ranges the preset uses the "
                    "first number the makers give, and for choices the first one they name." % com["error"])
    rows.append("Where these settings go | When you pick %s in STEP 1c, the steps, CFG, method and schedule above are "
                "put into STEP 9b (the box that makes the picture) for you. You can still change them there by hand. "
                "The bottom of STEP 9b shows the same reasons." % model)
    return rows
