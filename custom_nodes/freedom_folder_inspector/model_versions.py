# =============================================================================
# FREEDOM SYSTEM - model versions for the Add buttons (user, 2026-11-19; plan: logs/add_button_versions_2026-11-19/PLAN.md)
#
# Shared by Add checkpoint/model (freedom_checkpoint_prefix/model_adder.py) and Add LoRA (freedom_lora_stack/nodes.py).
# Loaded by file path through load() below, so both packages use ONE copy.
#
#   D1  A version is decided by facts only, never by the file name:
#       Civitai: same model_id, different version_id.  Hugging Face: same repo + same path in it, different sha256.
#       Older/newer: Civitai "published" date (else the bigger version_id); Hugging Face: the file's commit date.
#   D4  ask_choice(): the Add job pauses and the page shows a popup (the login popup's wait, made general).
#   D5  carry_over(): the new look-up's facts win; a fact only the old version had is kept unless the maker's update
#       notes say it was removed; the user's own words and edits are always kept; saved presets and workflows that
#       name the old file are pointed at the new one (backups first).
# =============================================================================
import json
import os
import re
import shutil
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

import folder_paths

USER = os.path.join(folder_paths.get_user_directory(), "default")
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BACKUPS = os.path.join(REPO, "_backups", "add_button_versions")
INFO_STORE = os.path.join(USER, "model_info")            # records of split model parts (D3)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) FreedomSystem-ComfyUI/1.0"}
ASK_WAIT = 15 * 60


def _safe(name):
    return re.sub(r'[\\/:*?"<>|]+', "_", str(name or "")).strip() or "_"


def read_json(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    os.replace(tmp, path)


# --------------------------------------------------------------------------- #
# Web look-ups (three answers, as model_adder.gather: found / not there / FAILED - a failure raises)
# --------------------------------------------------------------------------- #
def _ctx():
    # the same as model_adder._ctx (measured 2026-10-03): Windows' own certificate list fails Civitai with
    # "certificate has expired"; the certifi list in ComfyUI's venv works (seen again here on 2026-11-19).
    import ssl
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        return ssl.create_default_context()


def _get(url, data=None):
    req = urllib.request.Request(url, headers=dict(UA, **({"Content-Type": "application/json"} if data else {})),
                                 data=json.dumps(data).encode() if data is not None else None)
    with urllib.request.urlopen(req, timeout=60, context=_ctx()) as r:
        return json.loads(r.read().decode("utf-8"))


def civitai_by_hash(sha):
    """{"model_id", "version_id", "version", "model", "published", "base"} or None (Civitai: 404 = not there)."""
    try:
        v = _get("https://civitai.com/api/v1/model-versions/by-hash/" + sha)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise
    return {"model_id": v.get("modelId"), "version_id": v.get("id"), "version": v.get("name"),
            "model": (v.get("model") or {}).get("name"), "published": (v.get("publishedAt") or "")[:10],
            "base": v.get("baseModel")}


def _hf_terms(stem, base):
    toks = re.split(r"[_\-\s]+", stem.lower())
    out = []
    for i in range(len(toks), 0, -1):
        t = "-".join(toks[:i])
        if len(t) >= 4 and t not in out:
            out.append(t)
    if base and base not in ("unknown", "any"):
        out.append(base.lower())
    return out


def hf_find(stem, sha, base="", known_repos=(), max_repos=40):
    """Find the Hugging Face repo holding a file with this exact sha256 (LFS oid). Candidates: repos already proved
    for other installed files, then Hugging Face's own search by the file's name parts and the model family.
    Returns {"repo", "path", "commit", "date", "title"} or None (no repo holds it). A broken look-up raises."""
    seen, order = set(), []
    for r in known_repos:
        if r and r not in seen:
            seen.add(r); order.append(r)
    for term in _hf_terms(stem, base):
        try:
            hits = _get("https://huggingface.co/api/models?search=%s&limit=20&sort=downloads"
                        % urllib.parse.quote(term))
        except urllib.error.HTTPError:
            continue
        for h in hits:
            r = h.get("id") or h.get("modelId")
            if r and r not in seen:
                seen.add(r); order.append(r)
        if len(order) >= max_repos:
            break
    for repo in order[:max_repos]:
        try:
            tree = _get("https://huggingface.co/api/models/%s/tree/main?recursive=true" % repo)
        except urllib.error.HTTPError:
            continue
        for e in tree:
            if ((e.get("lfs") or {}).get("oid") or "").lower() == sha.lower():
                info = hf_path_info(repo, e["path"])
                return dict(repo=repo, path=e["path"], **info)
    return None


def hf_path_info(repo, path):
    """The last commit that changed one file: {"commit", "date", "title"}."""
    try:
        d = _get("https://huggingface.co/api/models/%s/paths-info/main" % repo, {"paths": [path], "expand": True})
        lc = (d[0] if d else {}).get("lastCommit") or {}
        return {"commit": lc.get("id"), "date": (lc.get("date") or "")[:19], "title": lc.get("title") or ""}
    except Exception:
        return {"commit": None, "date": "", "title": ""}


def hf_current_sha(repo, path):
    """The sha256 of that path on the repo's main branch now (to tell whether an installed copy is the latest)."""
    for e in _get("https://huggingface.co/api/models/%s/tree/main?recursive=true" % repo):
        if e.get("path") == path:
            return ((e.get("lfs") or {}).get("oid") or "").lower()
    return None


# --------------------------------------------------------------------------- #
# D1: which installed files are other versions of the same model
# --------------------------------------------------------------------------- #
def _newer(a, b):
    """True when version a is newer than b (facts: dates first, then Civitai's version number)."""
    da, db = (a.get("published") or a.get("hf_date") or ""), (b.get("published") or b.get("hf_date") or "")
    if da and db and da != db:
        return da > db
    try:
        return int(a.get("version_id") or 0) > int(b.get("version_id") or 0)
    except Exception:
        return False


def same_model(a, b):
    if a.get("sha256") and a.get("sha256") == b.get("sha256"):
        return False                                        # the very same file, not another version
    if (a.get("kind") or "checkpoints") != (b.get("kind") or "checkpoints"):
        return False    # two different parts (e.g. main model and decoder under one Civitai model) are not versions
    if a.get("model_id") and a.get("model_id") == b.get("model_id"):
        return a.get("version_id") != b.get("version_id")
    if a.get("hf_repo") and a.get("hf_repo") == b.get("hf_repo") and a.get("hf_path") == b.get("hf_path"):
        return True
    return False


def split_versions(new, installed):
    """new / installed: dicts with name, model_id, version_id, published, hf_repo, hf_path, hf_date, sha256.
    Returns (older, newer) - the installed files that are older / newer versions of the new one."""
    older, newer = [], []
    for e in installed:
        if e.get("name") == new.get("name") or not same_model(new, e):
            continue
        (newer if _newer(e, new) else older).append(e)
    return older, newer


def checkpoint_entries(exclude=""):
    """Installed checkpoints with their Civitai ids (from 1c's description records) and split parts (model_info)."""
    out = []
    for f in os.listdir(os.path.join(USER, "checkpoint_description")) if os.path.isdir(os.path.join(USER, "checkpoint_description")) else []:
        d = read_json(os.path.join(USER, "checkpoint_description", f)) or {}
        name = d.get("checkpoint")
        if not name or name == exclude or not folder_paths.get_full_path("checkpoints", name):
            continue
        c = d.get("civitai") or {}
        fam = read_json(os.path.join(USER, "model_family", _safe(name) + ".json")) or {}
        out.append({"name": name, "kind": "checkpoints", "model_id": c.get("model_id"), "version_id": c.get("version_id"),
                    "version": c.get("version"), "published": c.get("published"), "sha256": fam.get("sha256")})
    for f in os.listdir(INFO_STORE) if os.path.isdir(INFO_STORE) else []:
        d = read_json(os.path.join(INFO_STORE, f)) or {}
        if d.get("file") and d.get("file") != exclude and folder_paths.get_full_path(d.get("kind") or "", d["file"]):
            out.append(dict(d, name=d["file"]))
    return out


def lora_entries(store, exclude=""):
    out = []
    for f in os.listdir(store) if os.path.isdir(store) else []:
        if not f.endswith(".json"):
            continue
        d = read_json(os.path.join(store, f)) or {}
        name = d.get("lora")
        if not name or name == exclude or not folder_paths.get_full_path("loras", name):
            continue
        out.append({"name": name, "kind": "loras", "model_id": d.get("model_id"), "version_id": d.get("version_id"),
                    "version": d.get("version_name"), "published": d.get("published"), "sha256": d.get("sha256")})
    return out


def describe(e):
    bits = [e.get("version") and "version %s" % e["version"],
            (e.get("published") or e.get("hf_date")) and "from %s" % (e.get("published") or e.get("hf_date"))[:10],
            e.get("hf_repo") and "Hugging Face %s" % e["hf_repo"],
            e.get("model_id") and "Civitai model %s" % e["model_id"]]
    return "%s (%s)" % (e["name"], ", ".join(b for b in bits if b))


# --------------------------------------------------------------------------- #
# The maker's update notes, and whether they say a feature was removed
# --------------------------------------------------------------------------- #
def update_notes(old, new):
    """The maker's own words between the two versions: Civitai version descriptions newer than the old one up to the
    new one; Hugging Face commit titles and messages after the old file's date. Returns (text, source)."""
    if old.get("model_id"):
        m = _get("https://civitai.com/api/v1/models/%s" % old["model_id"])
        lo, hi = old.get("published") or "", new.get("published") or "9999"
        parts = []
        for v in m.get("modelVersions") or []:
            d = (v.get("publishedAt") or "")[:10]
            if v.get("id") == new.get("version_id") or (lo < d <= hi):
                parts.append("%s: %s" % (v.get("name"), re.sub(r"<[^>]+>", " ", v.get("description") or "")))
        return "\n".join(parts), "civitai.com/models/%s (version notes)" % old["model_id"]
    if old.get("hf_repo"):
        cs = _get("https://huggingface.co/api/models/%s/commits/main" % old["hf_repo"])
        lo = old.get("hf_date") or ""
        parts = ["%s %s" % (c.get("title") or "", c.get("message") or "") for c in cs
                 if (c.get("date") or "")[:19] > lo]
        return "\n".join(parts), "huggingface.co/%s (commit notes)" % old["hf_repo"]
    return "", ""


REMOVED = r"(remov\w*|drop\w*|no longer|deprecat\w*|got rid|eliminat\w*|not needed|unnecessary|discontinu\w*)"
FEATURES = {   # a record field -> the maker's words for that feature
    "starting_words": ["score", "quality tag", "prefix", "starting", "positive"],
    "negative": ["negative"],
    "triggers": ["trigger", "activation"],
    "sizes": ["resolution", "size", "aspect"],
    "text": ["sampler", "steps", "cfg", "scheduler", "settings"],
}


def removed_in_notes(field, notes):
    words = FEATURES.get(field, [field.replace("_", " ")])
    for w in words:
        for m in re.finditer(re.escape(w), notes, re.I):
            win = notes[max(0, m.start() - 100): m.end() + 100]
            if re.search(REMOVED, win, re.I):
                return win.strip().replace("\n", " ")
    return ""


# --------------------------------------------------------------------------- #
# D5: carry information from the old version to the new one
# --------------------------------------------------------------------------- #
EMPTY = re.compile(r"^\s*$|^(not found|nothing found|maker does not say|not stated|the maker (gives|lists|recommends) none)", re.I)


def _empty(v):
    if v is None:
        return True
    if isinstance(v, (list, dict)):
        return len(v) == 0
    return bool(EMPTY.search(str(v)))


def merge_record(old, new, notes, old_name, new_name, user_made=False, name_key="checkpoint", say=None):
    """One record (a JSON dict). Returns the merged dict, or None when neither exists.
    user_made: the whole old record is the user's own (kept as it is, under the new name)."""
    say = say or (lambda *a: None)
    if old is None:
        return new
    if user_made or new is None:
        if not user_made:
            for field in old:
                why = removed_in_notes(field, notes) if field in FEATURES else ""
                if why:
                    say("Left out \"%s\" of %s: the maker's update notes say it was removed (\"%s\")"
                        % (field, old_name, why[:160]), True)
                    return None
        out = dict(old)
        out[name_key] = new_name
        out["carried_over_from"] = old_name + " (" + time.strftime("%Y-%m-%d") + ")"
        return out
    out = dict(new)
    carried = []
    for k, v in old.items():
        if k in (name_key, "carried_over_from") or k.startswith("_") or _empty(v) or not _empty(out.get(k)):
            continue
        why = removed_in_notes(k, notes)
        if why:
            say("Left out \"%s\": the maker's update notes say it was removed (\"%s\")" % (k, why[:160]), True)
            continue
        out[k] = v
        carried.append(k)
    if carried:
        out["carried_over_from"] = "%s: %s (%s)" % (old_name, ", ".join(carried), time.strftime("%Y-%m-%d"))
    return out


def point_references(old_name, new_name, say, skip_dirs=()):
    """Saved presets and workflows in user/default that name the old file now name the new one (backup first)."""
    stamp = time.strftime("%Y-%m-%d_%H%M%S")
    pat = re.compile(r'(?<=["/\\])' + re.escape(old_name) + r'(?=")')
    changed = []
    for root, dirs, files in os.walk(USER):
        rel_root = os.path.relpath(root, USER)
        if rel_root.split(os.sep)[0] in skip_dirs:
            continue
        for f in files:
            if not f.endswith(".json"):
                continue
            p = os.path.join(root, f)
            try:
                with open(p, encoding="utf-8") as fh:
                    t = fh.read()
            except Exception:
                continue
            if not pat.search(t):
                continue
            bak = os.path.join(BACKUPS, stamp, "user_default", os.path.relpath(p, USER))
            os.makedirs(os.path.dirname(bak), exist_ok=True)
            shutil.copy2(p, bak)
            with open(p + ".tmp", "w", encoding="utf-8") as fh:
                fh.write(pat.sub(new_name.replace("\\", "\\\\"), t))
            os.replace(p + ".tmp", p)
            changed.append(os.path.relpath(p, USER))
    if changed:
        say("Pointed %d saved file(s) at %s (backups in %s): %s"
            % (len(changed), new_name, os.path.join(BACKUPS, stamp), "; ".join(changed[:12])
               + (" ..." if len(changed) > 12 else "")))
    else:
        say("No saved preset or workflow names %s." % old_name)
    return changed


# --------------------------------------------------------------------------- #
# D4: the general popup - the Add job waits for the page's answer
# --------------------------------------------------------------------------- #
def ask_choice(job, say, title, paragraphs, options, default):
    """options: [(key, label)], the first is the green one. No answer in 15 minutes -> default."""
    ev = threading.Event()
    job["ask"] = {"id": "%d" % (time.time() * 1000), "kind": "choice", "title": title, "paragraphs": paragraphs,
                  "options": [{"key": k, "label": l} for k, l in options]}
    job["_answer"] = None
    job["_event"] = ev
    before = job.get("state")
    job["state"] = "waiting"
    say("%s - waiting for your answer in the popup" % title, False)
    got = ev.wait(ASK_WAIT)
    job["state"] = before
    ans = job.pop("_answer", None) if got else None
    job.pop("ask", None); job.pop("_event", None)
    if not ans:
        say("No answer in 15 minutes - %s" % dict(options).get(default, default).lower(), False)
        return default
    return ans[0]


def answer(job, body):
    """The page's answer to a choice popup. Returns (ok, error)."""
    ask, ev = job.get("ask"), job.get("_event")
    if not ask or not ev or str(body.get("id")) != ask["id"]:
        return False, "No popup is waiting for an answer."
    choice = body.get("choice")
    if choice not in [o["key"] for o in ask.get("options") or []]:
        return False, "unknown choice"
    job["_answer"] = (choice, None)
    ev.set()
    return True, ""


def offer_removal(job, say, kind_word, new_desc, older, newer):
    """Tell about newer installed versions; ask about each older one. Returns the older entries to remove."""
    for e in newer:
        say("A NEWER version of this %s is already installed: %s. Both are kept; nothing was removed."
            % (kind_word, describe(e)), False)
    remove = []
    for e in older:
        say("An older version of this %s is installed: %s." % (kind_word, describe(e)), False)
        ch = ask_choice(job, say, "An older version of this %s is installed" % kind_word,
                        ["You are adding %s." % new_desc,
                         "This PC already has an older version of the same %s: %s. The maker's own page says they are "
                         "two versions of one %s." % (kind_word, describe(e), kind_word),
                         "Remove the older version: it goes to the Windows Recycle Bin (you can restore it there). "
                         "Your own words, edits and saved settings move to the new version, the maker's newer facts "
                         "replace the old ones, and saved presets and workflows that name the old file are pointed at "
                         "the new one (with backups).",
                         "Keep both: nothing is removed or changed."],
                        [("remove", "Remove the older version"), ("keep", "Keep both")], "keep")
        if ch == "remove":
            remove.append(e)
        else:
            say("Kept the older version %s." % e["name"])
    return remove


_MOD = None


def load():
    """This module, loaded once by file path (the add-on folders are not importable packages of each other)."""
    import sys
    global _MOD
    m = sys.modules.get("freedom_model_versions")
    if m is None:
        import importlib.util
        spec = importlib.util.spec_from_file_location("freedom_model_versions", os.path.abspath(__file__))
        m = importlib.util.module_from_spec(spec)
        sys.modules["freedom_model_versions"] = m
        spec.loader.exec_module(m)
    return m
