# =============================================================================
# FREEDOM SYSTEM - the keyword boxes' word lists for a model (user, 2026-11-10, Q147 = 1; rules Q146)
#
# STEP 7c (actions and poses) and 7d (camera, framing, lighting, scene) show the words the loaded model learned, with
# how many training pictures used each - the DEVELOPER's own list (CLAUDE.md STEP 7, 2026-10-08). Add model fills them:
#   1. a word list with counts that the maker links from the model's own Civitai text or its linked documents
#      (a gist, a rentry page or a raw .csv / .txt file of "word,count" lines);
#   2. else, for a merge, a list linked from a parent model's Civitai page the maker links (as Big Lust uses bigASP 2's);
#   3. else, for a Pony or Illustrious model, Danbooru's own tag counts (marked as Danbooru picture counts, not training
#      counts; "danbooru should be specific to the models that use it. make it clear that they are danbooru."), read
#      from the copy of Danbooru's tag list published on GitHub (see DANBOORU_COPY - the website blocks automatic reading);
#   4. else a plain line saying no list was found.
# The words are sorted by the groups first used on 2026-10-08 (logs/face_test_2026-10-06/biglust_keywords_2026-10-08/),
# split as the user chose on 2026-11-10 (Q141 = 2, all models): 7c = poses and positions, then expressions and body;
# 7d = camera and framing, and light. Three answers per look-up (Q91 = 1): found, not there, FAILED - a failed look-up
# saves nothing, so it is tried again. Nothing already saved for a model is ever overwritten.
# =============================================================================
import csv
import io
import json
import os
import re
import urllib.parse

POSE_GROUPS = [
    ("Cowgirl / she is on top, facing him", [r"(?<!reverse )cowgirl", r"girl on top", r"woman on top", r"on top of (?:him|the man|a man)", r"straddl\w*", r"riding (?:him|the man|a man|his|a cock|cock|penis|dick)", r"rides? (?:him|the man|a man)", r"the man is lying on his back", r"lying on his back", r"sitting on (?:his|the man's|a man's) (?:lap|cock|penis|dick|crotch)", r"bouncing"]),
    ("Reverse cowgirl / on top, facing away", [r"reverse cowgirl", r"reverse upright", r"riding (?:him|the man) facing away", r"reverse upright straddle", r"facing away from (?:him|the man)"]),
    ("Missionary / she lies on her back", [r"missionary", r"on her back", r"lying on (?:her )?back", r"on back", r"legs spread", r"spread legs", r"legs apart", r"m legs", r"legs up", r"legs in the air", r"leg lift", r"legs over (?:his )?shoulders?", r"mating press", r"on top of her", r"between her legs", r"knees up", r"knees to chest", r"leg hold", r"holding (?:her|own) legs"]),
    ("Doggystyle / from behind, on all fours", [r"doggy ?style", r"from behind", r"all fours", r"on (?:her )?hands and knees", r"bent over", r"bending over", r"bent forward", r"ass up", r"top-down bottom-up", r"face down,? ass up", r"behind her"]),
    ("Prone / lying face down", [r"prone(?: bone)?", r"lying on (?:her )?stomach", r"on stomach", r"lying face down", r"face down"]),
    ("Spooning / lying on the side", [r"spooning", r"on (?:her )?side", r"lying on (?:her )?side"]),
    ("Standing sex / against a wall / lifted", [r"standing sex", r"standing split", r"against (?:a |the )?wall", r"against (?:a |the )?window", r"leg up", r"one leg up", r"carrying (?:her|a woman)", r"lifted by", r"suspended congress", r"wall slam", r"standing on one leg"]),
    ("Sitting / on a lap / chair", [r"sitting on (?:his |a |the )?lap", r"\blap\b", r"upright straddle", r"sitting on (?:a |the )?(?:chair|couch|sofa|bed|edge|table|desk|counter|floor)", r"on (?:a |the )?chair", r"sitting\b", r"seated", r"sits\b"]),
    ("Kneeling / squatting", [r"kneel\w*", r"on (?:her )?knees", r"squat\w*", r"crouch\w*", r"seiza", r"wariza", r"spread squat"]),
    ("Oral positions", [r"fellatio", r"blowjob", r"blow job", r"deepthroat", r"irrumatio", r"cunnilingus", r"face ?sitting", r"sitting on (?:his )?face", r"\b69\b", r"sixty-nine", r"licking (?:her|his) (?:pussy|penis|cock)", r"penis in mouth", r"cock in (?:her )?mouth", r"sucking (?:his |a |the )?(?:cock|penis|dick)", r"oral"]),
    ("Lying (general)", [r"lying\b", r"lies on", r"laying", r"reclin\w*", r"on bed", r"on (?:the|a) bed"]),
    ("Standing / leaning (general)", [r"standing\b", r"stands\b", r"leaning\b", r"leans\b", r"contrapposto"]),
    ("Hands / grip during sex", [r"hands on (?:her|his|another's) (?:waist|hips|ass|butt|thighs|shoulders|chest|breasts)", r"grabbing (?:her|his) (?:waist|hips|ass|butt|thighs|breasts|hair)", r"gripping (?:her|his) (?:waist|hips|ass|thighs)", r"holding (?:her|his) (?:waist|hips|ass|thighs|hands|hair)", r"hand on (?:her|his|another's) (?:waist|hip|ass|thigh|chest|breast|head)", r"hair pull\w*", r"pulling (?:her )?hair", r"choking", r"nipple tweak", r"breast grab", r"grabbing (?:own|her own) breasts?", r"squeezing (?:her|own|her own) (?:breast|nipple)\w*"]),
    ("Facing / where she looks", [r"facing (?:the )?(?:viewer|camera|away|each other|him|the man|forward)", r"looking back", r"looking over (?:her )?shoulder", r"looking at (?:the )?(?:viewer|camera)", r"looking up", r"looking down", r"looking away", r"head back", r"head tilt\w*", r"turned away", r"from side", r"profile", r"back view", r"from back"]),
    ("Camera angle on the pose", [r"from above", r"from below", r"pov", r"point of view", r"first-person", r"overhead", r"high angle", r"low angle", r"bird'?s.eye", r"worm'?s.eye", r"top-down view", r"side view", r"rear view", r"dutch angle"]),
    ("Penetration / sex (general)", [r"\bsex\b", r"vaginal", r"\banal\b", r"penetrat\w*", r"intercourse", r"having sex", r"penis in (?:her )?(?:vagina|pussy)", r"cock in (?:her )?(?:pussy|vagina)", r"thrust\w*", r"hetero"]),
]
TOP = 60
# the most-used words of each other kind; 7c gets expressions and body, 7d camera and framing, and light (Q141 = 2)
OTHER_KINDS = [
    ("Expressions / face", "7c", [r"smil\w*", r"open mouth", r"closed eyes", r"eyes closed", r"half-closed eyes", r"rolling eyes", r"ahegao", r"tongue\w*", r"orgasm\w*", r"moan\w*", r"blush\w*", r"surprised", r"pleasure", r"expression\w*", r"parted lips", r"biting (?:her )?lip", r"lip bite", r"o-face", r"crying", r"tears", r"frown\w*", r"seductive", r"aroused", r"ecstasy", r"saliva", r"drool\w*", r"teeth", r"grin\w*"]),
    ("Body", "7c", [r"breasts?", r"nipples?", r"areola\w*", r"ass\b", r"butt\w*", r"thighs?", r"hips?", r"waist", r"navel", r"stomach", r"abs\b", r"skinny", r"slim", r"petite", r"curvy", r"thick", r"chubby", r"fit\b", r"muscular", r"tall", r"short\b", r"body", r"legs?\b", r"feet", r"pussy", r"vagina", r"labia", r"pubic hair", r"completely nude", r"nude", r"naked", r"topless", r"bottomless", r"skin", r"tan\w*", r"pale", r"freckles", r"collarbone", r"cleavage", r"perky", r"sagging", r"large breasts", r"small breasts", r"medium breasts", r"huge breasts"]),
    ("Camera and framing", "7d", [r"close-up", r"closeup", r"close up", r"full body", r"upper body", r"lower body", r"cowboy shot", r"portrait", r"wide shot", r"medium shot", r"from above", r"from below", r"from side", r"from behind", r"pov", r"point of view", r"selfie", r"mirror", r"depth of field", r"bokeh", r"blurry", r"focus", r"out of frame", r"cropped", r"head out of frame", r"lens", r"\d+mm", r"dslr", r"camera", r"angle", r"shot\b", r"view\b", r"photo \(medium\)", r"photograph\w*", r"film grain", r"amateur", r"professional", r"high quality", r"low quality"]),
    ("Light", "7d", [r"light\w*", r"sunlight", r"window", r"shadow\w*", r"backlight\w*", r"dark\w*", r"dim\w*", r"bright\w*", r"glow\w*", r"flash", r"golden hour", r"sunset", r"night", r"indoors", r"outdoors", r"lamp", r"neon", r"candle\w*", r"soft lighting", r"natural light", r"studio"]),
]
_C = lambda ps: [re.compile(r"(?<![a-z])" + p + r"(?![a-z])") for p in ps]
_POSE_C = [(g, _C(ps)) for g, ps in POSE_GROUPS]
_OTHER_C = [(g, box, _C(ps)) for g, box, ps in OTHER_KINDS]


def parse_word_list(text):
    """A list of words with counts, or None when the text is not one. Accepts the maker's CSV forms
    ("tag,count" and "ngram,text,occurances", as bigASP's) and any "word,count" / "word<TAB>count" lines.
    Returns [(kind, word, count)], kind = "tag" or "phrase"."""
    if not text or len(text) < 200:
        return None
    lines = [l for l in text.splitlines() if l.strip()]
    rows = list(csv.reader(io.StringIO("\n".join(lines)), delimiter="\t" if lines[0].count("\t") > lines[0].count(",") else ","))
    head = [h.strip().lower() for h in rows[0]]
    out = []
    if "text" in head and ("occurances" in head or "occurrences" in head or "count" in head):
        ti = head.index("text")
        ci = head.index("occurances") if "occurances" in head else head.index("occurrences") if "occurrences" in head else head.index("count")
        for r in rows[1:]:
            if len(r) > max(ti, ci) and r[ci].strip().replace(",", "").isdigit():
                out.append(("phrase", r[ti].strip(), int(r[ci].strip().replace(",", ""))))
    else:
        start = 1 if not (len(rows[0]) >= 2 and rows[0][1].strip().replace(",", "").isdigit()) else 0
        for r in rows[start:]:
            if len(r) >= 2 and r[1].strip().replace(",", "").isdigit() and r[0].strip():
                out.append(("tag", r[0].strip(), int(r[1].strip().replace(",", ""))))
    # a real word list: many rows, nearly every line a word and a whole number
    return out if len(out) >= 100 and len(out) >= 0.8 * (len(rows) - 1) else None


def _rows(items, unit):
    return ["%s | %s %s (%s)" % (t.replace("|", "/"), format(n, ","), unit, k) for k, t, n in items]


def sort_lists(entries, unit="training pictures"):
    """(poses text for 7c, other text for 7d) in the boxes' layout, from [(kind, word, count)]."""
    pose = {g: [] for g, _ in POSE_GROUPS}
    other = {g: [] for g, _, _ in OTHER_KINDS}
    for kind, text, n in entries:
        t = text.lower().replace("_", " ")
        for g, ps in _POSE_C:
            if any(p.search(t) for p in ps):
                pose[g].append((kind, text, n))
        for g, _, ps in _OTHER_C:
            if any(p.search(t) for p in ps):
                other[g].append((kind, text, n))
    c7, d7 = [], ["Most-used %d of each kind" % TOP]
    # most-used first; equal counts: phrases before tags, each in its list's own order (as the 2026-10-08 sort did)
    tie = lambda x: (-x[2], 0 if x[0] == "phrase" else 1)
    for g, items in pose.items():
        items.sort(key=tie)
        c7.append("%s - %d words" % (g, len(items)))
        c7 += _rows(items, unit)
    for g, box, _ in OTHER_KINDS:
        items = sorted(other[g], key=tie)
        lines = ["%s - top %d of %s words" % (g, min(TOP, len(items)), format(len(items), ","))] + _rows(items[:TOP], unit)
        (c7 if box == "7c" else d7).extend(lines)
    return "\n".join(c7), "\n".join(d7)


# --------------------------------------------------------------------------- #
# finding a list
# --------------------------------------------------------------------------- #
LIST_LINK = re.compile(r'(https?://(?:gist\.github\.com/[\w-]+/[0-9a-f]+|gist\.githubusercontent\.com/[^\s"<>]+|'
                       r'rentry\.(?:org|co)/[\w-]+|raw\.githubusercontent\.com/[^\s"<>]+\.(?:csv|txt|tsv)|'
                       r'huggingface\.co/[^\s"<>]+/(?:raw|resolve)/[^\s"<>]+\.(?:csv|txt|tsv)))', re.I)
CIVITAI_MODEL = re.compile(r'https?://civitai\.(?:com|red)/models/(\d+)', re.I)


def list_links(*texts):
    seen, out = set(), []
    for t in texts:
        for m in LIST_LINK.finditer(t or ""):
            u = m.group(1).rstrip(").,;")
            if u not in seen:
                seen.add(u); out.append(u)
    return out


def fetch_lists(url, get_text, get_json):
    """[(entries, source)] for every word list behind one link; [] when it holds none. Raises on a FAILED look-up."""
    m = re.match(r"https?://gist\.github\.com/[\w-]+/([0-9a-f]+)", url, re.I)
    if m:
        g = get_json("https://api.github.com/gists/" + m.group(1))
        found = []
        for name, f in (g.get("files") or {}).items():
            body = f.get("content") if not f.get("truncated") else get_text(f.get("raw_url"))
            e = parse_word_list(body)
            if e:
                found.append((e, "%s (%s)" % (url.replace("https://", ""), name)))
        return found
    m = re.match(r"https?://(rentry\.(?:org|co)/[\w-]+)", url, re.I)
    raw = ("https://%s/raw" % m.group(1)) if m else url
    e = parse_word_list(get_text(raw))
    return [(e, url.replace("https://", ""))] if e else []


def find_developer_lists(texts, get_text, get_json, say):
    """The maker's own lists, from links in the maker's text and its linked documents."""
    found = []
    for u in list_links(*texts):
        try:
            got = fetch_lists(u, get_text, get_json)
        except Exception as e:
            raise LookupError("the word list at %s could not be read (%s)" % (u, e))
        say("Keyword boxes: %s %s" % (u, "holds a word list with counts" if got else "is not a word list with counts"))
        found += got
    return found


def find_parent_lists(own_model_id, texts, get_json, get_text, say):
    """A merge's parent lists: Civitai model pages the maker links (not this model's own page), each read once."""
    ids = []
    for t in texts:
        for m in CIVITAI_MODEL.finditer(t or ""):
            if m.group(1) != str(own_model_id) and m.group(1) not in ids:
                ids.append(m.group(1))
    for mid in ids[:6]:
        try:
            m = get_json("https://civitai.com/api/v1/models/%s" % mid)
        except Exception as e:
            raise LookupError("the linked Civitai model %s could not be read (%s)" % (mid, e))
        texts2 = [m.get("description") or ""] + [v.get("description") or "" for v in (m.get("modelVersions") or [])[:3]]
        got = find_developer_lists(texts2, get_text, get_json, say)
        if got:
            return got, m.get("name") or mid
    return [], None


# Danbooru's website answers automatic requests with a Cloudflare "Just a moment..." check (error 403, seen 2026-11-10),
# which is not to be got around. The user (2026-11-10): "danbooru website is old, find another way to read the website".
# So Danbooru's tag list is read from the copy the a1111-sd-webui-tagcomplete project publishes on GitHub: every Danbooru
# tag with its Danbooru picture count, "as of 2024-12-22" (its commit of 2025-01-03). Columns: tag, category, count,
# aliases; category 0 = general tags (the others are artists, series, characters and meta tags - left out).
DANBOORU_COPY = "https://raw.githubusercontent.com/DominikDoom/a1111-sd-webui-tagcomplete/main/tags/danbooru.csv"
DANBOORU_COPY_SHOWN = ("Danbooru's tag list as of 2024-12-22, as published by the a1111-sd-webui-tagcomplete project "
                       "(github.com/DominikDoom/a1111-sd-webui-tagcomplete, tags/danbooru.csv)")


def danbooru_counts(get_text, say):
    """Danbooru's own picture counts for its general tags, from the published copy above. Raises LookupError when the
    copy cannot be read (a FAILED look-up: nothing is saved and it is tried again)."""
    try:
        body = get_text(DANBOORU_COPY)
    except Exception as e:
        raise LookupError("Danbooru's tag list could not be read from %s (%s)" % (DANBOORU_COPY, e))
    entries = []
    for r in csv.reader(io.StringIO(body)):
        if len(r) >= 3 and r[1].strip() == "0" and r[2].strip().isdigit() and int(r[2]) > 0:
            entries.append(("tag", r[0].strip(), int(r[2])))
    if len(entries) < 1000:
        raise LookupError("Danbooru's tag list at %s held only %d general tags - not read as a list" % (DANBOORU_COPY, len(entries)))
    say("Keyword boxes: Danbooru's tag list (copy of 2024-12-22) - %d general tags" % len(entries))
    return entries


def keyword_step(store, stem, shown_name, civ, texts, family, get_json, get_text, say):
    """Fill <store>/<stem>.json for one model. Returns one line for Add model's report."""
    p = os.path.join(store, stem + ".json")
    if os.path.exists(p):
        return "7c/7d keyword lists: kept the existing file (nothing overwritten)"
    try:
        lists, src = find_developer_lists(texts, get_text, get_json, say), "its developer"
        if not lists and civ.get("found"):
            lists, parent = find_parent_lists(civ.get("model_id"), texts, get_json, get_text, say)
            src = ("its parent %s's developer" % parent) if lists else src
        unit, note = "training pictures", ""
        if not lists and family in ("pony", "illustrious"):
            lists = [(danbooru_counts(get_text, say), DANBOORU_COPY_SHOWN)]
            unit, src = "Danbooru pictures", "Danbooru"
            note = (" These are DANBOORU's own picture counts (how many pictures on the Danbooru site carry each tag), "
                    "not training counts: %s's family learned from Danbooru tags, so the tags with more pictures are "
                    "usually the ones it knows best." % shown_name)
    except LookupError as e:
        return "7c/7d keyword lists: FAILED - %s. Nothing was saved; it is tried again the next time." % e
    if lists:
        entries = [x for e, _ in lists for x in e]
        c7, d7 = sort_lists(entries, unit)
        sources = ("Words with counts from %s: %s. The number is how many %s used each word. Grouped by matching words; "
                   "one word can sit in more than one group.%s" % (src, "; ".join(s for _, s in lists), unit, note))
        line = "7c/7d keyword lists: %d words from %s" % (len(entries), src)
    else:
        none = ("None found. The people who made %s publish no list of the words it learned with how often each was "
                "used, and none of the pages they link has one." % shown_name)
        c7, d7, sources, line = none, none, none, "7c/7d keyword lists: none found - the boxes say so"
    os.makedirs(store, exist_ok=True)
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump({"checkpoint": stem, "poses": c7, "other": d7, "sources": sources}, f, indent=2, ensure_ascii=False)
    os.replace(tmp, p)
    return line
