# =============================================================================
# FREEDOM SYSTEM - STEP 1c "Add model" (user, 2026-10-03, answer 1 = copy the makers' facts with sources)
#
# The button under 1c (web/checkpoint_picker.js) starts one job here. The APP does it all, not Claude:
#   1. a Windows file box (tkinter, on this PC) - you pick a .safetensors file
#   2. check it is a complete SDXL-family checkpoint, read from the part list at the start of the file:
#      painter label_emb 1280 x 2816 (ComfyUI's SDXL adm_in_channels, comfy/supported_models.py), both SDXL
#      word readers (768 and 1280 wide) and a built-in picture decoder - anything else is refused, unmoved
#   3. move it into the checkpoint folder 1c lists (never over an existing file)
#   4. its SHA256 fingerprint -> Civitai's exact version (api/v1/model-versions/by-hash) and the model page;
#      Hugging Face: repos found by name are used ONLY when one of their files has the same fingerprint
#   5. write, for the new model only, each with its sources:
#        1c description   user/default/checkpoint_description/<model>.json
#        7c/7d/7e/7f hints user/default/checkpoint_hints/<model>.json  (+ "actions" since 2026-11-09: the STEP 7g
#                         Actions and poses chart, user Q142 = 4 - the makers' sentences about poses and actions)
#        7c start words   user/default/checkpoint_prefix/<model>.json   - only when the maker gives score tags
#        8b don't-want    user/default/checkpoint_negative/<model>.json - only when the maker gives one;
#                         the people-and-camera words from 8b go first (user, 2026-10-02 Q1 = 1)
#        7f don't-want    the same text as a preset on the STEP 7f shelf, rf_<family>_family_general_NN
#                         (user, 2026-10-03, answer 2: both). Before writing, a word or phrase that
#                         is the same as, or nearly the same as, one of the maker's is dropped from
#                         our people-and-camera words - the old one loses, the maker's stays.
#      Nothing already saved for a model is ever overwritten.
#   4b. the developer's own documentation, double-checked (user, 2026-10-03): every link in the maker's
#      Civitai text that points to documentation (Hugging Face repo, GitHub repo, gist, Civitai article,
#      rentry) is read too, and its facts are added with that page as the source. Each page read, or not
#      readable, is listed in the steps. A Hugging Face model card's settings block at the top (between
#      the --- lines) is left out - it is file settings, not advice.
#   5b. the Make-the-picture preset (STEP 9b, user 2026-10-04, ks_from_text.py): steps / CFG / method /
#      schedule read from the maker's own words - the FIRST number of a range ("4-6" -> 4), the FIRST
#      method named, the old 9b setting for anything not said - saved as
#      user/default/portrait_presets/ksampler/<model>.json, with the reasons in plain words in
#      user/default/checkpoint_settings/<model>.json (9b's MAKER'S SETTINGS) and in the 7d hints.
#   5c. STEP 8b's picture sizes (user, 2026-11-08, Q127 = 1, canvas_sizes.py): every size found in the maker's
#      words (the same pages as 5b), in the maker's own example pictures and in other people's pictures of this
#      version, one marked as the "default/preferred/commonly used" size - saved as STEP 8b's presets for this model
#      in user/default/canvas_sizes/<model>.json. Load checkpoint/model puts the default into 8b.
#   5d. STEP 7c / 7d keyword lists (user, 2026-11-10, Q147 = 1, keywords.py): the developer's own list of the words
#      the model learned with counts (linked from the maker's text), else a parent model's list, else for Pony and
#      Illustrious models Danbooru's tag counts, else a line saying none was found - in
#      user/default/checkpoint_keywords/<model>.json.
#   6. a report of what was found and written, and what was not found.
# Facts are COPIED from the makers' text (quotes, with the page they came from) - no AI rewording.
# Google is not searched: Civitai and Hugging Face only (user, 2026-10-03, answer 6 - no paid web search).
# =============================================================================
import hashlib
import html
import json
import logging
import os
import re
import shutil
import ssl
import struct
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

import folder_paths

from . import canvas_sizes
from . import keywords          # STEP 7c / 7d keyword lists (user, 2026-11-10, Q147 = 1)
from . import ks_from_text

log = logging.getLogger("freedom_checkpoint_prefix")

USER = os.path.join(folder_paths.get_user_directory(), "default")
UA = {"User-Agent": "FreedomSystem-ComfyUI-AddModel/1.0"}
PEOPLE_WORDS = ("solo, alone, looking at viewer, eye contact, facing camera, 2boys, multiple boys, "
                "multiple views, duplicate, clone, extra person")
CANVAS_STORE = os.path.join(USER, "canvas_sizes")     # STEP 8b's picture-size presets, one file per model
LEVELS = [(16, "XXX"), (8, "X"), (4, "R"), (2, "PG-13"), (1, "PG")]   # Civitai nsfwLevel bits
DANBOORU_BASES = {"pony": "Pony", "illustrious": "Illustrious", "noobai": "NoobAI"}

JOB = {"state": "idle"}            # one job at a time; the page polls /freedom/addmodel/status
_LOCK = threading.Lock()


_T = threading.local()             # _T.auto = a list of steps while the automatic word look-up runs


def _say(step, ok=True):
    if getattr(_T, "auto", None) is not None:          # the automatic look-up keeps its own steps
        _T.auto.append({"t": time.strftime("%H:%M:%S"), "ok": ok, "text": step})
        return
    JOB.setdefault("steps", []).append({"t": time.strftime("%H:%M:%S"), "ok": ok, "text": step})
    log.info("[Freedom] Add model: %s", step)


def _state(state, progress=None):
    """Add model's progress on the page; the automatic look-up does not touch it."""
    if getattr(_T, "auto", None) is not None:
        return
    JOB["state"] = state
    if progress is not None:
        JOB["progress"] = progress


def _safe(name):
    return re.sub(r'[\\/:*?"<>|]+', "_", str(name or "")).strip() or "_"


def checkpoint_folder():
    """The folder STEP 1c lists that holds the user's SDXL models (extra_model_paths 'Stable-diffusion')."""
    for p in folder_paths.get_folder_paths("checkpoints"):
        if os.path.basename(os.path.normpath(p)).lower() == "stable-diffusion" and os.path.isdir(p):
            return p
    return None


def pick_file():
    import tkinter
    from tkinter import filedialog
    root = tkinter.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    try:
        path = filedialog.askopenfilename(parent=root, title="Add model - pick an SDXL .safetensors file",
                                          filetypes=[("Model files", "*.safetensors"), ("All files", "*.*")])
    finally:
        root.destroy()
    return path or ""


def sdxl_check(path):
    """(ok, reason) from the file's part list - the file itself is not loaded."""
    with open(path, "rb") as fh:
        n = struct.unpack("<Q", fh.read(8))[0]
        if n <= 0 or n > 200_000_000:
            return False, "not a readable .safetensors file (bad header size)"
        head = json.loads(fh.read(n))
    shape = lambda k: (head.get(k) or {}).get("shape")
    adm = shape("model.diffusion_model.label_emb.0.0.weight")
    if adm is None:
        return False, ("no SDXL painter inside (model.diffusion_model.label_emb missing) - it is not a full "
                       "SDXL checkpoint (it may be a LoRA, a Flux / Krea / SD3 file, or SD 1.5)")
    if adm != [1280, 2816]:
        return False, "painter size %s is not SDXL's 1280 x 2816 (2560 = the SDXL refiner)" % adm
    if shape("conditioner.embedders.0.transformer.text_model.embeddings.token_embedding.weight") != [49408, 768]:
        return False, "the first SDXL word reader (768 wide) is missing"
    if shape("conditioner.embedders.1.model.token_embedding.weight") != [49408, 1280]:
        return False, "the second SDXL word reader (1280 wide) is missing"
    if shape("first_stage_model.decoder.conv_in.weight") is None:
        return False, "no built-in picture decoder (VAE)"
    return True, "complete SDXL-family checkpoint (painter 1280 x 2816, both word readers, picture decoder)"


def sha256(path):
    h = hashlib.sha256()
    size = os.path.getsize(path); done = 0
    with open(path, "rb") as fh:
        while True:
            b = fh.read(16 * 1024 * 1024)
            if not b:
                break
            h.update(b); done += len(b)
            JOB["progress"] = "fingerprint %d%%" % (done * 100 // max(size, 1))
    return h.hexdigest()


def _ctx():
    # Measured 2026-10-03: Python's default (Windows certificate store) fails Civitai with
    # "certificate has expired"; the certifi bundle in ComfyUI's venv (2026.07.22) works.
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        return ssl.create_default_context()


# --------------------------------------------------------------------------- #
# Website login popup (user, 2026-10-04): when a website answers "you must log in", the job pauses
# and the page shows a popup: paste a key and go on, use the less accurate way, or skip that step.
# A key is saved only on this PC, in user/default/freedom_site_keys.json (git ignores user/default/*;
# never inside a workflow), and sent only to its own website.
# "You must log in" is told apart from other refusals by the website's own words (measured
# 2026-10-04): Civitai "requires you to be logged in", Hugging Face "... be authenticated ... Please
# log in". A refusal without those words (e.g. "Invalid username or password.") is not a login case.
# --------------------------------------------------------------------------- #
KEYS_FILE = os.path.join(USER, "freedom_site_keys.json")
# How to get a key, from each website's own help pages (read 2026-10-04):
#   developer.civitai.com/site/guide/getting-started + /authentication; huggingface.co/docs/hub/security-tokens
#   + /models-gated. Both say to send it as "Authorization: Bearer <key>".
SITES = {
    "civitai": {"name": "Civitai", "hosts": ("civitai.com", "civitai.red"), "url": "https://civitai.com",
                "key_page": "https://civitai.com/user/account",
                "how": ["Log in at civitai.com.",
                        "Open your Account settings (civitai.com/user/account).",
                        "Scroll to \"API Keys\" and press \"Add API key\". Give it any name.",
                        "Copy the key right away - Civitai shows it only once - and paste it below."]},
    "huggingface": {"name": "Hugging Face", "hosts": ("huggingface.co",), "url": "https://huggingface.co",
                    "key_page": "https://huggingface.co/settings/tokens",
                    "how": ["Log in at huggingface.co.",
                            "If this is a locked model, open the model's page and press \"Agree\" first "
                            "(some makers approve by hand, so it can take a while).",
                            "Open Settings > Access Tokens (huggingface.co/settings/tokens) and press \"New token\". "
                            "Pick the type \"Read\".",
                            "Copy the token and paste it below."]},
}
LOGIN_WORDS = re.compile(r"logged in|log in|login|sign in|be authenticated", re.I)


class LoginNeeded(Exception):
    def __init__(self, site, message):
        super().__init__(message)
        self.site, self.message = site, message


def _site_of(url):
    host = urllib.parse.urlparse(url).hostname or ""
    return next((k for k, s in SITES.items() if any(host == h or host.endswith("." + h) for h in s["hosts"])), None)


def _keys():
    try:
        with open(KEYS_FILE, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def save_key(site, key):
    d = _keys()
    d[site] = key
    tmp = KEYS_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, indent=2)
    os.replace(tmp, KEYS_FILE)


def _open(url):
    headers = dict(UA)
    site = _site_of(url)
    key = _keys().get(site) if site else None
    if key:                                                   # only ever sent to its own website
        headers["Authorization"] = "Bearer " + key
    req = urllib.request.Request(url, headers=headers)
    try:
        return urllib.request.urlopen(req, timeout=60, context=_ctx())
    except urllib.error.HTTPError as e:
        if e.code in (401, 403) and site:
            try:
                body = e.read().decode("utf-8", "replace")[:500]
            except Exception:
                body = ""
            if LOGIN_WORDS.search(body):
                raise LoginNeeded(site, body.strip()) from e
        raise


def get_json(url):
    with _open(url) as r:
        return json.loads(r.read().decode("utf-8"))


def get_text(url):
    with _open(url) as r:
        return r.read().decode("utf-8", "replace")


ASK_WAIT = 15 * 60                                            # no answer in 15 minutes -> the step is skipped


def ask_login(site, activity, alternative, skip_result, said):
    """Pause the job and ask on the page. Returns ("key", key) / ("alternative", None) / ("skip", None)."""
    if getattr(_T, "auto", None) is not None:          # the automatic look-up never opens a popup
        _say("%s needs a login to %s - skipped (the automatic look-up does not ask; Add checkpoint/model does)"
             % (activity[:1].upper() + activity[1:], SITES[site]["name"]), False)
        return ("skip", None)
    ev = threading.Event()
    JOB["ask"] = {"id": "%d" % (time.time() * 1000), "site": site, "site_name": SITES[site]["name"],
                  "site_url": SITES[site]["url"], "key_page": SITES[site]["key_page"], "how": SITES[site]["how"],
                  "activity": activity, "alternative": alternative,
                  "skip_result": skip_result, "website_said": said[:300], "has_key": bool(_keys().get(site))}
    JOB["_answer"] = None
    JOB["_event"] = ev
    before = JOB.get("state")
    JOB["state"] = "waiting"
    _say("%s needs you to log in to %s - waiting for your answer in the popup" % (activity[:1].upper() + activity[1:],
                                                                              SITES[site]["name"]), False)
    got = ev.wait(ASK_WAIT)
    JOB["state"] = before
    ans = JOB.pop("_answer", None) if got else None
    JOB.pop("ask", None); JOB.pop("_event", None)
    if not ans:
        _say("No answer in 15 minutes - this step was skipped", False)
        return ("skip", None)
    return ans


def with_login(fn, site, activity, alternative, skip_result):
    """Run fn(); on "you must log in", ask. Returns (result, how): how is "done", "alternative" or "skip"."""
    while True:
        try:
            return fn(), "done"
        except LoginNeeded as e:
            choice, key = ask_login(e.site or site, activity, alternative, skip_result, e.message)
            if choice == "key" and key:
                save_key(e.site or site, key)
                _say("Key saved on this PC for %s - trying again" % SITES[e.site or site]["name"])
                continue
            if choice == "alternative" and alternative:
                _say("Using the less accurate way: " + alternative)
                return None, "alternative"
            _say("Skipped: " + skip_result)
            return None, "skip"


def plain(htm):
    t = re.sub(r"<(br|/p|/li|/h\d|/div)[^>]*>", "\n", htm or "", flags=re.I)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return [re.sub(r"\s+", " ", l).strip() for l in t.split("\n") if l.strip()]


def pick(lines, pattern, limit=4, maxlen=220):
    out = []
    for l in lines:
        # a fragment like "tags:" (a heading or a model-card setting) holds no advice (user, 2026-10-03)
        if len(re.findall(r"[A-Za-z0-9_]+", l)) < 4:
            continue
        if re.search(pattern, l, re.I) and l not in out:
            out.append(l if len(l) <= maxlen else l[:maxlen - 3] + "...")
        if len(out) >= limit:
            break
    return out


# Sorting the makers' lines into the right heading (user, 2026-10-04, answer 1):
#  - a don't-want LIST is known by what it holds (3+ typical don't-want terms in a comma list) and goes only
#    under "Don't-want words" - not under starting words or body words (CyberRealistic Pony's list did);
#  - sentences about how a model was trained are left out, unless they also tell the user what to do
#    (bigASP's training article filled "How to write" and "Starting words").
NEG_TERMS = re.compile(r"(?i)worst quality|low quality|normal quality|lowres|bad anatomy|bad hands|deformed|"
                       r"disfigured|\bugly\b|blurry|watermark|signature|extra limb|missing limb|poorly drawn|"
                       r"mutat|jpeg artifacts|bad proportions|extra fingers")
TRAINING = re.compile(r"(?i)\btrain(ed|ing|s)?\b|\bdataset\b|\bdata set\b|\bpipeline\b|\bELO\b|\bepochs?\b|"
                      r"learning rate|batch size|\bcaption(s|ed|ing)?\b|JoyTag|JoyCaption|CLIP-B|OWLv2|"
                      r"images? (were|was) (scored|rated|tagged)|score the images|quality model|\bbucket(s|ing)?\b|"
                      r"\bfine-?tun(e|ed|ing)\b|million images|\d+% of the time")
USAGE = re.compile(r"(?i)\byour?\b|\buse\b|\badd\b|\bwrite\b|\bunderstands?\b|\brecommend")
SENTENCE_END = re.compile(r"(?<=[.!?])\s+(?=[A-Z\"'(])")


def is_dont_want_list(line):
    """3+ DIFFERENT don't-want terms in a list of short items - not a paragraph that says "watermark" three
    times (bigASP's training text was taken for a list, 2026-10-04)."""
    items = [x.strip() for x in line.split(",") if x.strip()]
    if len(items) < 4 or max(len(x.split()) for x in items) > 8:
        return False
    short = sum(1 for x in items if len(x.split()) <= 4) / len(items)
    return len({m.lower() for m in NEG_TERMS.findall(line)}) >= 3 and short >= 0.75


def is_training_talk(line):
    return bool(TRAINING.search(line)) and not USAGE.search(line)


def without_training(lines, src):
    """Leave out sentences about how the model was trained.
    - everything under a heading about training ("Training Details (Version 1)");
    - in a line, each sentence about training is left out and the rest kept (a training sentence that also
      tells the reader what to do - "trained on ... so it understands ..." - stays); where a sentence was left out
      in the middle of a quote, " ... " shows the gap, so the quote never reads as one unbroken passage;
    - a Civitai article is a write-up about the making of the model: a sentence there is kept only when it
      tells the reader what to do (says "you", "use", "add", "write", "recommend" or "understands")."""
    out, in_training = [], False
    # A maker's how-to GUIDE (its title says guide, prompting, tips, tutorial or how to) is advice, not a making-of
    # write-up: its lines are kept, training sentences still left out (2026-11-10 - CyberRealistic Pony's "Pony
    # Prompting: Master Guide" writes its pose advice as short headed lines without "you" or "use", and lost them).
    article = (str(src or "").startswith("civitai.com/articles")
               and not re.search(r"guide|prompting|tips|tutorial|how to", str(src or ""), re.I))
    for l in lines:
        if len(l) < 70 and not l.rstrip().endswith((".", "!", "?", ",")):     # a heading or a short line
            in_training = bool(TRAINING.search(l))
        if in_training:
            continue
        kept, gap = [], False
        for sent in SENTENCE_END.split(l):
            if (TRAINING.search(sent) and (article or not USAGE.search(sent))) or (article and not USAGE.search(sent)):
                gap = bool(kept)
                continue
            if gap:
                kept.append("...")
                gap = False
            kept.append(sent)
        if kept:
            out.append(" ".join(kept))
    return out


def is_label(line):
    """A page label with nothing after it - "Recommended Negative Prompt:", "or another negative prompt" -
    the words it introduces are on the next line; quoting the label alone tells the reader nothing."""
    l = line.strip()
    if l.endswith(":") and len(l) < 80:
        return True
    return len(l.split()) < 6 and not re.search(r"[.!?\d]", l) and not is_dont_want_list(l)


def from_sentence(line, pat):
    """The line from its first sentence that matches pat - a quote under "Don't-want words" starts where the
    maker talks about don't-want words, not two sentences earlier (the hints cut quotes short, so the part that
    matters was cut off - bigASP, LUSTIFY 2026-10-04). " ... " at the front shows words were left out."""
    sents = SENTENCE_END.split(line)
    i = next((k for k, x in enumerate(sents) if re.search("(?i)" + pat, x)), 0)
    return ("... " if i else "") + " ".join(sents[i:])

TOOL_WORDS = r"adetailer|after detailer|face ?detailer|inpaint|mask only|bounding box|bbox"
# STEP 7f Camera, framing, lighting, scene (user, 2026-11-09, Q142 = 4: that chart keeps the camera, light, scene and
# settings rows): what the makers say about the shot, the angle, the framing, the light, the place and the background.
# Such a line is kept out of the body and face rows ("framing ( full body / portrait )" went to 7h, 2026-11-10).
CAMERA_WORDS = (r"\bcamera\b|\bframing\b|view angle|\bcomposition\b|close-?ups?\b|full body|upper body|cowboy shot|"
                r"wide shot|\blighting\b|light source|\bbackground\b|\bscenery\b|time of day|\bdslr\b|\blens\b|focal length")
ACTIONS_WORDS = (r"\bpos(e|es|ed|ing|ture|tures)\b|\bpositions?\b|\bactions?\b|\bgestures?\b|\bmovements?\b|"
                 r"multiple (characters|people|persons|subjects|views?)|\btwo (or more )?(people|characters|persons)\b|"
                 r"\bduplicat|\bstraddl|\bkneel|\breclin")


def facts_from(lines, src):
    """Copied lines, grouped by what they are about. Each value: list of (quote, source)."""
    lists = [l for l in lines if is_dont_want_list(l)]
    rest = [l for l in without_training(lines, src) if not is_dont_want_list(l) and not is_label(l)]
    q = lambda pat, lim=4: [(l, src) for l in pick(rest, pat, lim)]
    return {
        "starting": q(r"score_\d|recommended prompt|positive prompt|trigger|quality tag|masterpiece|embedding"),
        "adult": q(r"\bnsfw\b|\bsfw\b|nud|naked|explicit|porn|uncensor|adult", 3),
        "style": q(r"natural language|danbooru|booru|\btags?\b|prompting|prompt style", 3),
        "settings": q(r"sampler|steps|cfg|clip skip|resolution|hires|denois|\d{3,4}\s*[x×]\s*\d{3,4}|" + TOOL_WORDS, 5),
        "negative": [(l, src) for l in pick(lists, r".", 2)] +
                    [(l, src) for l in pick([from_sentence(x, r"negative") for x in rest], r"negative", 3)],
        # a sentence about a face-repair tool's setting ("Mask only the top k largest") is a setting, not body words
        "body": [(l, src) for l in pick([x for x in rest if not re.search(TOOL_WORDS, x, re.I)
                                         and not re.search(CAMERA_WORDS, x, re.I)],
                                        r"\bbody\b|\bface\b|\bhair\b|\bskin\b|\beyes\b", 3)],
        # camera rows: sentences that tell the reader something (USAGE: you, use, add, write, recommend, understands)
        # come first - bigASP's six example prompts and captions came before its maker's camera advice (2026-11-10)
        "camera": [(l, src) for l in pick(sorted([from_sentence(x, CAMERA_WORDS) for x in rest
                                                  if not re.search(TOOL_WORDS, x, re.I)],
                                                 key=lambda x: 0 if USAGE.search(x) else 1), CAMERA_WORDS, 4)],
        # STEP 7g Actions and poses (user, 2026-11-09, Q142 = 4): what the makers say about poses, positions, actions,
        # gestures, movement and more than one person (the advice found on the 8 installed models' pages was of
        # these kinds: logs/actions_poses_research_2026-11-09/1_makers_advice.md). The quote starts at the sentence
        # that is about them, as the don't-want quotes do - otherwise a long paragraph's pose sentence was cut off at
        # the end (bigASP, tested 2026-11-09).
        "actions": [(l, src) for l in pick([from_sentence(x, ACTIONS_WORDS) for x in rest
                                            if not re.search(TOOL_WORDS, x, re.I)], ACTIONS_WORDS, 4)],
        "dont_want_lists": [(l, src) for l in lists],          # whole lists, not cut short - for 8b / 7f
    }


def readme_lines(text):
    """A model card's lines, without the settings block at its top (between --- lines)."""
    lines = text.split("\n")
    if lines and lines[0].strip() == "---":
        end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
        if end is not None:
            lines = lines[end + 1:]
    out = []
    for l in lines:
        # a model card may carry web-page code (RealVis: "<b>Recommended Negative Prompt:</b><br>");
        # take it out so only the words are quoted - a <br> ends a line, other tags just go
        for part in re.split(r"(?i)<br\s*/?>", l):
            part = html.unescape(re.sub(r"<[^>]+>", "", part)).strip()
            if part:
                out.append(part)
    return out


SCORE_CHAIN = re.compile(r"score_9(?:\s*,\s*score_\d(?:_up)?)+")
SCORE_ONE = re.compile(r"score_\d(?:_up)?")


def recommended_score(lines):
    """The score words the maker recommends for the front of the prompt, or None.
    A Pony-style chain (score_9, score_8_up, ...) wins; else a single score word in a sentence that
    recommends it (bigASP: "I usually just use score_7_up"). Read from the FULL lines (quotes in
    the hints are cut at 220 letters)."""
    for l in lines:
        m = SCORE_CHAIN.search(l)
        if m:
            return m.group(0).strip(), l
    for l in lines:
        if re.search(r"(?i)recommend|usually (just )?use|i use|add .{0,20}score_|start of your prompt|beginning of your prompt", l):
            m = SCORE_ONE.search(l)
            if m:
                return m.group(0), l
    return None, None


# 4b. the developer's documentation linked from the maker's Civitai text
DOC_LINK = re.compile(r'href="(https?://(?:huggingface\.co/[^"#?]+|github\.com/[^"#?]+|gist\.github\.com/[^"#?]+|'
                      r'civitai\.(?:com|red)/articles/[^"#?]+|rentry\.(?:org|co)/[^"#?]+))"', re.I)
# civitai.red is Civitai's other address: CyberRealistic Pony's maker links its guide there (found 2026-11-10 - the
# guide, with the pose advice for 7g, was never read before)


def about_model(doc_lines, names):
    """True when the page talks about this model by name - a linked tool's or another model's page
    (e.g. the captioning tool bigASP links to) is not this model's documentation."""
    # named at least 3 times: a page that only mentions the model in passing (a tool's README that
    # says it was used for bigASP) is about something else
    flat = re.sub(r"[^a-z0-9]", "", " ".join(doc_lines[:3000]).lower())
    return any(n and flat.count(n) >= 3 for n in names)


def model_names(civ, file_name):
    out = []
    for t in [civ.get("model") or "", os.path.splitext(file_name)[0]]:
        k = re.sub(r"[^a-z0-9]", "", t.lower())
        k = re.sub(r"(v\d+|xl|sdxl|nsfw|checkpoint|fp16|pruned|bakedvae|full)+$", "", k)
        if len(k) >= 5 and k not in out:
            out.append(k)
    return out


def doc_links(*htmls):
    out = []
    for h in htmls:
        for u in DOC_LINK.findall(h or ""):
            u = u.rstrip("/")
            if u not in out:
                out.append(u)
    return out[:6]


ARTICLE_AUTHOR = {}          # Civitai article link -> its author's Civitai name, filled by read_doc


def read_doc(url):
    """(lines, source label) of one documentation page, read as plain text."""
    m = re.match(r"https?://huggingface\.co/((?:spaces/|datasets/)?[^/]+/[^/]+)", url)
    if m:                                                   # any page of a repo -> that repo's model card
        return readme_lines(get_text("https://huggingface.co/%s/raw/main/README.md" % m.group(1))), "huggingface.co/" + m.group(1)
    m = re.match(r"https?://github\.com/([^/]+/[^/]+)$", url)
    if m:
        return readme_lines(get_text("https://raw.githubusercontent.com/%s/HEAD/README.md" % m.group(1))), "github.com/" + m.group(1)
    m = re.match(r"https?://gist\.github\.com/([^/]+/[0-9a-f]+)", url)
    if m:
        return readme_lines(get_text("https://gist.githubusercontent.com/%s/raw" % m.group(1))), "gist.github.com/" + m.group(1)
    m = re.match(r"https?://rentry\.(?:org|co)/([^/]+)", url)
    if m:
        return readme_lines(get_text("https://rentry.org/%s/raw" % m.group(1))), "rentry.org/" + m.group(1)
    # A Civitai article (civitai.com or civitai.red): Civitai's public API gives its text (api/v1/articles/<id>,
    # 2026-11-10). The page itself no longer holds the text where this code looked (it read 1 line of the Pony guide),
    # and civitai.red answers automatic requests with 403.
    m = re.match(r"https?://civitai\.(?:com|red)/articles/(\d+)", url)
    if m:
        try:
            a = get_json("https://civitai.com/api/v1/articles/%s" % m.group(1))
            lines = plain(a.get("content") or "")
            ARTICLE_AUTHOR[url] = (a.get("user") or {}).get("username")
            if lines:
                return lines, "civitai.com/articles/%s (%s)" % (m.group(1), (a.get("title") or "")[:60])
        except Exception:
            pass                                           # fall back to the page below
        url = "https://civitai.com/articles/%s" % m.group(1)
    page = get_text(url)                                   # a Civitai article: its text is in the page data
    nd = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', page, re.S)
    body = ""
    if nd:
        try:
            def find_content(o):
                if isinstance(o, dict):
                    for k, v in o.items():
                        if k == "content" and isinstance(v, str) and len(v) > 200:
                            return v
                        r = find_content(v)
                        if r:
                            return r
                elif isinstance(o, list):
                    for v in o:
                        r = find_content(v)
                        if r:
                            return r
                return None
            body = find_content(json.loads(nd.group(1))) or ""
        except Exception:
            body = ""
    if not body:
        raise ValueError("no article text found on the page")
    return plain(body), re.sub(r"^https?://", "", url)


def row(label, items, none="not found on the maker's pages"):
    if not items:
        return "%s | %s" % (label, none)
    return "\n".join("%s | \"%s\" (%s)" % (label, t, s) for t, s in items)


def maker_rows(label, items, model, none):
    """Hint rows in the user's wording (2026-10-04): who said it ("the people who made <model>"), a quote that
    warns is marked WARNING, the quote and its source kept as they are."""
    if not items:
        return "%s | %s" % (label, none)
    out = []
    for t, s in items:
        warn = ks_from_text._warning(t)
        out.append("%s%s | The people who made %s say: \"%s\" (%s)" % (label, " - WARNING" if warn else "", model, t, s))
    return "\n".join(out)


# --------------------------------------------------------------------------- #
# Duplicate / near-duplicate words in the don't-want text (user, 2026-10-03):
# "it looks for duplicate or near duplicate words or phrases, and the old words or phrase lose".
# Old = our people-and-camera words (they come first); new = the maker's words.
# Two phrases count as the same when, after ignoring case, weights like (word:1.2), brackets,
# underscores and a plural "s", they are equal, hold the same words in another order, or are
# at least 85% alike letter by letter (difflib), e.g. "extra persons" / "extra person".
# --------------------------------------------------------------------------- #
import difflib


def _phrase_key(t):
    t = re.sub(r"\(([^():]+):[0-9.]+\)", r"\1", t.lower())      # (word:1.2) -> word
    t = re.sub(r"[()\[\]{}_]", " ", t)
    words = [re.sub(r"(?<=[a-z]{3})s$", "", w) for w in re.findall(r"[a-z0-9']+", t)]
    return " ".join(words)


def _same_phrase(a, b):
    ka, kb = _phrase_key(a), _phrase_key(b)
    if not ka or not kb:
        return False
    # words that differ in a number are different words (score_6 is not score_5 - CyberRealistic Pony lost score_6 and
    # score_5 to this check, found 2026-10-04, fixed 2026-11-10)
    if re.findall(r"\d+", ka) != re.findall(r"\d+", kb):
        return False
    if ka == kb or sorted(ka.split()) == sorted(kb.split()):
        return True
    return difflib.SequenceMatcher(None, ka, kb).ratio() >= 0.85


def merge_dont_want(old, new):
    """old + new, with every old phrase that matches a new one (or an earlier kept one) dropped.
    Returns (text, dropped) where dropped is [(old phrase, the phrase that won)]."""
    new_parts = [x.strip() for x in new.split(",") if x.strip()]
    kept_new = []
    dropped = []
    for x in new_parts:                                    # the maker's own repeats: the later one stays
        hit = next((k for k in kept_new if _same_phrase(k, x)), None)
        if hit:
            kept_new.remove(hit)
            dropped.append((hit, x))
        kept_new.append(x)
    kept_old = []
    for x in [y.strip() for y in old.split(",") if y.strip()]:
        hit = next((k for k in kept_new if _same_phrase(k, x)), None) or \
              next((k for k in kept_old if _same_phrase(k, x)), None)
        if hit:
            dropped.append((x, hit))
        else:
            kept_old.append(x)
    return ", ".join(kept_old + kept_new), dropped


NEG_SHELF = os.path.join(USER, "freedom_negative_slots.json")


FAMILY_WORD = {"sdxl": "plainSDXL", "pony": "Pony", "illustrious": "Illustrious"}


def preset_family(stem, civ_base):
    """The family word STEP 7 presets use for this model: the LoRA check's stored family first
    (user/default/model_family/<file>.json), else Civitai's base model read the same way family.py does."""
    fam = ""
    try:
        with open(os.path.join(USER, "model_family", re.sub(r'[\\/:*?"<>|]+', "_", stem) + ".json"), encoding="utf-8") as f:
            fam = str(json.load(f).get("family") or "")
    except Exception:
        fam = ""
    if fam not in FAMILY_WORD:
        b = str(civ_base or "").lower()
        fam = ("pony" if "pony" in b else "illustrious" if ("illustrious" in b or "noobai" in b)
               else "sdxl" if (b.startswith("sdxl") or b.startswith("sd xl")) else "")
    return FAMILY_WORD.get(fam, "")


def next_family_name(base):
    """base + _01, _02 ... - the first number not on the 7j shelf yet."""
    names = set()
    try:
        with open(NEG_SHELF, encoding="utf-8") as f:
            names = {str(i.get("name", "")).lower() for i in json.load(f).get("items", []) if isinstance(i, dict)}
    except Exception:
        pass
    n = 1
    while ("%s_%02d" % (base, n)).lower() in names:
        n += 1
    return "%s_%02d" % (base, n)


def add_negative_preset(name, text):
    """Put one preset on the STEP 7j Don't-want shelf - never over one of the same name."""
    data = {"version": 1, "items": []}
    if os.path.exists(NEG_SHELF):
        with open(NEG_SHELF, encoding="utf-8") as f:
            data = json.load(f)
    items = data.get("items") if isinstance(data, dict) else None
    if not isinstance(items, list):
        return "7j don't-want preset: not written - the 7j shelf file could not be read"
    if any(str(i.get("name", "")).strip().lower() == name.lower() for i in items if isinstance(i, dict)):
        return "7j don't-want preset: kept the existing %s (nothing overwritten)" % name
    items.append({"name": name, "text": text})
    data["items"] = items
    tmp = NEG_SHELF + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    os.replace(tmp, NEG_SHELF)
    return "7j don't-want preset: wrote %s on the 7j shelf" % name


def version_pictures(version_id, creator, pages=2, maker_only=False):
    """Pictures of one model version on Civitai: other people's (up to 2 x 100, the most-liked first, the maker's
    own left out), or with maker_only the maker's own example pictures. Each is Civitai's picture record: its
    settings ("meta"), its posted width and height, and who posted it. Used for the STEP 9b counts and the STEP 8b
    sizes (user, 2026-11-08). civitai.red: since 2026-04-15 civitai.com gives a tool without a sign-in no adult
    pictures (measured 2026-10-04: civitai.com 0 pictures, civitai.red 90 for bigASP v2). withMeta=true: without
    it the settings are left out (Civitai change of 2026-06-05)."""
    out, cursor = [], None
    for _ in range(pages):
        url = ("https://civitai.red/api/v1/images?modelVersionId=%s&withMeta=true&nsfw=X&limit=100&sort=%s"
               % (version_id, urllib.parse.quote("Most Reactions")))
        if maker_only:
            url += "&username=" + urllib.parse.quote(str(creator))
        if cursor:
            url += "&cursor=" + urllib.parse.quote(str(cursor))
        for attempt in range(4):                             # Civitai's "temporarily overloaded" (503): wait, retry
            try:
                d = get_json(url)
            except urllib.error.HTTPError as e:
                if e.code not in (429, 500, 502, 503, 504) or attempt == 3:
                    raise
                time.sleep(5 * (attempt + 1))
                continue
            # Civitai can also answer 200 with {"error": "Image search is temporarily overloaded - please retry."} and
            # no pictures (measured 2026-11-10 with curl, Realism Illustrious v5.5: 0 pictures, then 19 on a retry).
            # That is a failed look-up, not "the maker posted no pictures": retry, then fail (user, 2026-11-04, Q91 = 1).
            if isinstance(d, dict) and d.get("error") and "items" not in d:
                if attempt == 3:
                    raise RuntimeError("Civitai's picture search answered: %s" % str(d.get("error"))[:200])
                time.sleep(5 * (attempt + 1))
                continue
            break
        for it in d.get("items") or []:
            if not maker_only and creator and it.get("username") == creator:
                continue
            out.append(it)
        cursor = (d.get("metadata") or {}).get("nextCursor")
        if not cursor:
            break
        time.sleep(1)
    return out


def maker_dont_want(F):
    """The maker's own don't-want words from the gathered facts, or None.
    The maker's own don't-want LIST, whole (it can hold "(worst quality:1.2)", so it is never cut at a colon);
    otherwise the old way: the words after "Negative prompt:" in a sentence. A sentence counts only when it really
    says "negative ... :" right before the words (an ordinary sentence with a colon in it is not a don't-want list -
    bigASP's watermark tip was taken, 2026-10-04)."""
    whole = next((t for t, _ in F.get("dont_want_lists") or []), None)
    said_neg = next((m.group(1) for t, _ in F["negative"] if not is_dont_want_list(t)
                     for m in [re.search(r"(?i)\bnegative(?: prompts?)?[^:.]{0,30}:\s*(\S.+)", t)] if m), None)
    if whole:
        return whole.strip()
    return said_neg.strip().strip('"') if said_neg else None


# --------------------------------------------------------------------------- #
# "If there is data, it's supposed to go somewhere!" (user, 2026-11-10). What Add model gathers and used to throw
# away, or saved and never showed, now lands in an existing box:
#   - the maker's name, version name, Civitai numbers and publish date -> 1c "What it is" (checkpoint_description
#     "civitai"), each 1c row's own source ("row_sources");
#   - each hints chart's own sources ("part_sources" in checkpoint_hints) -> a last row of that chart;
#   - where the 7e front words and the 7i don't-want words came from ("source", "maker_says") -> the 7e / 7j hints;
#   - the maker's example pictures ("maker_pictures" in checkpoint_settings): each picture's prompt -> the 7e hints,
#     its don't-want words -> the 7j hints, its seed, clip skip and LoRAs -> 9b's MAKER'S SETTINGS, its link -> 9b's
#     Sources line;
#   - the picture sizes' sources (canvas_sizes "sources") -> STEP 8b's reason sentence (web/canvas_presets.js).
# The rows are made by the functions below and added by the routes in __init__.py; they are shown under the saved text,
# never written into it, so EDIT / SAVE and the user's own text are never touched.
# --------------------------------------------------------------------------- #
def _uniq(items):
    out = []
    for x in items:
        if x and x not in out:
            out.append(x)
    return out


def maker_dont_want_src(F):
    """maker_dont_want(F) with the page it came from and the maker's line: (text, page, line) or (None, None, None)."""
    for t, s in F.get("dont_want_lists") or []:
        return t.strip(), s, t
    for t, s in F["negative"]:
        if is_dont_want_list(t):
            continue
        m = re.search(r"(?i)\bnegative(?: prompts?)?[^:.]{0,30}:\s*(\S.+)", t)
        if m:
            return m.group(1).strip().strip('"'), s, t
    return None, None, None


def front_words_src(ks_sources):
    """recommended_score() with the page the words were found on: (words, line, page) or (None, None, None).
    ks_sources holds the same pages as gather's all_lines, each with its own name."""
    every = [l for lines, _ in ks_sources for l in lines or []]
    words, said = recommended_score(every)
    if not words:
        return None, None, None
    page = next((p for lines, p in ks_sources if said in (lines or [])), "")
    return words, said, page


LORA_TYPES = ("lora", "locon", "lycoris", "dora")


def _num_text(x):
    return ("%g" % x) if isinstance(x, (int, float)) and not isinstance(x, bool) else str(x)


def _comfy_nodes(meta):
    c = meta.get("comfy")
    if not c:
        return {}
    try:
        c = json.loads(c) if isinstance(c, str) else c
    except Exception:
        return {}
    nodes = (c.get("prompt") if isinstance(c, dict) and isinstance(c.get("prompt"), dict) else c) or {}
    return nodes if isinstance(nodes, dict) else {}


def picture_facts(item, version_id=None):
    """One of the maker's example pictures, as the box shows it: its link, prompt, don't-want words, seed, clip skip and
    LoRAs - only what the picture's saved settings list (Civitai's "meta": prompt, negativePrompt, seed, clipSkip,
    resources, hashes, civitaiResources, additionalResources, and the ComfyUI workflow saved inside it). The public API
    gives some pictures no settings at all (meta = null); such a picture is kept with "settings": False, never dropped."""
    pid = item.get("id")
    out = {"id": pid, "link": "https://civitai.com/images/%s" % pid if pid else "", "settings": False,
           "prompt": "", "negative": "", "seed": None, "clip_skip": None, "clip_skip_from": None, "loras": []}
    meta = item.get("meta")
    if not isinstance(meta, dict) or not meta:
        return out
    out["settings"] = True
    out["prompt"] = str(meta.get("prompt") or "").strip()
    out["negative"] = str(meta.get("negativePrompt") or "").strip()
    nodes = _comfy_nodes(meta)
    seed = meta.get("seed")
    if seed in (None, ""):
        # the saved ComfyUI workflow: only when it holds exactly one seed number (a wired seed is not a number)
        seeds = _uniq([n.get("inputs", {}).get(k) for n in nodes.values() if isinstance(n, dict)
                       and "sampler" in str(n.get("class_type", "")).lower() for k in ("seed", "noise_seed")
                       if isinstance(n.get("inputs", {}).get(k), int)])
        seed = seeds[0] if len(seeds) == 1 else None
    out["seed"] = seed
    clip = meta.get("clipSkip") or meta.get("Clip skip")
    if clip not in (None, ""):
        out["clip_skip"], out["clip_skip_from"] = clip, "settings"
    else:
        # ComfyUI's CLIPSetLastLayer "stop_at_clip_layer = -2" is what A1111 calls clip skip 2 (ComfyUI nodes.py)
        layers = _uniq([n.get("inputs", {}).get("stop_at_clip_layer") for n in nodes.values() if isinstance(n, dict)
                        and n.get("class_type") == "CLIPSetLastLayer"
                        and isinstance(n.get("inputs", {}).get("stop_at_clip_layer"), int)])
        if len(layers) == 1 and layers[0] < 0:
            out["clip_skip"], out["clip_skip_from"] = -layers[0], "workflow"
    loras, names = [], set()

    def add(name, strength=None, extra=""):
        key = str(name).strip().lower()
        if not key or key in names:
            return
        names.add(key)
        loras.append("%s%s%s" % (name, " at strength %s" % _num_text(strength) if strength not in (None, "") else "", extra))

    for r in meta.get("resources") or []:
        if isinstance(r, dict) and str(r.get("type", "")).lower() in LORA_TYPES:
            add(r.get("name") or r.get("hash") or "a LoRA with no name", r.get("weight"))
    for k in (meta.get("hashes") or {}) if isinstance(meta.get("hashes"), dict) else {}:
        if str(k).lower().startswith(("lora:", "lyco:")):
            add(str(k).split(":", 1)[1])
    for r in meta.get("additionalResources") or []:
        if isinstance(r, dict) and any(t in str(r.get("type", "")).lower() for t in LORA_TYPES):
            add(r.get("name") or "a LoRA with no name", r.get("strength", r.get("weight")))
    for r in meta.get("civitaiResources") or []:
        if not isinstance(r, dict) or not r.get("modelVersionId"):
            continue
        t = str(r.get("type", "")).lower()
        named = (" \"%s\"" % r["modelVersionName"]) if r.get("modelVersionName") else ""
        if t in LORA_TYPES:
            add("Civitai file version %s%s" % (r["modelVersionId"], named), r.get("weight"),
                " (civitai.com/model-versions/%s)" % r["modelVersionId"])
        elif not t and r.get("weight") is not None and r.get("modelVersionId") != version_id:
            # Civitai's list sometimes gives no kind of file; it is named as it is, not called a LoRA by guess
            add("Civitai file version %s%s" % (r["modelVersionId"], named), r.get("weight"),
                " - Civitai does not say what kind of file this is (civitai.com/model-versions/%s)" % r["modelVersionId"])
    for n in nodes.values():
        if isinstance(n, dict) and "lora" in str(n.get("class_type", "")).lower():
            i = n.get("inputs") or {}
            if isinstance(i.get("lora_name"), str):
                add(i["lora_name"], i.get("strength_model") if not isinstance(i.get("strength_model"), list) else None)
    out["loras"] = loras
    return out


def maker_pictures_record(civ, shown_name, pictures):
    """What is kept of the maker's example pictures (user, 2026-11-10), for checkpoint_settings "maker_pictures"."""
    return {"model": shown_name, "version": civ.get("version") or "", "version_id": civ.get("version_id"),
            "creator": civ.get("creator") or "", "read": time.strftime("%Y-%m-%d"),
            "source": "the maker's own example pictures of version %s on Civitai (civitai.red/api/v1/images, "
                      "modelVersionId=%s, username=%s)" % (civ.get("version") or civ.get("version_id"),
                                                          civ.get("version_id"), civ.get("creator")),
            "pictures": [picture_facts(it, civ.get("version_id")) for it in pictures or []]}


def _pics_head(mp, what):
    n = len(mp.get("pictures") or [])
    who = "The people who made %s" % (mp.get("model") or "this model")
    if not n:
        return ["The maker's example pictures | Civitai lists no example pictures by %s of version %s (read %s)."
                % (mp.get("creator") or "the maker", mp.get("version") or "-", mp.get("read") or "-")]
    return ["The maker's example pictures | %s posted %d example picture%s of version %s on Civitai. Below is %s, one "
            "row per picture. Open a picture's link to see it. (Source: %s, read %s)"
            % (who, n, "" if n == 1 else "s", mp.get("version") or "-", what, mp.get("source") or "Civitai",
               mp.get("read") or "-")]


def _pic_label(i, p):
    return "Picture %d (%s)" % (i, p.get("link") or "no link")


NO_SETTINGS = "No saved settings: Civitai gives no settings for this picture, so there is nothing to show."


def picture_prompt_rows(mp):
    """STEP 7e hints rows: each maker picture's own prompt."""
    if not isinstance(mp, dict):
        return []
    rows = _pics_head(mp, "each picture's prompt (the words the maker typed for it), copied as it is")
    for i, p in enumerate(mp.get("pictures") or [], 1):
        rows.append("%s | %s" % (_pic_label(i, p), NO_SETTINGS if not p.get("settings") else
                                 ("The maker typed: \"%s\"" % p["prompt"].replace("\n", " ")) if p.get("prompt")
                                 else "Its saved settings hold no prompt."))
    return rows


def picture_negative_rows(mp):
    """STEP 7j hints rows: each maker picture's own don't-want words."""
    if not isinstance(mp, dict):
        return []
    rows = _pics_head(mp, "each picture's don't-want words (its negative prompt), copied as they are")
    for i, p in enumerate(mp.get("pictures") or [], 1):
        rows.append("%s | %s" % (_pic_label(i, p), NO_SETTINGS if not p.get("settings") else
                                 ("Don't-want words: \"%s\"" % p["negative"].replace("\n", " ")) if p.get("negative")
                                 else "Its saved settings hold no don't-want words."))
    return rows


def picture_settings_rows(mp):
    """STEP 9b MAKER'S SETTINGS rows: each maker picture's seed, clip skip and LoRAs."""
    if not isinstance(mp, dict):
        return []
    rows = _pics_head(mp, "each picture's seed, clip skip and LoRAs. The seed is the starting number of the random "
                          "noise: the same seed with the same settings gives the same picture. Clip skip makes the "
                          "word reader stop one or more layers early. A LoRA is "
                          "a small add-on file that changes what the model draws")
    for i, p in enumerate(mp.get("pictures") or [], 1):
        if not p.get("settings"):
            rows.append("%s | %s" % (_pic_label(i, p), NO_SETTINGS))
            continue
        seed = ("Seed %s." % p["seed"]) if p.get("seed") not in (None, "") else "No seed saved."
        if p.get("clip_skip") in (None, ""):
            clip = "No clip skip saved."
        elif p.get("clip_skip_from") == "workflow":
            clip = ("Clip skip %s (its saved ComfyUI workflow stops the word reader at layer -%s)."
                    % (p["clip_skip"], p["clip_skip"]))
        else:
            clip = "Clip skip %s." % p["clip_skip"]
        loras = ("LoRAs used: %s." % "; ".join(p["loras"])) if p.get("loras") else "LoRAs used: none listed."
        rows.append("%s | %s %s %s" % (_pic_label(i, p), seed, clip, loras))
    return rows


def picture_links(mp):
    """For 9b's Sources line: each maker picture's link."""
    if not isinstance(mp, dict) or not mp.get("pictures"):
        return ""
    return "the maker's example pictures: " + ", ".join("Picture %d %s" % (i, p.get("link") or "(no link)")
                                                        for i, p in enumerate(mp["pictures"], 1))


def civitai_line(c):
    """1c "What it is": the maker's name, the version, Civitai's numbers and the publish date (user, 2026-11-10)."""
    if not isinstance(c, dict) or not c:
        return ""
    parts = []
    if c.get("creator"):
        parts.append("made by %s" % c["creator"])
    if c.get("version"):
        parts.append("version \"%s\"" % c["version"])
    nums = [("model number %s" % c["model_id"]) if c.get("model_id") else "",
            ("version number %s" % c["version_id"]) if c.get("version_id") else ""]
    nums = [x for x in nums if x]
    if nums:
        parts.append(" and ".join(nums))
    if c.get("published"):
        parts.append("published on %s" % c["published"])
    return ("On Civitai: " + ", ".join(parts) + ".") if parts else ""


def write_new(folder, name, data):
    os.makedirs(folder, exist_ok=True)
    p = os.path.join(folder, _safe(name) + ".json")
    if os.path.exists(p):
        return "kept the existing %s (nothing overwritten)" % os.path.relpath(p, USER)
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    os.replace(tmp, p)
    return "wrote " + os.path.relpath(p, USER)


class LookupFailed(Exception):
    """A look-up broke (no internet, site busy, server error, time-out, login skipped) - not an answer about the
    file (user, 2026-11-04, Q91 = 1)."""


def gather(name, digest, strict=False, failed_out=None):
    """Civitai (by fingerprint), Hugging Face (same file only) and the developer's documentation linked from the
    maker's text - shared by Add model and the automatic word look-up (user, 2026-10-30). None = found nowhere.
    Each site's look-up gives one of three answers (user, 2026-11-04, Q91 = 1): found, not there (Civitai's own
    404 "Model not found"; Hugging Face: no repo holds this exact file), or FAILED. strict=True (the automatic
    look-up) raises LookupFailed on a failed one, so nothing is saved and it is tried again; Add model goes on and
    names the failure in its steps. failed_out (a list) gets every failed look-up, so Add model knows whether
    "nothing found" is a real answer (STEP 8b's stand-in size needs that, user 2026-11-08, Q132 = 1)."""
    _state("civitai", "asking Civitai")
    civ = {"found": False}
    failed = failed_out if failed_out is not None else []
    lines, src = [], ""
    civ_html = []
    ks_sources = []                     # (lines, source) for the 9b preset, version page first
    try:
        def _civ_lookup():
            try:
                v = get_json("https://civitai.com/api/v1/model-versions/by-hash/" + digest)
            except urllib.error.HTTPError as e:
                if e.code == 404:       # measured 2026-11-04: 404 {"error":"Model not found"}
                    return None, None
                raise
            mid = v.get("modelId") if isinstance(v, dict) else None
            if not mid:
                raise ValueError("Civitai's answer had no model number")
            try:
                m = get_json("https://civitai.com/api/v1/models/%s" % mid)
            except urllib.error.HTTPError as e:
                if e.code != 404:       # 404 = the maker's page is gone: an answer, gone on without it
                    raise
                m = {}
            return v, m
        got, how = with_login(_civ_lookup, "civitai",
                              "look up this model's details (its family, the maker's notes and settings)", None,
                              "this model gets no details from Civitai; Add checkpoint/model goes on with Hugging Face")
        if how != "done":
            raise ValueError("skipped - Civitai wanted a login")
        v, m = got
        if v is None:
            _say("Civitai: not on Civitai - Civitai has no file with this fingerprint", False)
        else:
            mid = v.get("modelId")
            src = "civitai.com/models/%s (%s)" % (mid, v.get("name", ""))
            civ = {"found": True, "model_id": mid, "model": m.get("name") or (v.get("model") or {}).get("name"), "version": v.get("name"),
                   "base": v.get("baseModel"), "trained": v.get("trainedWords") or [], "tags": m.get("tags") or [],
                   "nsfwLevel": m.get("nsfwLevel"), "src": src,
                   "version_id": v.get("id"), "creator": (m.get("creator") or {}).get("username"),
                   # the version's publish date, shown in 1c's "What it is" row (user, 2026-11-10)
                   "published": str(v.get("publishedAt") or "")[:10]}
            v_lines, m_lines = plain(v.get("description")), plain(m.get("description"))
            lines = v_lines + m_lines
            ks_sources += [(v_lines, src), (m_lines, "civitai.com/models/%s" % mid)]
            civ_html = [v.get("description") or "", m.get("description") or ""]
            _say("Civitai: %s, version %s, base model %s" % (civ["model"], civ["version"], civ["base"]))
    except Exception as e:
        failed.append("Civitai: %s" % (str(e) or type(e).__name__))
        _say("Civitai: the look-up FAILED (%s) - this is not the same as \"not on Civitai\"" % e, False)
    if strict and failed:
        raise LookupFailed("; ".join(failed))

    _state("huggingface", "asking Hugging Face")
    hf_lines, hf_src = [], ""
    try:
        terms = [os.path.splitext(name)[0]] + ([civ.get("model")] if civ.get("model") else [])
        seen = set()
        for term in terms:
            hits, how = with_login(
                lambda t=term: get_json("https://huggingface.co/api/models?limit=5&search=" + urllib.parse.quote(str(t)[:60])),
                "huggingface", "search Hugging Face for this model", None,
                "this model gets no details from Hugging Face")
            if how != "done":
                failed.append("Hugging Face: the search was skipped (it wanted a login)")
                break
            for h in hits:
                rid = h.get("id")
                if not rid or rid in seen:
                    continue
                seen.add(rid)
                info, how = with_login(lambda r=rid: get_json("https://huggingface.co/api/models/%s?blobs=true" % r),
                                       "huggingface", "check whether %s holds this exact file" % rid, None,
                                       "that Hugging Face page is not checked")
                if how != "done":
                    failed.append("Hugging Face: %s was not checked (it wanted a login)" % rid)
                    continue
                if any(((s.get("lfs") or {}).get("sha256") == digest) for s in info.get("siblings") or []):
                    hf_src = "huggingface.co/" + rid
                    try:
                        text, how = with_login(
                            lambda r=rid: get_text("https://huggingface.co/%s/raw/main/README.md" % r),
                            "huggingface", "read the maker's model card on Hugging Face (%s)" % rid, None,
                            "the maker's Hugging Face model card is left out")
                        hf_lines = readme_lines(text) if how == "done" else []
                    except Exception:
                        hf_lines = []
                    break
            if hf_src:
                break
        _say("Hugging Face: " + ("same file found at " + hf_src if hf_src else
                                "no repo with this exact file (checked %d by name)" % len(seen)), bool(hf_src))
    except Exception as e:
        failed.append("Hugging Face: %s" % (str(e) or type(e).__name__))
        _say("Hugging Face: the look-up FAILED (%s) - this is not the same as \"no repo with this file\"" % e, False)
    if strict and failed:
        raise LookupFailed("; ".join(failed))

    if not civ.get("found") and not hf_src:
        return None
    F = facts_from(lines, src) if lines else facts_from([], "")
    if hf_lines:
        ks_sources.append((hf_lines, hf_src))
        H = facts_from(hf_lines, hf_src)
        for k in F:
            F[k] = F[k] + [x for x in H[k] if x not in F[k]][:3]

    # 4b. double-check the developer's own documentation linked from the maker's text
    _state("docs", "reading the developer's documentation")
    doc_srcs, all_lines = [], list(lines) + list(hf_lines)
    links = [u for u in doc_links(*civ_html) if not (hf_src and hf_src in u)]
    if not links:
        _say("Developer's documentation: no documentation links in the maker's Civitai text")
    same_file = set()                    # pages proved by fingerprint to hold this exact file
    for u in links:
        # A Hugging Face COLLECTION is a list of models, not a model page (user, 2026-10-04: read it as a
        # list). The one that holds this exact file - same fingerprint, as everywhere else - is read.
        mc = re.match(r"https?://huggingface\.co/collections/([^/?#]+/[^/?#]+)", u)
        if mc:
            try:
                col, how = with_login(lambda c=mc.group(1): get_json("https://huggingface.co/api/collections/" + c),
                                      "huggingface", "read the maker's Hugging Face collection %s" % mc.group(1),
                                      None, "that collection is left out")
                if how != "done":
                    continue
                repos = [i.get("id") for i in col.get("items") or [] if i.get("type") == "model" and i.get("id")]
                match = None
                for rid in repos[:20]:
                    info, how = with_login(lambda r=rid: get_json("https://huggingface.co/api/models/%s?blobs=true" % r),
                                           "huggingface", "check whether %s holds this exact file" % rid, None,
                                           "that model in the collection is not checked")
                    if how == "done" and any(((s.get("lfs") or {}).get("sha256") == digest)
                                             for s in info.get("siblings") or []):
                        match = rid
                        break
                if not match:
                    _say("Developer's documentation: the Hugging Face collection %s lists %d models; none holds "
                         "this exact file, so it was left out" % (mc.group(1), len(repos)))
                    continue
                if hf_src == "huggingface.co/" + match:
                    _say("Developer's documentation: the Hugging Face collection %s lists %d models; the one with "
                         "this exact file is %s, already read above" % (mc.group(1), len(repos), match))
                    continue
                u = "https://huggingface.co/" + match          # read that model's own page below
                same_file.add(u)
                _say("Developer's documentation: in the Hugging Face collection %s, %s holds this exact file "
                     "- reading its page" % (mc.group(1), match))
            except Exception as e:
                _say("Developer's documentation: could not read the Hugging Face collection %s (%s)" % (u, e), False)
                continue
        try:
            got, how = with_login(lambda uu=u: read_doc(uu), _site_of(u) or "huggingface",
                                  "read the maker's documentation page %s" % u, None,
                                  "that documentation page is left out")
            if how != "done":
                failed.append("the maker's documentation page %s (the login was skipped)" % u)
                continue
            d_lines, d_src = got
            if not d_lines:
                raise ValueError("the page is empty")
            # the name check keeps out pages about something else; a page proved by fingerprint
            # to hold this exact file is about this model whatever words it uses
            # ... and a Civitai article written by the model's own maker is the maker's documentation even when it is
            # about the whole family (CyberRealistic Pony's maker links "Pony Prompting: Master Guide", 2026-11-10)
            by_maker = bool(civ.get("creator")) and ARTICLE_AUTHOR.get(u) == civ.get("creator")
            if u not in same_file and not by_maker and not about_model(d_lines, model_names(civ, name)):
                _say("Developer's documentation: skipped %s - it does not name this model" % d_src)
                continue
            D = facts_from(d_lines, d_src)
            n = 0
            for k in F:
                add = [x for x in D[k] if x[0] not in [t for t, _ in F[k]]][:3]
                F[k] = F[k] + add; n += len(add)
            all_lines += d_lines
            doc_srcs.append(d_src)
            ks_sources.append((d_lines, d_src))
            _say("Developer's documentation: read %s - %d new fact(s)" % (d_src, n))
        except Exception as e:
            _say("Developer's documentation: could not read %s (%s)" % (u, e), False)
            failed.append("the maker's documentation page %s (%s)" % (u, e))     # read by STEP 8b's stand-in check

    return {"civ": civ, "F": F, "all_lines": all_lines, "src": src, "hf_src": hf_src, "doc_srcs": doc_srcs,
            "ks_sources": ks_sources, "civ_html": civ_html}


def read_people_pictures(civ, for_9b):
    """Other people's pictures of this version, read once for STEP 9b's counts and STEP 8b's sizes.
    Returns (items, how): how "done", "alternative", "skip" (login popup), "error", or "none" (no Civitai version)."""
    if not civ.get("version_id"):
        return [], "none"
    JOB["progress"] = "reading other people's pictures on Civitai"
    try:
        items, how = with_login(
            lambda: version_pictures(civ["version_id"], civ.get("creator")), "civitai",
            "read other people's pictures of this model, to count their settings for the Make-the-picture box "
            "(STEP 9b) and their picture sizes for STEP 8b",
            ("the maker's first number and the first method the maker names (less accurate than what people "
             "actually use)") if for_9b else None,
            ("no Make-the-picture (STEP 9b) preset is made for this model, and STEP 8b's sizes leave out other "
             "people's pictures") if for_9b else "STEP 8b's sizes leave out other people's pictures")
        return (items or []), how
    except Exception as e:
        JOB["_people_error"] = str(e)
        _say("Other people's pictures: could not be read (%s)" % e, False)
        return [], "error"


def write_canvas(stem, rec):
    """Saves STEP 8b's sizes for a model - never over saved ones, with one exception: a saved stand-in (ComfyUI's
    own default, "substitute": true) gives way when real sizes are found later (user, 2026-11-08, Q132 = 1). A file
    changed with 8b's buttons is no stand-in any more, so it is kept."""
    p = os.path.join(CANVAS_STORE, _safe(stem) + ".json")
    if os.path.exists(p) and not rec.get("substitute"):
        try:
            with open(p, encoding="utf-8") as f:
                old = json.load(f)
        except Exception as e:
            return "kept the existing %s (it could not be read: %s - nothing overwritten)" % (os.path.relpath(p, USER), e)
        if isinstance(old, dict) and old.get("substitute"):
            tmp = p + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(rec, f, indent=2, ensure_ascii=False)
            os.replace(tmp, p)
            return "replaced the stand-in size (ComfyUI's own default) in %s with the sizes found" % os.path.relpath(p, USER)
    return write_new(CANVAS_STORE, stem, rec)


def canvas_substitute(stem, shown_name, sources, maker, people, version, on_civitai, on_hf, failed):
    """Q132's fourth explanation: no size found anywhere. ComfyUI's own default stands in - but only when every
    look-up answered; after a failed or skipped one, "nothing found" is not an answer, so nothing is saved (Q91)."""
    if failed:
        return ("8b picture sizes: none found, but these look-ups FAILED or were skipped, so the size cannot be called "
                "unknown yet: %s. Nothing saved for %s - press Add checkpoint/model again later and pick the same file."
                % ("; ".join(failed), shown_name))
    try:
        rec = canvas_sizes.substitute(shown_name, sources, maker, people, version, on_civitai, on_hf)
    except Exception as e:                                # ComfyUI's default could not be read - never guessed
        return "8b picture sizes: none found, and ComfyUI's own default size could not be read (%s) - nothing saved" % e
    rec = dict({"checkpoint": stem}, **rec)
    rec["sources"] = "; ".join([p for _, p in sources if p] + ["ComfyUI's Empty Latent Image box (its own default)"])
    rec["_saved"] = time.strftime("%Y-%m-%d %H:%M:%S")
    said = write_canvas(stem, rec)
    return ("8b picture sizes: none found - %s's %s size could not be determined, so ComfyUI's own default %s stands "
            "in - %s" % (shown_name, canvas_sizes.DEFAULT_WORDS, rec["default"].replace("x", " x "), said))


def read_maker_pictures(civ):
    """The maker's own example pictures of this version on Civitai, read ONCE for STEP 9b's settings (Q148, user
    2026-11-10) and STEP 8b's sizes. Returns (pictures, problem): problem is None, or why they could not be read."""
    if not (civ.get("version_id") and civ.get("creator")):
        return [], None
    JOB["progress"] = "reading the maker's example pictures on Civitai"
    try:
        maker, how = with_login(
            lambda: version_pictures(civ["version_id"], civ["creator"], pages=1, maker_only=True), "civitai",
            "read the maker's own example pictures of this model, for STEP 9b's settings and STEP 8b's picture sizes",
            None, "STEP 9b and 8b leave out the maker's example pictures")
        if how != "done":
            return [], "the maker's example pictures on Civitai (the login was skipped)"
        return maker or [], None
    except Exception as e:
        _say("The maker's example pictures: could not be read (%s)" % e, False)
        return [], "the maker's example pictures on Civitai (%s)" % e


def canvas_step(stem, shown_name, civ, ks_sources, people, people_how="done", failed=(), maker_read=None):
    """STEP 8b's picture sizes for this model (canvas_sizes.py), written as its 8b presets - never over saved ones.
    people_how: how other people's pictures were read (read_people_pictures); failed: gather's failed look-ups;
    maker_read: (pictures, problem) from read_maker_pictures, already read for 9b (read here when not given)."""
    failed = list(failed)
    if civ.get("version_id") and people_how not in ("done", "none"):
        failed.append("other people's pictures on Civitai (%s)" % {
            "error": "the look-up failed", "skip": "the login was skipped",
            "alternative": "the less accurate way was chosen"}.get(people_how, people_how))
    maker, problem = maker_read if maker_read is not None else read_maker_pictures(civ)
    if problem:
        failed.append(problem)
    version = ("version " + civ["version"]) if civ.get("version") else shown_name
    rec = canvas_sizes.build(shown_name, ks_sources, maker, people, version)
    if not rec:
        return canvas_substitute(stem, shown_name, ks_sources, maker, people, version, bool(civ.get("found")),
                                 any(str(p).startswith("huggingface.co/") for _, p in ks_sources), failed)
    rec = dict({"checkpoint": stem}, **rec)
    pages = [p for _, p in ks_sources if p]
    rec["sources"] = "; ".join(pages + (["Civitai pictures of %s %s" % (civ.get("model") or shown_name, version)]
                                        if civ.get("version_id") else []))
    rec["_saved"] = time.strftime("%Y-%m-%d %H:%M:%S")
    c = rec["counted"]
    said = write_canvas(stem, rec)
    return ("8b picture sizes: %d found, default/preferred/commonly used %s (the maker's pictures: %d of %d traced; "
            "other people's: %d of %d) - %s" % (len(rec["sizes"]), rec["default"].replace("x", " x "),
                                                 c["maker_pictures_traced"], c["maker_pictures_read"],
                                                 c["people_pictures_traced"], c["people_pictures_read"], said))


def run_job(path=None):
    """path: given = that file goes through the same steps without the Windows file box (a script, or a download made
    while the user was away - user, 2026-11-19); not given = the file box, as the button does."""
    try:
        JOB.update(state="picking", steps=[], progress="", report=None, started=time.time())
        if path:
            _say("File given by its path (no file box): %s" % path)
        else:
            _say("Opening the Windows file box on this PC - pick a .safetensors model file.")
            path = pick_file()
        if not path:
            _say("No file picked - nothing done.", False); JOB["state"] = "done"; return
        path = os.path.normpath(path); name = os.path.basename(path)
        _say("Picked: %s (%.2f GB)" % (path, os.path.getsize(path) / 1e9))
        JOB["state"] = "checking"
        if not name.lower().endswith(".safetensors"):
            _say("Refused: only .safetensors files are accepted. The file was not moved.", False); JOB["state"] = "done"; return
        ok, why = sdxl_check(path)
        if not ok:
            # a split model part (the main model, its word-reader or its picture decoder, e.g. Qwen-Image 2.1) goes
            # into ComfyUI's own folder for that part (user, 2026-11-19, plan D3)
            part = split_part_kind(path)
            if part:
                _say("Not a whole SDXL checkpoint (%s) - it is a split model part: %s." % (why, PART_WORDS[part]))
                add_split_part(path, name, part)
                JOB["state"] = "done"; return
        _say(("SDXL check: " if ok else "Refused - ") + why + ("" if ok else ". The file was not moved."), ok)
        if not ok:
            JOB["state"] = "done"; return
        dest_dir = checkpoint_folder()
        if not dest_dir:
            _say("Refused: the 'Stable-diffusion' checkpoint folder from extra_model_paths.yaml was not found.", False)
            JOB["state"] = "done"; return
        dest = os.path.join(dest_dir, name)
        if os.path.normcase(os.path.abspath(path)) != os.path.normcase(os.path.abspath(dest)):
            if os.path.exists(dest):
                _say("Refused: a model named %s is already in %s. Nothing was moved." % (name, dest_dir), False)
                JOB["state"] = "done"; return
            JOB["state"] = "moving"; JOB["progress"] = "moving the file"
            shutil.move(path, dest)
            _say("Moved to %s" % dest)
        else:
            _say("Already in the checkpoint folder - not moved.")
        try:
            folder_paths.filename_list_cache.pop("checkpoints", None)     # make 1c list it now
        except Exception:
            pass
        JOB["state"] = "fingerprint"
        digest = sha256(dest)
        _say("SHA256 fingerprint: %s" % digest)

        gather_failed = []
        g = gather(name, digest, failed_out=gather_failed)
        if g is None:
            # never write "not found" entries: they would block a later retry (nothing is ever overwritten). The one
            # exception is STEP 8b's stand-in size, which a later Add checkpoint/model replaces (user, 2026-11-08, Q132)
            _say("Nothing found on Civitai or Hugging Face - no description or hints written. The model is in 1c; "
                 "fill its boxes with EDIT, or press Add checkpoint/model again later to retry the lookup.", False)
            shown = re.sub(r"\.safetensors$", "", name, flags=re.I)
            sub = canvas_substitute(name, shown, [], [], [], shown, False, False, gather_failed)
            _say(sub, "stands in" in sub)
            JOB["report"] = {"model": name, "civitai": {"found": False}, "huggingface": "", "written": [sub]}
            JOB["state"] = "done"; return
        civ, F, all_lines, src, hf_src = g["civ"], g["F"], g["all_lines"], g["src"], g["hf_src"]
        doc_srcs, ks_sources = g["doc_srcs"], g["ks_sources"]

        # an older or newer version of this model already installed? (user, 2026-11-19, plan D1/D4)
        mv = _mv()
        new_v = {"name": name, "kind": "checkpoints", "model_id": civ.get("model_id"), "version_id": civ.get("version_id"),
                 "version": civ.get("version"), "published": civ.get("published"), "sha256": digest}
        older, newer = mv.split_versions(new_v, mv.checkpoint_entries(exclude=name)) if civ.get("found") else ([], [])
        if civ.get("found") and not older and not newer:
            _say("Other versions: none of this model's other versions is installed (checked by Civitai's model number).")
        to_remove = mv.offer_removal(JOB, _say, "model", mv.describe(new_v), older, newer)

        stem = name
        sources = "; ".join(x for x in [src, hf_src] + doc_srcs if x) or "nothing found on Civitai or Hugging Face"
        base = (civ.get("base") or "")
        dan = next((v for k, v in DANBOORU_BASES.items() if k in base.lower()), None)
        level = next((lab for bit, lab in LEVELS if (civ.get("nsfwLevel") or 0) & bit), None)

        written = []
        read_pages = "; ".join(x for x in [src, hf_src] + doc_srcs if x) or "no page"
        none_said = "nothing found for this row on the pages read (%s)" % read_pages
        written.append(write_new(os.path.join(USER, "checkpoint_description"), stem, {
            "checkpoint": stem,
            "based": ("Civitai lists: %s. The maker's own words on it: not checked." % base) if base else "not found on Civitai",
            "what": ("Base model on Civitai: %s. Civitai tags: %s" % (base or "not given", ", ".join(civ.get("tags") or []) or "none"))
                    if civ.get("found") else "not found on Civitai",
            "adult": "; ".join('"%s"' % t for t, _ in F["adult"]) or "Maker does not say",
            "language": "; ".join('"%s"' % t for t, _ in F["style"]) or "Not stated by the maker",
            # the maker's name, version, Civitai numbers and publish date, shown in "What it is" (user, 2026-11-10)
            "civitai": {k: civ.get(k) for k in ("creator", "model", "version", "model_id", "version_id", "published")}
                       if civ.get("found") else {},
            # each row's own source, shown at the end of its row (user, 2026-11-10)
            "row_sources": {"based": src or "not on Civitai", "what": src or "not on Civitai",
                            "adult": "; ".join(_uniq(s for _, s in F["adult"])) or none_said,
                            "language": "; ".join(_uniq(s for _, s in F["style"])) or none_said},
            "sources": sources + " (added by the Add model button %s)" % time.strftime("%Y-%m-%d")}))
        # 5b. the Make-the-picture preset from the maker's own words (user, 2026-10-04)
        ks = ks_from_text.read_settings(ks_sources, "%s %s" % (civ.get("version") or "", name))
        # a range or a choice -> count other people's pictures of this version (user, 2026-10-04, answer 1)
        needs_count = (len(ks["choices"]) > 1 or len(ks["sched_choices"]) > 1 or any(
            ks["found"][k] and ("list" in ks["found"][k][2][2] or ks["found"][k][2][2].get("lo") != ks["found"][k][2][2].get("hi"))
            for k in ("steps", "cfg")))
        make_preset = True
        # other people's pictures, read once: their settings for 9b, their sizes for 8b (user, 2026-11-08)
        people, how = read_people_pictures(civ, needs_count)
        if needs_count and civ.get("version_id"):
            try:
                if how == "error":
                    raise RuntimeError(JOB.get("_people_error", "the pictures could not be read"))
                if how == "done":
                    ks_from_text.apply_community(ks, [it.get("meta") or {} for it in people],
                                                 "civitai.red pictures of version %s" % civ["version_id"])
                    _say("Other people's pictures: %d read, %d with settings - used for the maker's ranges and choices"
                         % (ks["community"]["pictures"], ks["community"]["with_settings"]))
                elif how == "alternative":
                    ks["community"] = {"error": "Civitai wanted a login; the less accurate way was chosen"}
                else:
                    make_preset = False
            except Exception as e:
                ks["community"] = {"error": str(e)}
                _say("Other people's pictures: could not be read (%s) - first number / first one named used" % e, False)
        # a setting the maker's words do not name: the maker's own example pictures (user, 2026-11-10, Q148 = 1)
        maker_read = read_maker_pictures(civ)
        if maker_read[0]:
            ks_from_text.apply_maker_pictures(ks, [it.get("meta") or {} for it in maker_read[0]],
                                              "the maker's own example pictures of version %s on Civitai"
                                              % civ.get("version_id"))
            if ks["maker_pics"]["keys"]:
                _say("The maker's example pictures: %d read, %d with settings - used for %s, which the maker's words "
                     "do not name" % (ks["maker_pics"]["pictures"], ks["maker_pics"]["with_settings"],
                                      ", ".join(ks["maker_pics"]["keys"])))
        shown_name = civ.get("model") or re.sub(r"\.safetensors$", "", name, flags=re.I)
        ks_rows = ks_from_text.plain_rows(ks, shown_name) if make_preset else [
            "STEP 9b settings: not set for you | This step needed a Civitai login and was skipped. So nothing is "
            "put into STEP 9b (the box that makes the picture) when you pick %s. If you want good settings, then "
            "set STEP 9b's steps, CFG, method and schedule by hand." % shown_name]
        trig = [(w, src) for w in civ.get("trained") or []]
        dan_row = ("Uses Danbooru tags? | Yes. Its base model on Civitai is %s, a family that learned from Danbooru "
                   "tags: short standard words for what is in a picture, like \"1girl\" or \"long hair\"." % dan) if dan else None
        none_found = "None found on the pages of the people who made %s." % shown_name
        hints = {
            "checkpoint": stem,
            "7c": "\n".join(x for x in [
                ("Trigger words listed on Civitai | " + ", ".join(w for w, _ in trig) + ". A trigger word switches on "
                 "what the model was trained for; put it in your prompt.") if trig else
                ("Trigger words listed on Civitai | None. %s needs no special word to work." % shown_name),
                maker_rows("Starting words from the makers", F["starting"], shown_name, none_found)] if x),
            "7d": "\n".join(x for x in [maker_rows("How to write (from the makers)", F["style"], shown_name, none_found),
                                        dan_row,
                                        # STEP 7f's own kind of advice (Q142 = 4): camera, framing, light and scene
                                        maker_rows("Camera, framing, light and scene from the makers", F["camera"],
                                                   shown_name, none_found),
                                        maker_rows("Settings from the makers", F["settings"], shown_name, none_found)]
                            + ks_rows if x),
            "7e": "\n".join(x for x in [maker_rows("Body and face words from the makers", F["body"], shown_name,
                                                   none_found), dan_row] if x),
            # STEP 7g Actions and poses hints (user, 2026-11-09, Q142 = 4); "None found ..." says when the makers
            # say nothing about actions and poses
            "actions": "\n".join(x for x in [maker_rows("Actions and poses from the makers", F["actions"], shown_name,
                                                        none_found), dan_row] if x),
            # 7f Don't-want Prompt hints (user, 2026-10-03): the maker's don't-want advice
            "7f": maker_rows("Don't-want words from the makers", F["negative"], shown_name, none_found),
            "sources": sources,
            # each chart's own sources, shown as the last row of that chart (user, 2026-11-10); the 9b rows in "7d"
            # carry their own "(Source: ...)"
            "part_sources": {
                "7c": "; ".join(_uniq(([src] if trig else []) + [s for _, s in F["starting"]])) or none_said,
                "7d": "; ".join(_uniq([s for k in ("style", "camera", "settings") for _, s in F[k]]
                                      + ([src] if dan else []))) or none_said,
                "7e": "; ".join(_uniq([s for _, s in F["body"]] + ([src] if dan else []))) or none_said,
                "actions": "; ".join(_uniq([s for _, s in F["actions"]] + ([src] if dan else []))) or none_said,
                "7f": "; ".join(_uniq(s for _, s in F["negative"])) or none_said,
            },
        }
        written.append(write_new(os.path.join(USER, "checkpoint_hints"), stem, hints))
        # the 9b preset itself, and 9b's MAKER'S SETTINGS text (never over an existing one)
        kv = ks["values"]
        # the maker's example pictures, kept per picture (user, 2026-11-10); a failed read keeps nothing, so the boxes
        # never say "no pictures" when the pictures were not read
        pics_rec = {} if (maker_read[1] or not civ.get("version_id")) else {
            "maker_pictures": maker_pictures_record(civ, shown_name, maker_read[0])}
        said = [k for k in ("sampler_name", "scheduler", "steps", "cfg") if ks["found"][k]]
        pics = [k for k in ("sampler_name", "scheduler", "steps", "cfg")
                if not ks["found"][k] and k in (ks.get("maker_pics") or {}).get("keys", {})]
        left = [k for k in ("sampler_name", "scheduler", "steps", "cfg") if not ks["found"][k] and k not in pics]
        if make_preset:
            written.append(write_new(KS_PRESETS, re.sub(r"\.safetensors$", "", stem, flags=re.I), {
                "node": "KSampler", "model": stem, "values": kv, "_saved": time.strftime("%Y-%m-%d %H:%M:%S")}))
            ks_head = "Preset | %s / %s / %s steps / CFG %s" % (kv["sampler_name"], kv["scheduler"], kv["steps"], kv["cfg"])
            written.append(write_new(os.path.join(USER, "checkpoint_settings"), stem, dict({
                "checkpoint": stem, "preset": kv, "sources": sources, "text": "\n".join([ks_head] + ks_rows)},
                **pics_rec)))
            written.append("9b preset: %s / %s / %s steps / CFG %s - from the maker's words: %s; from the maker's example "
                           "pictures: %s; old 9b setting (named nowhere): %s"
                           % (kv["sampler_name"], kv["scheduler"], kv["steps"], kv["cfg"], ", ".join(said) or "nothing",
                              ", ".join(pics) or "nothing", ", ".join(left) or "nothing"))
        else:
            written.append("9b preset: not made - the step was skipped in the login popup")
            # 9b's MAKER'S SETTINGS still says why, and still shows the maker's example pictures (user, 2026-11-10)
            written.append(write_new(os.path.join(USER, "checkpoint_settings"), stem, dict({
                "checkpoint": stem, "preset": None, "sources": sources, "text": "\n".join(ks_rows)}, **pics_rec)))
        written.append(canvas_step(stem, shown_name, civ, ks_sources, people, how, gather_failed, maker_read))
        # STEP 7c / 7d keyword lists (user, 2026-11-10, Q147 = 1): links are looked for in the maker's Civitai text
        # (with its web links) and in every page read above
        _state("keywords", "looking for the list of words the model learned")
        kw_family = "pony" if dan == "Pony" else "illustrious" if dan in ("Illustrious", "NoobAI") else ""
        written.append(keywords.keyword_step(os.path.join(USER, "checkpoint_keywords"), stem, shown_name, civ,
                                             list(g.get("civ_html") or []) + ["\n".join(all_lines)], kw_family,
                                             get_json, get_text, _say))
        # any score word the maker recommends (was: only a chain starting score_9 - missed bigASP's
        # "score_7_up", user 2026-10-03 answer 1), read from the full text of every page read
        starting_words, said, said_page = front_words_src(ks_sources)
        if starting_words:
            # "source" = the page the words were found on (shown in the 7e hints, user 2026-11-10)
            written.append(write_new(os.path.join(USER, "checkpoint_prefix"), stem,
                                     {"checkpoint": stem, "starting_words": starting_words,
                                      "source": said_page or sources, "maker_says": said[:400]}))
        else:
            written.append("7e starting words: not written - the maker recommends no score words")
        maker_neg, neg_page, neg_line = maker_dont_want_src(F)
        if maker_neg:
            # the model's own list (STEP 7h Negative Summary Signal) holds only the maker's words; the people words
            # belong in the Don't-want box, so they stay in its shelf preset (user, 2026-10-30, Q38)
            neg_text, dropped = merge_dont_want("", maker_neg)
            shelf_text, dropped_shelf = merge_dont_want(PEOPLE_WORDS, maker_neg)
            both = dropped + [d for d in dropped_shelf if d not in dropped]
            if both:
                written.append("Don't-want: %d duplicate or near-duplicate word(s) - the old one lost: %s" % (
                    len(both), "; ".join('"%s" (kept "%s")' % d for d in both)))
            else:
                written.append("Don't-want: no duplicate or near-duplicate words found")
            # "source" / "maker_says": where the words came from, shown in the 7j hints (user, 2026-11-10)
            written.append(write_new(os.path.join(USER, "checkpoint_negative"), stem,
                                     {"checkpoint": stem, "negative": neg_text, "source": neg_page or sources,
                                      "maker_says": neg_line[:400]}))
            # STEP 7 presets are named by family, not model (user, 2026-11-07, Q118 = 3, Q120 = 2, Q121 = 2):
            # rf_<plainSDXL|Pony|Illustrious>_family_general_NN, NN the next free number
            fam = preset_family(stem, civ.get("base"))
            if fam:
                written.append(add_negative_preset(next_family_name("rf_%s_family_general" % fam), shelf_text))
            else:
                written.append("7j don't-want preset: not written - the model's family (plainSDXL, Pony or Illustrious) "
                               "is not known, and STEP 7 presets are named and shown by family")
        else:
            written.append("Don't-want text: not written - no negative prompt found on the maker's pages")
        for w in written:
            _say(w)
        for old in to_remove:
            replace_old_version(old, new_v)
        JOB["report"] = {"model": stem, "civitai": civ, "huggingface": hf_src, "written": written}
        _say("Done. Pick %s in 1c with - / +, check the hints, and tidy them with EDIT." % stem)
        JOB["state"] = "done"
    except Exception as e:
        log.exception("[Freedom] Add model failed")
        _say("Stopped by an error: %s" % e, False)
        JOB["state"] = "done"
    finally:
        JOB["progress"] = ""


# ----------------------------------------------------------------------------- #
# Automatic word look-up (user, 2026-10-30, Q41 = 1 and Q44 = 1): when the workflow opens and when STEP 1c's
# model changes, the page asks here. A model with NO saved words - no starting words (checkpoint_prefix) and no
# don't-want words (checkpoint_negative) - that has not been looked up yet gets the same look-up as Add model
# (gather above), and only its front and back words are written, never over anything saved. No popups: a step
# that needs a login is skipped and named. The result is kept in user/default/checkpoint_words_lookup/<model>.json
# with the file's size and date, so it runs once per file (a replaced file is looked up again). A look-up that
# fails on the network keeps no record, so the next model change tries again.
# ----------------------------------------------------------------------------- #
LOOKUP_STORE = os.path.join(USER, "checkpoint_words_lookup")
AUTO = {}                          # model -> {"state", "steps", "result", "when"}
_AUTO_LOCK = threading.Lock()


def _has_words(name):
    return any(os.path.exists(os.path.join(USER, d, _safe(name) + ".json"))
               for d in ("checkpoint_prefix", "checkpoint_negative"))


def _stamp(path):
    try:
        st = os.stat(path)
        return {"size": st.st_size, "mtime": int(st.st_mtime)}
    except OSError:
        return {}


def _lookup_record(name):
    try:
        with open(os.path.join(LOOKUP_STORE, _safe(name) + ".json"), encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def words_status(name):
    """What the STEP 7e WATCHER shows about the automatic look-up for this model."""
    with _AUTO_LOCK:
        live = dict(AUTO.get(name) or {})
    if live:
        return {"model": name, **live}
    rec = _lookup_record(name)
    if rec:
        return {"model": name, "state": "done", "result": rec.get("result", ""), "when": rec.get("checked", "")}
    return {"model": name, "state": "has words" if _has_words(name) else "not looked up"}


def auto_words(name):
    """Start the look-up for this model when it needs one. Returns words_status(name)."""
    path = folder_paths.get_full_path("checkpoints", name) if name else None
    if not path:
        return {"model": name, "state": "unknown model"}
    rec = _lookup_record(name)
    stamp = _stamp(path)
    if _has_words(name) or (rec and rec.get("size") == stamp.get("size") and rec.get("mtime") == stamp.get("mtime")):
        return words_status(name)
    with _AUTO_LOCK:
        if (AUTO.get(name) or {}).get("state") == "looking up":
            return words_status(name)
        AUTO[name] = {"state": "looking up", "when": time.strftime("%H:%M:%S")}
    threading.Thread(target=_auto_job, args=(name, path, stamp), daemon=True, name="freedom-auto-words").start()
    return words_status(name)


def _auto_job(name, path, stamp):
    _T.auto = []
    result, keep = "", True
    try:
        _say("Looking up %s's front and back words (it has none saved)" % name)
        digest = sha256(path)
        g = gather(name, digest, strict=True)
        if g is None:
            result = "nothing found on Civitai or Hugging Face - fill its words with Edit model text"
        else:
            # the page each was found on, shown in the 7e / 7j hints (user, 2026-11-10)
            front, said, front_page = front_words_src(g["ks_sources"])
            back, back_page, back_line = maker_dont_want_src(g["F"])
            got = []
            if front:
                got.append("front words: " + write_new(os.path.join(USER, "checkpoint_prefix"), name, {
                    "checkpoint": name, "starting_words": front, "source": front_page or g["src"] or g["hf_src"],
                    "maker_says": said[:400], "added": "automatic look-up %s" % time.strftime("%Y-%m-%d")}))
            else:
                got.append("front words: the maker recommends none")
            if back:
                neg_text, _ = merge_dont_want("", back)
                got.append("back words: " + write_new(os.path.join(USER, "checkpoint_negative"), name, {
                    "checkpoint": name, "negative": neg_text, "source": back_page or g["src"] or g["hf_src"],
                    "maker_says": back_line[:400], "added": "automatic look-up %s" % time.strftime("%Y-%m-%d")}))
            else:
                got.append("back words: the maker gives none")
            result = "; ".join(got)
    except LookupFailed as e:                          # not an answer: nothing saved, asked again (Q91 = 1)
        keep = False
        result = "look-up FAILED (%s) - nothing saved, it will try again at the next model change" % e
        log.warning("[Freedom] Automatic word look-up for %s: %s", name, result)
    except Exception as e:
        keep = False                                   # a network or file error: try again next time
        result = "stopped by an error (%s) - it will try again at the next model change" % e
        log.exception("[Freedom] Automatic word look-up failed for %s", name)
    steps = _T.auto
    _T.auto = None
    if keep:
        os.makedirs(LOOKUP_STORE, exist_ok=True)
        with open(os.path.join(LOOKUP_STORE, _safe(name) + ".json"), "w", encoding="utf-8") as f:
            json.dump({"checkpoint": name, "checked": time.strftime("%Y-%m-%d %H:%M"), **stamp,
                       "result": result, "steps": steps}, f, indent=2, ensure_ascii=False)
    log.info("[Freedom] Automatic word look-up for %s: %s", name, result)
    with _AUTO_LOCK:
        AUTO[name] = {"state": "done", "result": result, "when": time.strftime("%H:%M:%S"), "steps": steps}


# ----------------------------------------------------------------------------- #
# One-off backfill (user, 2026-11-10: "If there is data, it's supposed to go somewhere!"). The models added before
# that day have saved files without the new pieces. backfill(names) runs the same look-up as Add model (gather, by
# the file's SHA256 fingerprint) and the same read of the maker's example pictures, then ADDS a piece only where the
# file does not have it yet - no saved value and no edit of the user's is ever changed:
#   checkpoint_description "civitai"          the maker's name, version, Civitai numbers, publish date (1c)
#   checkpoint_settings    "maker_pictures"   the maker's example pictures (7e / 7j hints, 9b)
#   checkpoint_prefix      "source", "maker_says"  only when the saved front words are exactly the maker's
#   checkpoint_negative    "source", "maker_says"  only when the saved don't-want words are exactly the maker's
# Words that differ from the maker's may be the user's own, so they get no source. The rows and the hints charts keep
# their old text; their "sources" line is shown from the file's own "sources". Three answers (user, 2026-11-04,
# Q91 = 1): when any look-up FAILED or was skipped (a login), nothing at all is written for that model.
# ----------------------------------------------------------------------------- #
def _phrases(text):
    return [x.strip() for x in str(text or "").split(",") if x.strip()]


def _add_missing(folder, name, pieces):
    """Adds each piece whose key the saved file does not have. Returns (added keys, problem)."""
    p = os.path.join(USER, folder, _safe(name) + ".json")
    if not os.path.isfile(p):
        return [], "no saved file"
    try:
        with open(p, encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        return [], "could not be read (%s) - nothing changed" % e
    if not isinstance(data, dict):
        return [], "is not a saved entry - nothing changed"
    added = [k for k in pieces if k not in data]
    if not added:
        return [], None
    for k in added:
        data[k] = pieces[k]
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    os.replace(tmp, p)
    return added, None


def _read_saved(folder, name):
    try:
        with open(os.path.join(USER, folder, _safe(name) + ".json"), encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else None
    except Exception:
        return None


def backfill_one(name):
    """The new pieces for one installed model. Returns {"model", "result", "added": {file: [keys]}, "notes", "steps"}."""
    out = {"model": name, "added": {}, "notes": [], "steps": []}
    path = folder_paths.get_full_path("checkpoints", name)
    if not path:
        out["result"] = "not in ComfyUI's checkpoint list - nothing done"
        return out
    _T.auto = []                                          # no popups; the steps are kept for the report
    try:
        stamp = _stamp(path)
        fam = _read_saved("model_family", name) or {}
        if fam.get("sha256") and fam.get("size") == stamp.get("size") and fam.get("mtime") == stamp.get("mtime"):
            digest = fam["sha256"]                         # the LoRA check's stored fingerprint of this same file
        else:
            digest = sha256(path)
        failed = []
        g = gather(name, digest, strict=True, failed_out=failed)
        if failed:
            raise LookupFailed("; ".join(failed))
        if g is None:
            out["result"] = "not on Civitai or Hugging Face (both answered) - nothing to add"
            return out
        civ = g["civ"]
        pics, problem = read_maker_pictures(civ) if civ.get("version_id") else ([], None)
        if problem:
            raise LookupFailed(problem)
        shown = civ.get("model") or re.sub(r"\.safetensors$", "", name, flags=re.I)
        todo = []
        if civ.get("found"):
            todo.append(("checkpoint_description", {"civitai": {k: civ.get(k) for k in (
                "creator", "model", "version", "model_id", "version_id", "published")}}))
        if civ.get("version_id"):
            todo.append(("checkpoint_settings", {"maker_pictures": maker_pictures_record(civ, shown, pics)}))
        front, said, front_page = front_words_src(g["ks_sources"])
        saved = _read_saved("checkpoint_prefix", name)
        if saved is not None and "source" not in saved:
            if front and _phrases(saved.get("starting_words")) == _phrases(front):
                todo.append(("checkpoint_prefix", {"source": front_page or g["src"], "maker_says": said[:400]}))
            else:
                out["notes"].append("7e front words: no source added - the saved words (%s) are not the words the "
                                    "maker recommends (%s), so they may be your own"
                                    % (saved.get("starting_words") or "none", front or "the maker recommends none"))
        back, back_page, back_line = maker_dont_want_src(g["F"])
        saved = _read_saved("checkpoint_negative", name)
        if saved is not None and "source" not in saved:
            if back and _phrases(saved.get("negative")) == _phrases(merge_dont_want("", back)[0]):
                todo.append(("checkpoint_negative", {"source": back_page or g["src"], "maker_says": back_line[:400]}))
            else:
                out["notes"].append("7i don't-want words: no source added - the saved words are not the maker's own "
                                    "list as found now (%s), so they may be your own"
                                    % ("the maker's: " + back[:120] if back else "the maker gives none"))
        for folder, pieces in todo:
            added, why = _add_missing(folder, name, pieces)
            if added:
                out["added"][folder] = added
            elif why:
                out["notes"].append("%s: %s" % (folder, why))
        out["result"] = "done"
        out["pictures"] = len(pics)
        out["pictures_with_settings"] = sum(1 for it in pics if isinstance(it.get("meta"), dict) and it.get("meta"))
    except LookupFailed as e:
        out["result"] = "look-up FAILED (%s) - nothing written for this model" % e
        out["added"] = {}
    finally:
        out["steps"] = _T.auto
        _T.auto = None
    return out


def backfill(names=None):
    """The one-off backfill for the installed models (all of 1c's list when names is None)."""
    return [backfill_one(n) for n in (names or folder_paths.get_filename_list("checkpoints"))]


# ----------------------------------------------------------------------------- #
# Versions and split model parts (user, 2026-11-19; logs/add_button_versions_2026-11-19/PLAN.md)
# ----------------------------------------------------------------------------- #
def _mv():
    """The shared version helper (freedom_folder_inspector/model_versions.py), loaded once by its file path."""
    import sys
    m = sys.modules.get("freedom_model_versions")
    if m is None:
        import importlib.util
        p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "freedom_folder_inspector",
                         "model_versions.py")
        spec = importlib.util.spec_from_file_location("freedom_model_versions", p)
        m = importlib.util.module_from_spec(spec)
        sys.modules["freedom_model_versions"] = m
        spec.loader.exec_module(m)
    return m


def _inspect():
    import sys
    m = sys.modules.get("freedom_model_inspect")
    if m is None:
        import importlib.util
        p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "freedom_folder_inspector",
                         "model_inspect.py")
        spec = importlib.util.spec_from_file_location("freedom_model_inspect", p)
        m = importlib.util.module_from_spec(spec)
        sys.modules["freedom_model_inspect"] = m
        spec.loader.exec_module(m)
    return m


PART_FOLDERS = {"diffusion_models": "diffusion_models", "clip": "text_encoders", "vae": "vae"}
PART_WORDS = {"diffusion_models": "the main model (diffusion model) without its word-reader or picture decoder",
              "clip": "a word-reader (text encoder)", "vae": "a picture decoder (VAE)"}


def split_part_kind(path):
    try:
        k = _inspect().inspect_file(path).get("kind")
    except Exception:
        return None
    return k if k in PART_FOLDERS else None


def add_split_part(path, name, part):
    """Move a split part into ComfyUI's folder for it, find its maker's page by fingerprint, check for other
    versions, and keep a record in user/default/model_info/<file>.json. The SDXL-only steps are skipped."""
    mv = _mv()
    folder = PART_FOLDERS[part]
    rep = _inspect().inspect_file(path)
    dirs = [os.path.normpath(d) for d in folder_paths.get_folder_paths(folder)]
    here = os.path.normcase(os.path.dirname(os.path.abspath(path)))
    if any(os.path.normcase(d) == here for d in dirs):
        dest = path
        _say("Already in the folder %s - not moved." % os.path.dirname(path))
    else:
        repo_models = os.path.normcase(os.path.join(os.path.dirname(USER), "..", "models"))
        target = next((d for d in dirs if os.path.normcase(d).startswith(os.path.normcase(os.path.abspath(repo_models)))),
                      dirs[0] if dirs else None)
        if not target:
            _say("Refused: ComfyUI has no %s folder. The file was not moved." % folder, False); return
        dest = os.path.join(target, name)
        if os.path.exists(dest):
            _say("Refused: a file named %s is already in %s. Nothing was moved." % (name, target), False); return
        JOB["state"] = "moving"
        shutil.move(path, dest)
        _say("Moved to %s" % dest)
    try:
        folder_paths.filename_list_cache.pop(folder, None)
    except Exception:
        pass
    JOB["state"] = "fingerprint"
    digest = sha256(dest)
    _say("SHA256 fingerprint: %s" % digest)
    rec = {"file": name, "kind": folder, "part": PART_WORDS[part], "base": rep.get("base"), "sha256": digest,
           "size": os.path.getsize(dest), "checked": time.strftime("%Y-%m-%d %H:%M")}
    JOB["state"] = "looking up"
    try:
        c = mv.civitai_by_hash(digest)
    except Exception as e:
        c = None
        _say("Civitai look-up FAILED (%s) - asked again at the next Add." % e, False)
    else:
        _say("Civitai: %s" % ("%s, version %s, model %s" % (c["model"], c["version"], c["model_id"]) if c
                              else "not there (Civitai answered: no file with this fingerprint)"), True)
    if c:
        rec.update(model_id=c["model_id"], version_id=c["version_id"], version=c["version"], model=c["model"],
                   published=c["published"], source="civitai.com/models/%s (%s)" % (c["model_id"], c["version"]))
    known = [e.get("hf_repo") for e in mv.checkpoint_entries() if e.get("hf_repo")]
    try:
        h = mv.hf_find(os.path.splitext(name)[0], digest, rep.get("base") or "", known)
    except Exception as e:
        h = None
        _say("Hugging Face look-up FAILED (%s) - asked again at the next Add." % e, False)
    else:
        _say("Hugging Face: %s" % ("same file found at huggingface.co/%s/blob/main/%s (last changed %s, \"%s\")"
                                    % (h["repo"], h["path"], h["date"][:10], h["title"]) if h
                                    else "no repo found holding a file with this fingerprint"))
    if h:
        rec.update(hf_repo=h["repo"], hf_path=h["path"], hf_commit=h["commit"], hf_date=h["date"],
                   source=(rec.get("source", "") + "; " if rec.get("source") else "") +
                   "huggingface.co/%s/blob/main/%s" % (h["repo"], h["path"]))
    new_v = dict(rec, name=name)
    older, newer = mv.split_versions(new_v, mv.checkpoint_entries(exclude=name)) if (c or h) else ([], [])
    if (c or h) and not older and not newer:
        _say("Other versions: none installed (checked by %s)." % ("Civitai's model number" if c else
                                                                    "the same file in the same Hugging Face repo"))
    to_remove = mv.offer_removal(JOB, _say, "model part", mv.describe(new_v), older, newer)
    p = os.path.join(mv.INFO_STORE, _safe(name) + ".json")
    old_rec = mv.read_json(p)
    if old_rec and old_rec.get("description"):     # the description its loader box shows (web/part_description.js)
        rec["description"] = old_rec["description"]
    mv.write_json(p, rec)
    _say("Record %s %s." % ("updated:" if old_rec else "written:", p))
    for old in to_remove:
        replace_old_version(old, new_v)
    _say("Done. %s is ready in ComfyUI's %s box. The SDXL steps (starting words, hints, picture sizes, 9b preset) do "
         "not apply to a split part and were skipped." %
         (name, {"diffusion_models": "Load Diffusion Model", "text_encoders": "Load CLIP",
                 "vae": "Load VAE"}[folder]))


def replace_old_version(old, new_v):
    """D5: carry the old version's information over, point saved files at the new name, then the old file and its
    records go to the Recycle Bin."""
    mv = _mv()
    oname, nname = old["name"], new_v["name"]
    _say("Replacing the older version %s with %s." % (oname, nname))
    try:
        notes, where = mv.update_notes(old, new_v)
        _say("The maker's update notes: %s" % (("read from %s (%d characters)" % (where, len(notes))) if notes
                                               else "none written between the two versions"))
    except Exception as e:
        notes = ""
        _say("The maker's update notes could not be read (%s) - nothing is left out for being removed; every old "
             "fact the new version lacks is kept." % e, False)
    if old.get("kind") in PART_FOLDERS.values():
        op, np_ = (os.path.join(mv.INFO_STORE, _safe(n) + ".json") for n in (oname, nname))
        o, n = mv.read_json(op), mv.read_json(np_)
        if o is not None and n is not None:
            m = mv.merge_record(o, n, notes, oname, nname, name_key="file", say=_say)
            m.pop("note", None)
            if m != n:
                mv.write_json(np_, m)
                _say("Record merged: %s" % (m.get("carried_over_from") or "nothing missing in the new version"))
        files = [f for f in [folder_paths.get_full_path(old["kind"], oname),
                             os.path.join(mv.INFO_STORE, _safe(oname) + ".json")] if f and os.path.isfile(f)]
    else:
        for d in DATA_DIRS:
            if d in ("model_family", "checkpoint_words_lookup"):     # made again by the automatic check
                continue
            op, np_ = (os.path.join(USER, d, _safe(n) + ".json") for n in (oname, nname))
            o, n = mv.read_json(op), mv.read_json(np_)
            if o is None:
                continue
            user_made = d in ("checkpoint_prefix", "checkpoint_negative") and not (o.get("source") or o.get("sources"))
            if d == "canvas_sizes" and n is not None and o.get("_changed"):
                have = {(s.get("w"), s.get("h")) for s in n.get("sizes") or []}
                mine = [s for s in o.get("sizes") or [] if (s.get("w"), s.get("h")) not in have]
                m = dict(n, sizes=(n.get("sizes") or []) + [dict(s, default=False) for s in mine])
                if mine:
                    m["carried_over_from"] = "%s: %d size(s) you saved" % (oname, len(mine))
            else:
                m = mv.merge_record(o, n, notes, oname, nname, user_made=user_made, say=_say)
            if m is not None and m != n:
                mv.write_json(np_, m)
                _say("%s: %s" % (d, "your own words kept" if user_made else
                                 ("carried over" if n is None else "merged (new facts win, missing ones kept)")))
        op, np_ = (os.path.join(KS_PRESETS, os.path.splitext(_safe(n))[0] + ".json") for n in (oname, nname))
        if os.path.isfile(op) and not os.path.isfile(np_):
            shutil.copy2(op, np_)
            _say("9b preset carried over (the new version's pages gave none).")
        files = model_files(oname)
    mv.point_references(oname, nname, _say, skip_dirs=DATA_DIRS + ("model_info", "lora_info", "lora_info_edits"))
    ok, err = recycle(files)
    for k in ("checkpoints",) + tuple(PART_FOLDERS.values()):
        try:
            folder_paths.filename_list_cache.pop(k, None)
        except Exception:
            pass
    _say(("The older version and its records went to the Recycle Bin: %s" % "; ".join(os.path.basename(f) for f in files))
         if ok else "The older version could NOT be sent to the Recycle Bin (%s)" % err, ok)


# ----------------------------------------------------------------------------- #
# "Remove model" (user, 2026-10-03, answer 1 = to the Windows Recycle Bin)
# Removes the model file, its .metadata.json, and every saved text for it:
#   1c description, 7c starting words, 7c/7d/7e hints, 8b don't-want text, LoRA-bank family record.
# Everything goes to the Recycle Bin (restorable). The loaded model is refused.
# ----------------------------------------------------------------------------- #
DATA_DIRS = ("checkpoint_description", "checkpoint_prefix", "checkpoint_hints", "checkpoint_negative", "model_family", "checkpoint_words_lookup",
             "checkpoint_settings", "checkpoint_keywords",   # keyword lists since 2026-11-10: Add model writes them now
             "canvas_sizes")   # STEP 8b's picture sizes go to the Recycle Bin too (user, 2026-11-10, Q157 = 1)
KS_PRESETS = os.path.join(USER, "portrait_presets", "ksampler")      # Make-the-picture (9b) presets, one per model


def recycle(paths):
    """Send files to the Windows Recycle Bin (SHFileOperationW with FOF_ALLOWUNDO). Returns (ok, error)."""
    import ctypes
    from ctypes import wintypes

    class SHFILEOPSTRUCTW(ctypes.Structure):
        _fields_ = [("hwnd", wintypes.HWND), ("wFunc", ctypes.c_uint), ("pFrom", wintypes.LPCWSTR),
                    ("pTo", wintypes.LPCWSTR), ("fFlags", ctypes.c_ushort), ("fAnyOperationsAborted", wintypes.BOOL),
                    ("hNameMappings", ctypes.c_void_p), ("lpszProgressTitle", wintypes.LPCWSTR)]
    FO_DELETE, FOF_ALLOWUNDO, FOF_NOCONFIRMATION, FOF_SILENT, FOF_NOERRORUI = 3, 0x40, 0x10, 0x4, 0x400
    paths = [os.path.abspath(p) for p in paths if os.path.exists(p)]
    if not paths:
        return True, ""
    op = SHFILEOPSTRUCTW(None, FO_DELETE, "\0".join(paths) + "\0\0", None,
                         FOF_ALLOWUNDO | FOF_NOCONFIRMATION | FOF_SILENT | FOF_NOERRORUI, False, None, None)
    rc = ctypes.windll.shell32.SHFileOperationW(ctypes.byref(op))
    if rc != 0 or op.fAnyOperationsAborted:
        return False, "Windows refused (code %s)" % rc
    left = [p for p in paths if os.path.exists(p)]
    return (not left), ("still there: " + ", ".join(left)) if left else ""


def model_files(name):
    """Every file belonging to a model: the checkpoint, its .metadata.json, and our saved texts."""
    out = []
    full = folder_paths.get_full_path("checkpoints", name)
    if full:
        out.append(full)
        meta = os.path.splitext(full)[0] + ".metadata.json"
        if os.path.isfile(meta):
            out.append(meta)
    else:
        for d in folder_paths.get_folder_paths("checkpoints"):
            meta = os.path.join(d, os.path.splitext(name)[0] + ".metadata.json")
            if os.path.isfile(meta):
                out.append(meta)
    for d in DATA_DIRS:
        p = os.path.join(USER, d, _safe(name) + ".json")
        if os.path.isfile(p):
            out.append(p)
    # its STEP 10b preset (user, 2026-10-03), named after the model without .safetensors
    p = os.path.join(KS_PRESETS, os.path.splitext(_safe(name))[0] + ".json")
    if os.path.isfile(p):
        out.append(p)
    return out


def add_routes(routes, web):
    @routes.get("/freedom/models/list")
    async def _models(request):
        try:
            return web.json_response({"ok": True, "models": folder_paths.get_filename_list("checkpoints")})
        except Exception as e:
            return web.json_response({"ok": False, "error": str(e)})

    @routes.post("/freedom/models/remove")
    async def _remove(request):
        body = await request.json()
        name = str(body.get("ckpt") or "").strip()
        loaded = str(body.get("loaded") or "").strip()
        if not name:
            return web.json_response({"ok": False, "error": "No model shown."})
        if name == loaded:
            return web.json_response({"ok": False, "error": "%s is the loaded model - load another one first." % name})
        files = model_files(name)
        if not files:
            return web.json_response({"ok": False, "error": "Nothing found for %s." % name})
        ok, err = recycle(files)
        try:
            folder_paths.filename_list_cache.pop("checkpoints", None)
        except Exception:
            pass
        u = os.path.abspath(USER)
        rel = [os.path.relpath(f, u) if os.path.abspath(f).startswith(u) else os.path.basename(f) for f in files]
        log.info("[Freedom] Remove model: %s -> Recycle Bin %s (%s)", name, rel, "ok" if ok else err)
        return web.json_response({"ok": ok, "error": err, "removed": rel})

    @routes.post("/freedom/addmodel/start")
    async def _start(request):
        with _LOCK:
            if JOB.get("state") not in ("idle", "done"):
                return web.json_response({"ok": False, "error": "An Add checkpoint/model job is already running (%s)." % JOB["state"]})
            try:
                body = await request.json()
            except Exception:
                body = {}
            given = str((body or {}).get("path") or "").strip() or None
            JOB.clear(); JOB.update(state="starting", steps=[])
            threading.Thread(target=run_job, args=(given,), daemon=True, name="freedom-add-model").start()
        return web.json_response({"ok": True})

    @routes.get("/freedom/addmodel/status")
    async def _status(request):
        return web.json_response({"ok": True, **{k: v for k, v in JOB.items() if not k.startswith("_")}})

    # the automatic word look-up (user, 2026-10-30): the page asks when the workflow opens and when 1c changes
    @routes.post("/freedom/autowords/check")
    async def _autowords_check(request):
        body = await request.json()
        return web.json_response({"ok": True, **auto_words(str(body.get("ckpt") or "").strip())})

    @routes.get("/freedom/autowords/status")
    async def _autowords_status(request):
        return web.json_response({"ok": True, **words_status(request.query.get("ckpt", ""))})

    # the page's answer to the login popup: {"id", "choice": "key" | "alternative" | "skip", "key"}
    @routes.post("/freedom/addmodel/answer")
    async def _answer(request):
        body = await request.json()
        ask, ev = JOB.get("ask"), JOB.get("_event")
        if not ask or not ev or str(body.get("id")) != ask["id"]:
            return web.json_response({"ok": False, "error": "No popup is waiting for an answer."})
        if ask.get("kind") == "choice":                  # the general popup (older version found, 2026-11-19)
            ok, err = _mv().answer(JOB, body)
            return web.json_response({"ok": ok, "error": err})
        choice = body.get("choice")
        key = str(body.get("key") or "").strip()
        if choice == "key" and not key:
            return web.json_response({"ok": False, "error": "Paste the key first."})
        if choice == "alternative" and not ask.get("alternative"):
            return web.json_response({"ok": False, "error": "This step has no other way - use a key or skip."})
        if choice not in ("key", "alternative", "skip"):
            return web.json_response({"ok": False, "error": "unknown choice"})
        JOB["_answer"] = (choice, key or None)
        ev.set()
        return web.json_response({"ok": True})

    # A check of the popup with a REAL website answer (user, 2026-10-04: "test it"): runs the same
    # with_login() path as Add model against a page that really asks for a login, e.g. a locked
    # Hugging Face model card. {"url", "site", "activity", "alternative", "skip_result"}
    @routes.post("/freedom/addmodel/logintest")
    async def _logintest(request):
        body = await request.json()
        with _LOCK:
            if JOB.get("state") not in ("idle", "done", None):
                return web.json_response({"ok": False, "error": "An Add checkpoint/model job is running (%s)." % JOB.get("state")})
            JOB.clear(); JOB.update(state="login test", steps=[])

        def _run():
            try:
                _say("Login test: reading %s" % body.get("url"))
                got, how = with_login(lambda: get_text(body.get("url")), body.get("site") or "huggingface",
                                      body.get("activity") or "read this page", body.get("alternative"),
                                      body.get("skip_result") or "this page is left out")
                _say("Login test result: %s%s" % (how, (" - %d characters read" % len(got)) if how == "done" else ""))
            except Exception as e:
                _say("Login test stopped: %s" % e, False)
            JOB["state"] = "done"
        threading.Thread(target=_run, daemon=True, name="freedom-login-test").start()
        return web.json_response({"ok": True})
