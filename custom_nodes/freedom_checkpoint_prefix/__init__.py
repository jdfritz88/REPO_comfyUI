# =============================================================================
# FREEDOM SYSTEM - STEP 7c Summary Signal (user, 2026-09-29: Q55 = 1, Q71 = 1, Q72 = 1)
#
# Since Q72 = 1 this ONE node does two jobs (it was "Checkpoint front text" before; called "starting words" since 2026-10-04):
#  1. the model's own starting words (e.g. Pony's score tags), loaded for the model STEP 1
#     has picked and taken out again when another model is picked;
#  2. the user's "summary signal" words, which go right after it.
# Both must fit on "page 1" of the prompt - the first 75 places (tokens) ComfyUI reads
# as one piece. SDXL builds its one-line summary of the whole prompt from that first
# piece only (comfy/sd1_clip.py, first_pooled). The count uses ComfyUI's own SDXL
# word-splitter, so it is the real count, not an estimate.
#
# Class name FreedomCheckpointStartingWords since 2026-10-04 (was FreedomCheckpointFrontText; user answer 1:
# renamed, only Freedom_SDXL_v03.json updated - older workflow files show this box as missing).
#
# --- what the starting-words part does (Q56 = B made general, Q59 = 1) ---
#
# Some art models want their own words at the very start of every prompt - for
# CyberRealistic Pony, its maker recommends "score_9, score_8_up, score_7_up"
# (civitai.com/models/443821). This node loads the starting words saved for whatever
# model STEP 1 has picked, and gives nothing ("n/a") for a model with nothing saved.
#
# - Which model: read from the job itself (the hidden PROMPT input), so STEP 1 is not
#   changed and needs no extra wire. Exactly one checkpoint loader must be in the job;
#   none or several gives a clear warning and NO starting words - it never guesses.
# - Runs every time (IS_CHANGED = nan), so switching models can never leave old text.
# - One small file per model, in OUR folder: user/default/checkpoint_prefix/<model>.json
# - Save / edit / delete from the node (web/checkpoint_prefix.js, routes below).
# - One log line per run. The finished prompt that STEP 7d built (FreedomPromptParts
#   sends it back to the page) shows on its own node since 2026-09-30: STEP 7b Prompt
#   Watcher (FreedomPromptWatcher, below).
# =============================================================================
import json
import logging
import os
import re

import folder_paths

log = logging.getLogger("freedom_checkpoint_prefix")

LOADER_CLASSES = ("CheckpointLoaderSimple", "CheckpointLoader", "CheckpointLoaderNF4",
                  "ImageOnlyCheckpointLoader", "unCLIPCheckpointLoader")
STORE = os.path.join(folder_paths.get_user_directory(), "default", "checkpoint_prefix")
NA = "n/a"


def _safe(name):
    return re.sub(r'[\\/:*?"<>|]+', "_", str(name or "")).strip() or "_"


def entry_path(ckpt):
    return os.path.join(STORE, _safe(os.path.basename(str(ckpt).replace("\\", "/"))) + ".json")


def read_entry(ckpt):
    p = entry_path(ckpt)
    if not os.path.isfile(p):
        return None
    try:
        with open(p, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else None
    except Exception as e:                       # a broken file is reported, never guessed around
        log.warning("[Freedom] Checkpoint starting words: cannot read %s (%s)", p, e)
        return None


def keep_source(old, key, new_words):
    """Where the words came from ("source", "maker_says", "added") stays with them while they are unchanged; once
    they are changed they are the user's own and the old source no longer fits (user, 2026-11-10)."""
    if isinstance(old, dict) and str(old.get(key) or "").strip() == str(new_words or "").strip():
        return {k: old[k] for k in ("source", "maker_says", "added") if k in old}
    return {}


def write_entry(ckpt, starting_words):
    os.makedirs(STORE, exist_ok=True)
    p = entry_path(ckpt)
    rec = dict({"checkpoint": ckpt, "starting_words": starting_words},
               **keep_source(read_entry(ckpt), "starting_words", starting_words))
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(rec, f, indent=2, ensure_ascii=False)
    os.replace(tmp, p)
    return p


def picked_checkpoint(prompt):
    """The model STEP 1 has picked, read from the job. Returns (name, problem)."""
    found = []
    for nid, node in (prompt or {}).items():
        if isinstance(node, dict) and node.get("class_type") in LOADER_CLASSES:
            name = (node.get("inputs") or {}).get("ckpt_name")
            if isinstance(name, str):
                found.append(name)
    if len(found) == 1:
        return found[0], None
    if not found:
        return None, "no checkpoint loader found in the job"
    return None, "more than one checkpoint loader in the job (%s) - not guessing which" % ", ".join(found)


LIMIT = 75                                        # places on page 1 (77 minus start and end marks)
_TOKENIZER = None


def join_signal(starting_words, words):
    # Same joiner as STEP 7d (FreedomPromptParts.combine), so the count matches the real prompt.
    return ", ".join(p for p in (str(starting_words or "").strip(), str(words or "").strip()) if p)


def page_one(text):
    """Count text with ComfyUI's own SDXL word-splitter (the CLIP-G half, which gives SDXL's
    summary). Returns used = places the text fills, fits = it all stays in the first piece."""
    global _TOKENIZER
    if _TOKENIZER is None:
        from comfy import sdxl_clip
        _TOKENIZER = sdxl_clip.SDXLTokenizer(embedding_directory=folder_paths.get_folder_paths("embeddings"))
    if not text:
        return {"used": 0, "pieces": 1, "fits": True}
    batches = _TOKENIZER.tokenize_with_weights(text, return_word_ids=True)["g"]
    used = sum(1 for b in batches for t in b if t[2] != 0)
    return {"used": used, "pieces": len(batches), "fits": len(batches) == 1}


def _top_level(text, sep):
    """Cut text at every sep that is not inside brackets - "(a, b:1.2)" stays one piece."""
    out, depth, cur = [], 0, ""
    for ch in str(text or ""):
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth = max(0, depth - 1)
        if ch == sep and depth == 0:
            out.append(cur.strip()); cur = ""
        else:
            cur += ch
    out.append(cur.strip())
    return [x for x in out if x]


def page_split(text):
    """Page 1 and the overflow (user, 2026-10-30, Q39: each Summary Signal box holds page 1 - 75 places - and
    the box beneath it holds up to 75 more). Cut between whole phrases (at the commas outside brackets), so a
    phrase is never torn in two; a single phrase too long for page 1 on its own is cut between words.
    Returns page1, rest, the places each uses, and fits = both fit (page 1 + one more page)."""
    parts = _top_level(text, ",")
    joined = lambda xs: ", ".join(xs)
    if page_one(joined(parts))["fits"]:
        page1, rest = parts, []
    else:
        n = 0
        while n < len(parts) and page_one(joined(parts[:n + 1]))["fits"]:
            n += 1
        if n == 0:                                   # the first phrase alone is longer than page 1
            words = _top_level(parts[0], " ")
            k = 0
            while k < len(words) and page_one(" ".join(words[:k + 1]))["fits"]:
                k += 1
            parts = [" ".join(words[:k]), " ".join(words[k:])] + parts[1:]
            n = 1
        page1, rest = parts[:n], parts[n:]
    p1, r = page_one(joined(page1)), page_one(joined(rest))
    return {"page1": joined(page1), "rest": joined(rest), "used1": p1["used"], "used_rest": r["used"],
            "fits": r["fits"]}


class FreedomCheckpointStartingWords:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "enabled": ("BOOLEAN", {"default": True,
                            "tooltip": "ON = add the saved starting words for the model STEP 1 has picked. "
                                       "OFF = leave the model's text out (your own words still go in)."}),
                "signal": ("STRING", {"default": "", "multiline": True,
                           "tooltip": "Your summary-signal words. They go right after the model's "
                                      "starting words: page 1 of the prompt first, then the overflow "
                                      "box beneath it (75 places each)."}),
            },
            "hidden": {"prompt": "PROMPT", "unique_id": "UNIQUE_ID"},
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("front",)
    FUNCTION = "run"
    CATEGORY = "Freedom"
    DESCRIPTION = ("STEP 7e Positive Summary Signal. Starts with the text saved for the model picked in "
                   "STEP 1 (for example CyberRealistic Pony's score tags; nothing for a model with "
                   "nothing saved), then your most important words. The box holds page 1 - the "
                   "first 75 places of the prompt, the part SDXL sums up for the whole picture; the "
                   "overflow box beneath it holds up to 75 more (user, 2026-10-30).")

    @classmethod
    def IS_CHANGED(cls, **kw):
        return float("nan")                      # always run - the model choice lives outside this node

    def run(self, enabled=True, signal="", prompt=None, unique_id=None):
        ckpt, problem = picked_checkpoint(prompt)
        starting_words = ""
        if not enabled:
            status = "model text switched OFF - not added"
        elif problem:
            status = "WARNING: " + problem + " - model text not added"
        else:
            entry = read_entry(ckpt)
            starting_words = str((entry or {}).get("starting_words") or "").strip()
            status = ("added '%s'" % starting_words) if starting_words else (NA + " - nothing saved for this checkpoint")
        words = str(signal or "").strip()
        text = join_signal(starting_words, words)
        status = "%s; your words: %s; %s" % (status, ("'%s'" % words) if words else "none", fit_text(text))
        log.info("[Freedom] STEP 7e Positive Summary Signal: %s for %s", status, ckpt or "(unknown)")
        return {"ui": {"checkpoint": [ckpt or ""], "starting_words": [starting_words], "status": [status]}, "result": (text,)}


def fit_text(text):
    """One line for the log and the node: how the text sits in the box (page 1) and its overflow box."""
    sp = page_split(text)
    over = " + %d of %d in the overflow box" % (sp["used_rest"], LIMIT) if sp["rest"] else ", overflow box empty"
    line = "%d of %d places on page 1%s" % (sp["used1"], LIMIT, over)
    return line if sp["fits"] else "WARNING: " + line + " - more than the overflow box holds; the end lands on page 3"


NEG_STORE = os.path.join(folder_paths.get_user_directory(), "default", "checkpoint_negative")


def _neg_path(ckpt):
    return os.path.join(NEG_STORE, _safe(os.path.basename(str(ckpt).replace("\\", "/"))) + ".json")


def read_negative(ckpt):
    """The model's own don't-want words (user/default/checkpoint_negative/<model>.json), or None."""
    p = _neg_path(ckpt)
    if not os.path.isfile(p):
        return None
    try:
        with open(p, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else None
    except Exception as e:                       # a broken file is reported, never guessed around
        log.warning("[Freedom] Negative Summary Signal: cannot read %s (%s)", p, e)
        return None


class FreedomCheckpointNegativeSignal:
    """STEP 7i Negative Summary Signal (7h until 2026-11-09; user, 2026-10-30, Q36 = 1 and Q39): the don't-want twin of the Positive
    Summary Signal. Starts with the loaded model's own don't-want words (user/default/checkpoint_negative/), locked,
    then the user's words. Box = page 1 (75 places), overflow box beneath = 75 more. Its green button puts it at the
    front of the FINAL box's DON'T WANT part, before the Don't-want box's (7j) words (Q42 = 1)."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "enabled": ("BOOLEAN", {"default": True,
                            "tooltip": "ON = add the saved don't-want words for the model STEP 1 has picked. "
                                       "OFF = leave the model's words out (your own words still go in)."}),
                "signal": ("STRING", {"default": "", "multiline": True,
                           "tooltip": "Your own don't-want words for the summary. They go right after the "
                                      "model's don't-want words."}),
            },
            "hidden": {"prompt": "PROMPT", "unique_id": "UNIQUE_ID"},
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("negfront",)
    FUNCTION = "run"
    CATEGORY = "Freedom"
    DESCRIPTION = ("STEP 7i Negative Summary Signal. Starts with the don't-want words saved for the model picked "
                   "in STEP 1 (for example Realism Illustrious's maker embedding), then your words. The box holds "
                   "page 1 of the don't-want prompt (75 places); the overflow box beneath it holds up to 75 more.")

    @classmethod
    def IS_CHANGED(cls, **kw):
        return float("nan")                      # always run - the model choice lives outside this node

    def run(self, enabled=True, signal="", prompt=None, unique_id=None):
        ckpt, problem = picked_checkpoint(prompt)
        model_words = ""
        if not enabled:
            status = "model's don't-want words switched OFF - not added"
        elif problem:
            status = "WARNING: " + problem + " - model's don't-want words not added"
        else:
            model_words = str((read_negative(ckpt) or {}).get("negative") or "").strip()
            status = "added the model's don't-want words" if model_words else (NA + " - nothing saved for this checkpoint")
        words = str(signal or "").strip()
        text = join_signal(model_words, words)
        status = "%s; your words: %s; %s" % (status, ("'%s'" % words) if words else "none", fit_text(text))
        log.info("[Freedom] STEP 7i Negative Summary Signal: %s for %s", status, ckpt or "(unknown)")
        return {"ui": {"checkpoint": [ckpt or ""], "status": [status]}, "result": (text,)}


class FreedomPromptWatcher:
    """STEP 7b Prompt Watcher (user, 2026-09-30): its own node, split out of the Summary
    Signal. Screen only - it has no inputs and no outputs, so the server never runs it.
    The page fills it after each run with the finished prompt that FreedomPromptParts
    sends back (web/checkpoint_prefix.js)."""

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {}}

    RETURN_TYPES = ()
    FUNCTION = "run"
    CATEGORY = "Freedom"
    DESCRIPTION = ("STEP 7b Prompt Watcher. Shows every word the art model got on the last "
                   "picture made from this page, in order. Read-only.")

    def run(self):
        return ()


class FreedomKeywordsPoses:
    """STEP 7c Poses and Positions (user, 2026-10-08): the loaded model's developer word list for poses and positions,
    grouped by position. Screen only - no inputs, no outputs, never run by the server. The page fills it from
    user/default/checkpoint_keywords/<model>.json ("poses"); read-only with EDIT / SAVE (web/keywords_panel.js)."""

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {}}

    RETURN_TYPES = ()
    FUNCTION = "run"
    CATEGORY = "Freedom"
    DESCRIPTION = ("STEP 7c - the loaded model's preferred prompt words for actions and poses: the words it learned for "
                   "poses and positions, grouped by position, then its most-used expression and body words (since "
                   "2026-11-10), with how often it saw each. Read-only; EDIT / SAVE to change.")

    def run(self):
        return ()


class FreedomKeywordsOther:
    """STEP 7d Other words (user, 2026-10-08): the loaded model's most-used words for expressions, body, camera and
    framing, and light. Screen only, like 7c; filled from checkpoint_keywords/<model>.json ("other")."""

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {}}

    RETURN_TYPES = ()
    FUNCTION = "run"
    CATEGORY = "Freedom"
    DESCRIPTION = ("STEP 7d - the loaded model's preferred prompt words for camera, framing, lighting, scene: its "
                   "most-used words for camera and framing, and light (its expression and body words moved to 7c on "
                   "2026-11-10). Read-only; EDIT / SAVE to change.")

    def run(self):
        return ()


NODE_CLASS_MAPPINGS = {"FreedomCheckpointStartingWords": FreedomCheckpointStartingWords,
                       "FreedomCheckpointNegativeSignal": FreedomCheckpointNegativeSignal,
                       "FreedomPromptWatcher": FreedomPromptWatcher,
                       "FreedomKeywordsPoses": FreedomKeywordsPoses,
                       "FreedomKeywordsOther": FreedomKeywordsOther}
NODE_DISPLAY_NAME_MAPPINGS = {"FreedomCheckpointStartingWords": "Freedom Positive Summary Signal (model's starting words + your words, page 1 + overflow)",
                              "FreedomCheckpointNegativeSignal": "Freedom Negative Summary Signal (model's don't-want words + your words, page 1 + overflow)",
                              "FreedomPromptWatcher": "Prompt Watcher (the finished prompt from the last run)",
                              "FreedomKeywordsPoses": "Loaded model's preferred prompt words for actions and poses",
                              "FreedomKeywordsOther": "Loaded model's preferred prompt words for camera, framing, lighting, scene"}
WEB_DIRECTORY = "./web"

# --------------------------------------------------------------------------- #
# routes for the node's buttons
# --------------------------------------------------------------------------- #
try:
    from server import PromptServer
    from aiohttp import web

    routes = PromptServer.instance.routes

    @routes.get("/freedom/ckptstart/entry")
    async def _entry(request):
        ckpt = request.query.get("ckpt", "")
        e = read_entry(ckpt) if ckpt else None
        return web.json_response({"ok": True, "checkpoint": ckpt, "exists": e is not None,
                                  "starting_words": (e or {}).get("starting_words", "")})

    @routes.post("/freedom/ckptstart/save")
    async def _save(request):
        body = await request.json()
        ckpt = str(body.get("ckpt") or "").strip()
        if not ckpt:
            return web.json_response({"ok": False, "error": "No checkpoint picked in STEP 1."})
        if ckpt not in folder_paths.get_filename_list("checkpoints"):
            return web.json_response({"ok": False, "error": "'%s' is not a checkpoint ComfyUI knows." % ckpt})
        starting_words = str(body.get("starting_words") or "").strip()
        p = write_entry(ckpt, starting_words)
        log.info("[Freedom] Checkpoint starting words: saved for %s -> %s", ckpt, p)
        return web.json_response({"ok": True, "starting_words": starting_words})

    @routes.post("/freedom/summary/count")
    async def _count(request):
        body = await request.json()
        text = str(body.get("text") or "")
        try:
            r = page_one(text)
        except Exception as e:                   # reported to the box, never guessed around
            log.warning("[Freedom] STEP 7e Summary Signal: could not count (%s)", e)
            return web.json_response({"ok": False, "error": "Could not count: %s" % e})
        return web.json_response({"ok": True, "text": text, "limit": LIMIT, **r})

    @routes.post("/freedom/summary/split")
    async def _split(request):
        body = await request.json()
        text = str(body.get("text") or "")
        try:
            r = page_split(text)
        except Exception as e:                   # reported to the box, never guessed around
            log.warning("[Freedom] Summary Signal: could not split into page 1 and overflow (%s)", e)
            return web.json_response({"ok": False, "error": "Could not count: %s" % e})
        return web.json_response({"ok": True, "limit": LIMIT, **r})

    @routes.post("/freedom/ckptstart/delete")
    async def _delete(request):
        body = await request.json()
        ckpt = str(body.get("ckpt") or "").strip()
        p = entry_path(ckpt)
        if not ckpt or not os.path.isfile(p):
            return web.json_response({"ok": False, "error": "Nothing saved for this checkpoint."})
        os.remove(p)
        log.info("[Freedom] Checkpoint starting words: deleted entry for %s", ckpt)
        return web.json_response({"ok": True})

    # ----------------------------------------------------------------------- #
    # The model's own don't-want words, one saved entry per model (user, 2026-10-02; STEP 8b then, the STEP 7h
    # Negative Summary Signal since 2026-10-30):
    # user/default/checkpoint_negative/<model>.json  {"checkpoint", "negative"}
    # The page fills the STEP 7h Negative Summary Signal with the entry of the model STEP 1 has picked.
    # ----------------------------------------------------------------------- #
    @routes.get("/freedom/ckptneg/entry")
    async def _neg_entry(request):
        ckpt = request.query.get("ckpt", "")
        p = _neg_path(ckpt) if ckpt else ""
        data = None
        if p and os.path.isfile(p):
            try:
                with open(p, encoding="utf-8") as f:
                    data = json.load(f)
            except Exception as e:               # reported, never guessed around
                return web.json_response({"ok": False, "error": "cannot read %s (%s)" % (p, e)})
        return web.json_response({"ok": True, "checkpoint": ckpt, "exists": isinstance(data, dict),
                                  "negative": (data or {}).get("negative", "") if isinstance(data, dict) else ""})

    @routes.post("/freedom/ckptneg/save")
    async def _neg_save(request):
        body = await request.json()
        ckpt = str(body.get("ckpt") or "").strip()
        if not ckpt:
            return web.json_response({"ok": False, "error": "No checkpoint picked in STEP 1."})
        if ckpt not in folder_paths.get_filename_list("checkpoints"):
            return web.json_response({"ok": False, "error": "'%s' is not a checkpoint ComfyUI knows." % ckpt})
        negative = str(body.get("negative") or "").strip()
        os.makedirs(NEG_STORE, exist_ok=True)
        p = _neg_path(ckpt)
        rec = dict({"checkpoint": ckpt, "negative": negative}, **keep_source(read_negative(ckpt), "negative", negative))
        tmp = p + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(rec, f, indent=2, ensure_ascii=False)
        os.replace(tmp, p)
        log.info("[Freedom] STEP 7i Negative Summary Signal: model words saved for %s -> %s", ckpt, p)
        return web.json_response({"ok": True, "negative": negative})

    @routes.post("/freedom/ckptneg/delete")
    async def _neg_delete(request):
        body = await request.json()
        ckpt = str(body.get("ckpt") or "").strip()
        p = _neg_path(ckpt) if ckpt else ""
        if not ckpt or not os.path.isfile(p):
            return web.json_response({"ok": False, "error": "Nothing saved for this checkpoint."})
        os.remove(p)
        log.info("[Freedom] STEP 7i Negative Summary Signal: model words deleted for %s", ckpt)
        return web.json_response({"ok": True})

    # ----------------------------------------------------------------------- #
    # STEP 1c description, one saved entry per model (user, 2026-10-03):
    # user/default/checkpoint_description/<model>.json
    #   {"checkpoint", "based", "what", "adult", "language", "sources"}
    #   + since 2026-11-10 (user): "civitai" (maker, version, Civitai numbers, publish date - shown in "What it is")
    #     and "row_sources" (each row's own source, shown at the end of its row)
    # (2026-10-06, user: a "Based on" row above "What it is"; "Preferred prompt language" replaced
    # "Most explicit pictures on its page" - older files may still hold "explicit", no longer shown)
    # The four text fields are the chart rows shown under 1c's model name
    # (web/checkpoint_picker.js). EDIT / SAVE only - nothing saves by itself.
    # "sources" is kept as it is on every save (it is not edited on screen).
    # ----------------------------------------------------------------------- #
    DESC_STORE = os.path.join(folder_paths.get_user_directory(), "default", "checkpoint_description")
    DESC_FIELDS = ("based", "what", "adult", "language")

    def _desc_path(ckpt):
        return os.path.join(DESC_STORE, _safe(os.path.basename(str(ckpt).replace("\\", "/"))) + ".json")

    def _desc_read(ckpt):
        p = _desc_path(ckpt)
        if not os.path.isfile(p):
            return None
        with open(p, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else None

    def _desc_extra(data):
        """The read-only lines shown under each row's own text (user, 2026-11-10: "If there is data, it's supposed to
        go somewhere!"): in "What it is" the maker's name, version, Civitai numbers and publish date; at the end of
        every row where it came from - the row's own source, else the description's sources. Never part of the
        saved text, so EDIT / SAVE never touch them."""
        from . import model_adder
        data = data or {}
        rs = data.get("row_sources") if isinstance(data.get("row_sources"), dict) else {}
        extra = {}
        for k in DESC_FIELDS:
            lines = []
            if k == "what":
                c = model_adder.civitai_line(data.get("civitai"))
                if c:
                    lines.append(c)
            src = str(rs.get(k) or data.get("sources") or "").strip()
            if src:
                lines.append("Where this came from: " + src)
            extra[k] = "\n".join(lines)
        return extra

    @routes.get("/freedom/ckptdesc/entry")
    async def _desc_entry(request):
        ckpt = request.query.get("ckpt", "")
        try:
            data = _desc_read(ckpt) if ckpt else None
        except Exception as e:                   # reported, never guessed around
            return web.json_response({"ok": False, "error": "cannot read %s (%s)" % (_desc_path(ckpt), e)})
        out = {"ok": True, "checkpoint": ckpt, "exists": data is not None}
        for k in DESC_FIELDS:
            out[k] = str((data or {}).get(k) or "")
        out["extra"] = _desc_extra(data) if data is not None else {}
        return web.json_response(out)

    @routes.post("/freedom/ckptdesc/save")
    async def _desc_save(request):
        body = await request.json()
        ckpt = str(body.get("ckpt") or "").strip()
        if not ckpt:
            return web.json_response({"ok": False, "error": "No checkpoint shown in STEP 1c."})
        if ckpt not in folder_paths.get_filename_list("checkpoints"):
            return web.json_response({"ok": False, "error": "'%s' is not a checkpoint ComfyUI knows." % ckpt})
        try:
            old = _desc_read(ckpt) or {}
        except Exception as e:
            return web.json_response({"ok": False, "error": "cannot read the old entry (%s) - not saved" % e})
        entry = {"checkpoint": ckpt}
        for k in DESC_FIELDS:
            entry[k] = str(body.get(k) or "").strip()
        # what is not edited on screen stays as it is: the sources, each row's source and the Civitai facts
        # (user, 2026-11-10)
        for k in ("sources", "row_sources", "civitai"):
            if old.get(k):
                entry[k] = old[k]
        os.makedirs(DESC_STORE, exist_ok=True)
        p = _desc_path(ckpt)
        tmp = p + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(entry, f, indent=2, ensure_ascii=False)
        os.replace(tmp, p)
        log.info("[Freedom] STEP 1c description: saved for %s -> %s", ckpt, p)
        return web.json_response({"ok": True, **{k: entry[k] for k in DESC_FIELDS}, "extra": _desc_extra(entry)})

    # ----------------------------------------------------------------------- #
    # "Hints for <model>" boxes in STEP 7c / 7d / 7e (user, 2026-10-03):
    # user/default/checkpoint_hints/<model>.json  {"checkpoint", "7c", "7d", "7e", "sources"}
    #   + since 2026-11-10 (user): "part_sources" (each chart's own sources, its last row - see _hint_extra)
    # Text, one chart row per line ("label | text"). EDIT / SAVE only.
    # "sources" is kept as it is on every save (it is not edited on screen).
    # ----------------------------------------------------------------------- #
    HINT_STORE = os.path.join(folder_paths.get_user_directory(), "default", "checkpoint_hints")
    # 7f = Don't-want Prompt (2026-10-03); "actions" = 7g Actions and poses (user, 2026-11-09, Q142 = 4: its own
    # chart, with the pose rows taken out of the Scene chart "7d" and the makers' pose advice).
    HINT_PARTS = ("7c", "7d", "7e", "7f", "actions")
    # The keys are the old STEP letters (and "actions"); the letters shown on screen since 2026-11-09:
    HINT_SHOWN_AS = {"7c": "7e", "7d": "7f", "actions": "7g", "7e": "7h", "7f": "7j"}

    def _hint_path(ckpt):
        return os.path.join(HINT_STORE, _safe(os.path.basename(str(ckpt).replace("\\", "/"))) + ".json")

    def _hint_read(ckpt):
        p = _hint_path(ckpt)
        if not os.path.isfile(p):
            return None
        with open(p, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else None

    # 7e's hints when Portrait Master is in charge (user, 2026-10-03: "one hints box, one section,
    # it changes according to whether the model or the portrait master is active and in charge").
    # Stored ONCE (it is the same for every model) under this reserved name.
    PM_KEY = "_portrait_master"

    @routes.get("/freedom/ckpthints/entry")
    async def _hint_entry(request):
        ckpt = request.query.get("ckpt", "")
        part = request.query.get("part", "")
        if request.query.get("pm") == "1":
            ckpt = PM_KEY
        if part not in HINT_PARTS:
            return web.json_response({"ok": False, "error": "unknown part '%s'" % part})
        try:
            data = _hint_read(ckpt) if ckpt else None
        except Exception as e:                   # reported, never guessed around
            return web.json_response({"ok": False, "error": "cannot read %s (%s)" % (_hint_path(ckpt), e)})
        text = (data or {}).get(part)
        try:
            extra = _hint_extra(ckpt, part, data) if ckpt and ckpt != PM_KEY else ""
        except Exception as e:                   # reported in the chart, never guessed around
            extra = "Problem | The rows about where these hints came from could not be read (%s)." % e
        return web.json_response({"ok": True, "checkpoint": ckpt, "part": part,
                                  "exists": isinstance(text, str), "text": text if isinstance(text, str) else "",
                                  "extra": extra})

    def _hint_extra(ckpt, part, data):
        """Read-only rows shown under a hints chart's saved text (user, 2026-11-10: "If there is data, it's supposed to
        go somewhere!"). Never part of the saved text, so EDIT / SAVE never touch them:
          every chart: "Where this came from" - the chart's own sources, else the hints file's sources;
          7e (key 7c): where the front words in 7e came from, and each of the maker's example pictures' prompt;
          7j (key 7f): where the 7i don't-want words came from, and each example picture's don't-want words."""
        from . import model_adder
        rows = []
        ps = (data or {}).get("part_sources") if isinstance((data or {}).get("part_sources"), dict) else {}
        src = str(ps.get(part) or (data or {}).get("sources") or "").strip()
        if src:
            rows.append("Where this came from | " + src)
        if part in ("7c", "7f"):
            if part == "7c":
                e, words = read_entry(ckpt), "starting_words"
                label, box = "Where the 7e front words came from", "the front words in 7e Positive Summary Signal"
            else:
                e, words = read_negative(ckpt), "negative"
                label, box = ("Where the 7i don't-want words came from",
                              "the model's own don't-want words in 7i Negative Summary Signal")
            if e and e.get("source"):
                said = str(e.get("maker_says") or "").strip()
                rows.append("%s | %s, \"%s\", come from %s.%s" % (
                    label, box[:1].upper() + box[1:], str(e.get(words) or "").strip(), e["source"],
                    (" The maker's own words there: \"%s\"" % said) if said else ""))
            p = os.path.join(SET_STORE, _safe(os.path.basename(ckpt.replace("\\", "/"))) + ".json")
            if os.path.isfile(p):
                with open(p, encoding="utf-8") as f:
                    mp = (json.load(f) or {}).get("maker_pictures")
                rows += (model_adder.picture_prompt_rows(mp) if part == "7c" else model_adder.picture_negative_rows(mp))
        return ("\n" + "\n".join(rows)) if rows else ""

    @routes.post("/freedom/ckpthints/save")
    async def _hint_save(request):
        body = await request.json()
        ckpt = str(body.get("ckpt") or "").strip()
        part = str(body.get("part") or "")
        pm = body.get("pm") is True
        if pm:
            ckpt = PM_KEY
        if not ckpt:
            return web.json_response({"ok": False, "error": "No model loaded in STEP 1c."})
        if part not in HINT_PARTS:
            return web.json_response({"ok": False, "error": "unknown part '%s'" % part})
        if not pm and ckpt not in folder_paths.get_filename_list("checkpoints"):
            return web.json_response({"ok": False, "error": "'%s' is not a checkpoint ComfyUI knows." % ckpt})
        try:
            entry = _hint_read(ckpt) or {}
        except Exception as e:
            return web.json_response({"ok": False, "error": "cannot read the old entry (%s) - not saved" % e})
        entry["checkpoint"] = ckpt
        entry[part] = str(body.get("text") or "").strip()
        os.makedirs(HINT_STORE, exist_ok=True)
        p = _hint_path(ckpt)
        tmp = p + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(entry, f, indent=2, ensure_ascii=False)
        os.replace(tmp, p)
        log.info("[Freedom] STEP %s hints: saved for %s -> %s", HINT_SHOWN_AS.get(part, part), ckpt, p)
        return web.json_response({"ok": True, "text": entry[part]})

    # ----------------------------------------------------------------------- #
    # STEP 10b "Maker's settings" box (user, 2026-10-03): read-only text at the bottom of
    # STEP 10b, following the model loaded in STEP 1c.
    # user/default/checkpoint_settings/<model>.json  {"checkpoint", "text", "preset", "sources"}
    #   + since 2026-11-10 (user): "maker_pictures" (the maker's example pictures, model_adder.picture_facts)
    # "text" is chart rows ("label | text"); "preset" is the four values the model's 10b
    # preset was built from (the preset itself lives in portrait_presets/ksampler/).
    # ----------------------------------------------------------------------- #
    SET_STORE = os.path.join(folder_paths.get_user_directory(), "default", "checkpoint_settings")

    @routes.get("/freedom/ckptsettings/entry")
    async def _settings_entry(request):
        ckpt = request.query.get("ckpt", "")
        p = os.path.join(SET_STORE, _safe(os.path.basename(ckpt.replace("\\", "/"))) + ".json")
        if not ckpt or not os.path.isfile(p):
            return web.json_response({"ok": True, "checkpoint": ckpt, "exists": False, "text": "", "preset": None})
        try:
            with open(p, encoding="utf-8") as f:
                data = json.load(f)
        except Exception as e:                   # reported, never guessed around
            return web.json_response({"ok": False, "error": "cannot read %s (%s)" % (p, e)})
        # the maker's example pictures (user, 2026-11-10): each picture's seed, clip skip and LoRAs as rows under the
        # saved text, each picture's link on the Sources line
        from . import model_adder
        mp = data.get("maker_pictures")
        rows = model_adder.picture_settings_rows(mp)
        links = model_adder.picture_links(mp)
        sources = "; ".join(x for x in [str(data.get("sources") or "").strip(), links] if x)
        return web.json_response({"ok": True, "checkpoint": ckpt, "exists": True,
                                  "text": "\n".join([str(data.get("text") or "")] + rows) if rows else str(data.get("text") or ""),
                                  "preset": data.get("preset"), "sources": sources})

    # ----------------------------------------------------------------------- #
    # STEP 8b picture-size presets (user, 2026-11-08, Q127 = 1): one file per model, written by Add
    # checkpoint/model (canvas_sizes.py), read by 8b's menu, the Load button and the STEP 7e WATCHER.
    # user/default/canvas_sizes/<model>.json  {"checkpoint", "default": "WxH", "sizes": [...], "sources"}
    # ----------------------------------------------------------------------- #
    CANVAS_STORE = os.path.join(folder_paths.get_user_directory(), "default", "canvas_sizes")

    @routes.get("/freedom/canvas/entry")
    async def _canvas_entry(request):
        ckpt = request.query.get("ckpt", "")
        p = os.path.join(CANVAS_STORE, _safe(os.path.basename(ckpt.replace("\\", "/"))) + ".json")
        if not ckpt or not os.path.isfile(p):
            return web.json_response({"ok": True, "checkpoint": ckpt, "exists": False, "sizes": [], "default": ""})
        try:
            with open(p, encoding="utf-8") as f:
                data = json.load(f)
        except Exception as e:                   # reported, never guessed around
            return web.json_response({"ok": False, "error": "cannot read %s (%s)" % (p, e)})
        sizes = [s for s in data.get("sizes") or [] if isinstance(s, dict) and s.get("w") and s.get("h")]
        return web.json_response({"ok": True, "checkpoint": ckpt, "exists": True, "sizes": sizes,
                                  "default": str(data.get("default") or ""), "sources": str(data.get("sources") or ""),
                                  "substitute": bool(data.get("substitute"))})

    # 8b's two buttons (user, 2026-11-08, Q132 = 1): "Make this size the default" (action "default") and "Add this
    # size to the menu" (action "add"), for the size now in 8b's width and height. Only a button press writes here.
    # The sentences are made by canvas_sizes.user_default / user_add; the old default keeps its reason as history.
    @routes.post("/freedom/canvas/change")
    async def _canvas_change(request):
        import time
        import nodes
        from . import canvas_sizes
        try:
            body = await request.json()
        except Exception:
            return web.json_response({"ok": False, "error": "the request was not readable"})
        ckpt = str(body.get("ckpt") or "").strip()
        action = str(body.get("action") or "")
        if action not in ("default", "add"):
            return web.json_response({"ok": False, "error": "unknown action '%s'" % action})
        if not ckpt:
            return web.json_response({"ok": False, "error": "No model is loaded in STEP 1c."})
        if ckpt not in folder_paths.get_filename_list("checkpoints"):
            return web.json_response({"ok": False, "error": "'%s' is not a checkpoint ComfyUI knows." % ckpt})
        try:
            w, h = int(body.get("w")), int(body.get("h"))
        except Exception:
            return web.json_response({"ok": False, "error": "the width and height are not whole numbers"})
        top = int(getattr(nodes, "MAX_RESOLUTION", 16384))
        if w % 8 or h % 8 or not (16 <= w <= top and 16 <= h <= top):
            return web.json_response({"ok": False, "error": "ComfyUI's size box only takes sizes in steps of 8, from 16 "
                                                             "to %d pixels - %d x %d is not one" % (top, w, h)})
        p = os.path.join(CANVAS_STORE, _safe(os.path.basename(ckpt.replace("\\", "/"))) + ".json")
        rec = {"checkpoint": ckpt, "default": "", "sizes": [], "sources": "your own choices in STEP 8b"}
        if os.path.isfile(p):
            try:
                with open(p, encoding="utf-8") as f:
                    rec = json.load(f)
            except Exception as e:               # reported, never guessed around
                return web.json_response({"ok": False, "error": "cannot read %s (%s) - nothing saved" % (p, e)})
        fn = canvas_sizes.user_default if action == "default" else canvas_sizes.user_add
        rec, why_not = fn(rec, ckpt, w, h, time.strftime("%Y-%m-%d"))
        if why_not:
            return web.json_response({"ok": True, "changed": False, "why": why_not})
        rec["_changed"] = time.strftime("%Y-%m-%d %H:%M:%S")
        os.makedirs(CANVAS_STORE, exist_ok=True)
        tmp = p + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(rec, f, indent=2, ensure_ascii=False)
        os.replace(tmp, p)
        log.info("[Freedom] STEP 8b sizes for %s: %s %d x %d (button)", ckpt, action, w, h)
        return web.json_response({"ok": True, "changed": True, "default": rec.get("default", ""),
                                  "sizes": len(rec.get("sizes") or [])})

    # ----------------------------------------------------------------------- #
    # STEP 7c Poses and Positions / 7d Other words (user, 2026-10-08): one file per model,
    # user/default/checkpoint_keywords/<model>.json  {"checkpoint", "poses", "other", "sources"}.
    # Text, one chart row per line ("label | text"). EDIT / SAVE only; nothing saves by itself.
    # ----------------------------------------------------------------------- #
    KW_STORE = os.path.join(folder_paths.get_user_directory(), "default", "checkpoint_keywords")
    KW_PARTS = {"poses": "7c actions and poses words", "other": "7d camera, framing, lighting, scene words"}

    def _kw_path(ckpt):
        return os.path.join(KW_STORE, _safe(os.path.basename(str(ckpt).replace("\\", "/"))) + ".json")

    @routes.get("/freedom/ckptkeywords/entry")
    async def _kw_entry(request):
        ckpt = request.query.get("ckpt", "")
        part = request.query.get("part", "")
        if part not in KW_PARTS:
            return web.json_response({"ok": False, "error": "unknown part '%s'" % part})
        p = _kw_path(ckpt)
        if not ckpt or not os.path.isfile(p):
            return web.json_response({"ok": True, "checkpoint": ckpt, "part": part, "exists": False, "text": "", "sources": ""})
        try:
            with open(p, encoding="utf-8") as f:
                data = json.load(f)
        except Exception as e:                   # reported, never guessed around
            return web.json_response({"ok": False, "error": "cannot read %s (%s)" % (p, e)})
        text = data.get(part) if isinstance(data, dict) else None
        return web.json_response({"ok": True, "checkpoint": ckpt, "part": part, "exists": isinstance(text, str),
                                  "text": text if isinstance(text, str) else "",
                                  "sources": str((data or {}).get("sources") or "")})

    @routes.post("/freedom/ckptkeywords/save")
    async def _kw_save(request):
        body = await request.json()
        ckpt = str(body.get("ckpt") or "").strip()
        part = str(body.get("part") or "")
        if not ckpt:
            return web.json_response({"ok": False, "error": "No model loaded in STEP 1c."})
        if part not in KW_PARTS:
            return web.json_response({"ok": False, "error": "unknown part '%s'" % part})
        if ckpt not in folder_paths.get_filename_list("checkpoints"):
            return web.json_response({"ok": False, "error": "'%s' is not a checkpoint ComfyUI knows." % ckpt})
        p = _kw_path(ckpt)
        entry = {}
        if os.path.isfile(p):
            try:
                with open(p, encoding="utf-8") as f:
                    entry = json.load(f) or {}
            except Exception as e:
                return web.json_response({"ok": False, "error": "cannot read the old entry (%s) - not saved" % e})
        entry["checkpoint"] = ckpt
        entry[part] = str(body.get("text") or "").strip()
        os.makedirs(KW_STORE, exist_ok=True)
        tmp = p + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(entry, f, indent=2, ensure_ascii=False)
        os.replace(tmp, p)
        log.info("[Freedom] STEP %s: saved for %s -> %s", KW_PARTS[part], ckpt, p)
        return web.json_response({"ok": True, "text": entry[part]})

    # STEP 1c "Add model" button (user, 2026-10-03) - model_adder.py
    from . import model_adder
    model_adder.add_routes(routes, web)
except Exception as e:                       # pragma: no cover
    log.warning("[Freedom] Checkpoint starting words: routes not added (%s)", e)
