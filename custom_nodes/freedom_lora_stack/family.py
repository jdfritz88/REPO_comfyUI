# =============================================================================
# FREEDOM SYSTEM - model FAMILY for the LoRA bank (user, 2026-10-03, CLAUDE.md
# "LoRA bank: a LoRA shows only for models of its own family").
#
# Families: "sdxl" (plain SDXL), "pony", "illustrious" (NoobAI counts as Illustrious),
# "sd15", "other". Always from facts, never from a file name:
#   1. the maker's own Civitai page, found by the file's SHA256 (baseModel of that version);
#   2. for a LoRA not on Civitai: the training notes inside the file - the trained-on model's
#      fingerprint (ss_new_sd_model_hash) looked up on Civitai the same way;
#   3. otherwise "unknown" - the bank then hides it and says why.
# Every Civitai look-up gives one of THREE answers (user, 2026-11-04, Q91 = 1): found; "not on Civitai"
# (Civitai's own 404 "Model not found" - only this counts as not found); or FAILED (no internet, Civitai busy,
# a server error, a time-out, an answer without a model number). A failed look-up is never stored: the file
# shows as "failed" (the bank hides it) until the next check - workflow opens or STEP 1c's model changes.
# Each answer is stored once (it never changes for the same file) in our folders:
#   user/default/model_family/<checkpoint>.json   user/default/lora_info/<lora>.json
# A LoRA's entry also keeps the maker's description, shown under its row in the bank.
# Since 2026-11-10 (user, Q152-Q155: "If there is data, its supposed to go somewhere!") a LoRA's entry keeps every
# piece the 6c box shows: the maker's WHOLE description (no cut, no lines left out - Q151 = 1), every trigger word set
# on its own (trainedWords), the maker's name, the Civitai model and version numbers, the publish date, Civitai's
# exact base-model name, the tags, and each of the maker's example pictures with its saved settings (prompt,
# don't-want words, the strength this LoRA was used at, seed, clip skip, other LoRAs, link). One picture is downloaded
# for the box. A LoRA not on Civitai is also looked for on Hugging Face (same file = same fingerprint).
# Entries stored before then (no "fields_version") are looked up again once.
# Lookups run in one background thread, so the bank never waits on the network.
# =============================================================================
import hashlib
import html
import json
import logging
import os
import re
import ssl
import struct
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

import folder_paths

log = logging.getLogger("freedom_lora_stack")
USER = os.path.join(folder_paths.get_user_directory(), "default")
CK_STORE = os.path.join(USER, "model_family")
LORA_STORE = os.path.join(USER, "lora_info")
PIC_STORE = os.path.join(LORA_STORE, "pictures")      # one Civitai picture per LoRA, for its 6c box
FIELDS_VERSION = 2                                     # entries older than this are looked up again (2026-11-10)
UA = {"User-Agent": "FreedomSystem-ComfyUI-LoraBank/1.0"}
PROMO = re.compile(r"whop|discord|patreon|buzz|ko-fi|kofi|support me|subscribe|follow me|like this model|"
                   r"review this|notification|pro version|early access|onsite generation|tensor\.art|"
                   r"shakker|mage\.space|seaart|donate|paypal|fiverr|buy me a coffee|commission", re.I)
_lock = threading.Lock()
_pending = set()
_worker = None
_failed = {}                                   # (kind, name) -> why its last look-up failed; never stored on disk

FOUND, NOT_ON_CIVITAI, FAILED = "found", "not on Civitai", "failed"


class LookupFailed(Exception):
    """The look-up broke - not an answer about the file, so nothing is stored."""


def _safe(name):
    return re.sub(r'[\\/:*?"<>|]+', "_", str(name or "")).strip() or "_"


def normalize(base):
    """Civitai's baseModel text -> our family."""
    b = str(base or "").lower()
    if not b:
        return "unknown"
    if "pony" in b:
        return "pony"
    if "illustrious" in b or "noobai" in b:
        return "illustrious"
    if b.startswith("sdxl") or b.startswith("sd xl"):
        return "sdxl"
    if b.startswith("sd 1") or b.startswith("sd1"):
        return "sd15"
    if b.startswith("qwen"):                   # Civitai's base model "Qwen" (Qwen-Image / Qwen-Image-Edit), 2026-11-16
        return "qwen"
    return "other"


LABEL = {"sdxl": "plain SDXL", "pony": "Pony", "illustrious": "Illustrious / NoobAI",
         "sd15": "SD 1.5", "qwen": "Qwen-Image / Qwen-Image-Edit", "other": "another family", "unknown": "unknown",
         "failed": "not known yet (the Civitai look-up failed)"}


def _ctx():
    try:
        import certifi                         # the Windows store fails Civitai (measured 2026-10-03)
        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        return ssl.create_default_context()


def _get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60, context=_ctx()) as r:
        return json.loads(r.read().decode("utf-8"))


def _by_hash(sha):
    """Civitai's answer for this fingerprint: (FOUND, version) / (NOT_ON_CIVITAI, None) / (FAILED, why)."""
    try:
        v = _get("https://civitai.com/api/v1/model-versions/by-hash/" + sha)
    except urllib.error.HTTPError as e:
        if e.code == 404:                      # measured 2026-11-04: 404 {"error":"Model not found"}
            return NOT_ON_CIVITAI, None
        return FAILED, "Civitai answered HTTP %d" % e.code
    except Exception as e:
        return FAILED, str(e) or type(e).__name__
    if isinstance(v, dict) and v.get("modelId"):
        return FOUND, v
    return FAILED, "Civitai's answer had no model number"


def _found(sha):
    """The version Civitai has for this fingerprint, or None when Civitai says it has none. Raises
    LookupFailed when the look-up itself broke."""
    answer, v = _by_hash(sha)
    if answer == FAILED:
        raise LookupFailed(v)
    return v if answer == FOUND else None


def _plain(htm):
    t = re.sub(r"<(br|/p|/li|/h\d|/div)[^>]*>", "\n", htm or "", flags=re.I)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    lines = [re.sub(r"\s+", " ", l).strip() for l in t.split("\n")]
    return " / ".join(l for l in lines if l and not PROMO.search(l))


def _plain_all(htm):
    """The maker's description as plain text, EVERY line kept (user, 2026-11-10, Q151 = 1: the maker's description)."""
    t = re.sub(r"<(br|/p|/li|/h\d|/div)[^>]*>", "\n", htm or "", flags=re.I)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    lines = [re.sub(r"[ \t\r\f\v]+", " ", l).strip() for l in t.split("\n")]
    return "\n".join(l for l in lines if l)


def _pictures(v):
    """Each of the maker's example pictures of this version with its saved settings. The link is the picture's
    Civitai page: the number at the end of its address is the picture's id (checked 2026-11-10 against Civitai's
    images API: .../24643833.jpeg -> id 24643833). "This LoRA" in a picture's list is found by the file's own
    hashes that Civitai lists for this version (AutoV1/V2/V3, SHA256 ...), or by the version number."""
    mine = {str(h).lower() for f in v.get("files") or [] for h in (f.get("hashes") or {}).values() if h}
    out = []
    for im in v.get("images") or []:
        url = str(im.get("url") or "")
        m = re.search(r"/(\d+)\.\w+$", url)
        meta = im.get("meta") or {}
        used, others = None, []
        for r in meta.get("resources") or []:
            if str(r.get("type") or "").lower() != "lora":
                continue
            if str(r.get("hash") or "").lower() in mine:
                used = r.get("weight")
            else:
                others.append("%s (strength %s)" % (r.get("name") or "a LoRA with no name",
                                                    r.get("weight") if r.get("weight") is not None else "not saved"))
        for r in meta.get("civitaiResources") or []:
            if str(r.get("type") or "").lower() != "lora":
                continue
            if r.get("modelVersionId") == v.get("id"):
                used = r.get("weight", used)
            else:
                others.append("Civitai LoRA version %s%s (strength %s)" % (
                    r.get("modelVersionId"), (" " + r["modelVersionName"]) if r.get("modelVersionName") else "",
                    r.get("weight") if r.get("weight") is not None else "not saved"))
        out.append({"link": ("https://civitai.com/images/" + m.group(1)) if m else "",
                    "url": url, "type": im.get("type") or "image", "has_settings": bool(meta),
                    "prompt": meta.get("prompt") or "", "negative": meta.get("negativePrompt") or "",
                    "strength": used, "seed": meta.get("seed"), "clip_skip": meta.get("clipSkip"),
                    "other_loras": others})
    return out


def _save_picture(name, pics):
    """Download the first still picture (450 px wide) for the 6c box. Returns (file name, what happened)."""
    for p in pics:
        if p.get("type") != "image" or not p.get("url"):
            continue
        url = p["url"].replace("/original=true/", "/width=450/")
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=60, context=_ctx()) as r:
                data, ctype = r.read(), r.headers.get("Content-Type", "")
        except Exception as e:
            raise LookupFailed("the picture download: %s" % (str(e) or type(e).__name__))
        ext = {"image/png": ".png", "image/webp": ".webp", "image/gif": ".gif"}.get(ctype.split(";")[0].strip(), ".jpg")
        os.makedirs(PIC_STORE, exist_ok=True)
        fn = _safe(name) + ext
        for old in os.listdir(PIC_STORE):
            if old.startswith(_safe(name) + ".") and old != fn:
                try:
                    os.remove(os.path.join(PIC_STORE, old))
                except OSError:
                    pass
        with open(os.path.join(PIC_STORE, fn), "wb") as fh:
            fh.write(data)
        return fn, "picture %s" % (p.get("link") or url)
    return "", "the maker's Civitai page has no still picture for this version"


def _hf(name, sha):
    """A LoRA not on Civitai: a Hugging Face repo that holds the exact same file (same SHA256). Returns
    (repo, the maker's model card text) or (None, ""). Raises LookupFailed when Hugging Face could not be asked."""
    stem = os.path.splitext(os.path.basename(name))[0]
    try:
        hits = _get("https://huggingface.co/api/models?limit=5&search=" + urllib.parse.quote(stem[:60]))
    except Exception as e:
        raise LookupFailed("Hugging Face search: %s" % (str(e) or type(e).__name__))
    for h in hits or []:
        rid = h.get("id")
        if not rid:
            continue
        try:
            info = _get("https://huggingface.co/api/models/%s?blobs=true" % rid)
        except urllib.error.HTTPError as e:
            if e.code in (401, 403, 404):      # a locked or gone repo: it is not checked
                continue
            raise LookupFailed("Hugging Face %s: HTTP %d" % (rid, e.code))
        except Exception as e:
            raise LookupFailed("Hugging Face %s: %s" % (rid, str(e) or type(e).__name__))
        if any((s.get("lfs") or {}).get("sha256") == sha for s in info.get("siblings") or []):
            card = ""
            try:
                req = urllib.request.Request("https://huggingface.co/%s/raw/main/README.md" % rid, headers=UA)
                with urllib.request.urlopen(req, timeout=60, context=_ctx()) as r:
                    card = r.read().decode("utf-8", "replace")
                card = re.sub(r"\A---\n.*?\n---\n", "", card, flags=re.S).strip()   # the file settings block at its top
            except urllib.error.HTTPError:
                card = ""
            except Exception as e:
                raise LookupFailed("Hugging Face model card %s: %s" % (rid, str(e) or type(e).__name__))
            return rid, card
    return None, ""


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(16 * 1024 * 1024), b""):
            h.update(b)
    return h.hexdigest()


def _meta(path):
    try:
        with open(path, "rb") as fh:
            n = struct.unpack("<Q", fh.read(8))[0]
            return (json.loads(fh.read(n)).get("__metadata__") or {})
    except Exception:
        return {}


def _stamp(path):
    """Size and date of the file when it was checked - a replaced file is checked again."""
    try:
        st = os.stat(path)
        return {"size": st.st_size, "mtime": int(st.st_mtime)}
    except OSError:
        return {}


def _read(store, name):
    p = os.path.join(store, _safe(name) + ".json")
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def _write(store, name, data):
    os.makedirs(store, exist_ok=True)
    p = os.path.join(store, _safe(name) + ".json")
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    os.replace(tmp, p)


def _model_path(name):
    """A checkpoint (STEP 1c), or a separate diffusion model such as STEP 12's Qwen editor (picture_conversion,
    2026-11-16), which ComfyUI keeps in its "diffusion_models" folders."""
    return folder_paths.get_full_path("checkpoints", name) or folder_paths.get_full_path("diffusion_models", name)


def _file_facts(path):
    """What the file itself says it is, when Civitai has no page for it: a GGUF file names its architecture
    (general.architecture, read with the gguf package that ComfyUI-GGUF uses); a safetensors file is read by the
    folder inspector's layout check. Only the Qwen-Image architecture is turned into a family here."""
    if path.lower().endswith(".gguf"):
        try:
            import gguf
            f = gguf.GGUFReader(path).fields.get("general.architecture")
            arch = f.contents() if f is not None else ""
        except Exception as e:
            return "unknown", "the file's own information could not be read (%s)" % e
        if arch == "qwen_image":
            return "qwen", "inside the file: GGUF general.architecture = qwen_image"
        return "unknown", "inside the file: GGUF general.architecture = %s" % (arch or "not written")
    return "unknown", ""


def _check_checkpoint(name):
    path = _model_path(name)
    if not path:
        return
    sha = _sha256(path)
    v = _found(sha)
    if v:
        entry = {"checkpoint": name, "sha256": sha, "family": normalize(v.get("baseModel")),
                 "base_model": v.get("baseModel"), "source": "civitai.com/models/%s (%s)" % (v["modelId"], v.get("name"))}
    else:
        fam, why = _file_facts(path)
        entry = {"checkpoint": name, "sha256": sha, "family": fam,
                 "source": "not found on Civitai by fingerprint" + ("; " + why if why else "")}
    entry["checked"] = time.strftime("%Y-%m-%d %H:%M")
    entry.update(_stamp(path))
    _write(CK_STORE, name, entry)
    log.info("[Freedom] LoRA bank: family of checkpoint %s = %s (%s)", name, entry["family"], entry["source"])


def _check_lora(name):
    path = folder_paths.get_full_path("loras", name)
    if not path:
        return
    sha = _sha256(path)
    entry = {"lora": name, "sha256": sha, "checked": time.strftime("%Y-%m-%d %H:%M"), **_stamp(path),
             "fields_version": FIELDS_VERSION}
    v = _found(sha)
    if v:
        m = {}
        try:
            m = _get("https://civitai.com/api/v1/models/%s" % v["modelId"])
        except urllib.error.HTTPError as e:
            if e.code != 404:                  # 404 = the maker's page is gone: an answer, kept without it
                raise LookupFailed("the maker's Civitai page: HTTP %d" % e.code)
        except Exception as e:
            raise LookupFailed("the maker's Civitai page: %s" % (str(e) or type(e).__name__))
        desc = "\n\n".join(x for x in (_plain_all(m.get("description")), _plain_all(v.get("description"))) if x)
        words = [str(w).strip() for w in v.get("trainedWords") or [] if str(w).strip()]
        pics = _pictures(v)
        pic, pic_how = _save_picture(name, pics)
        entry.update(family=normalize(v.get("baseModel")), base_model=v.get("baseModel"),
                     source="maker's Civitai page: civitai.com/models/%s (%s)" % (v["modelId"], v.get("name")),
                     link="https://civitai.com/models/%s?modelVersionId=%s" % (v["modelId"], v.get("id")),
                     title=m.get("name") or (v.get("model") or {}).get("name") or "",
                     version_name=v.get("name") or "", model_id=v.get("modelId"), version_id=v.get("id"),
                     published=str(v.get("publishedAt") or "")[:10],
                     maker=(m.get("creator") or {}).get("username") or "",
                     tags=[str(t) for t in m.get("tags") or []],
                     trigger=", ".join(words), triggers=words,
                     description=desc or "The maker's page has no description.",
                     pictures=pics, picture=pic, picture_how=pic_how)
    else:
        meta = _meta(path)
        trained = meta.get("ss_new_sd_model_hash") or ""
        tv = _found(trained) if re.fullmatch(r"[0-9a-fA-F]{64}", trained or "") else None
        base_ver = str(meta.get("ss_base_model_version") or "")
        if tv:
            fam, src = normalize(tv.get("baseModel")), "training notes: trained on %s (civitai.com/models/%s, %s)" % (
                (tv.get("model") or {}).get("name") or "?", tv["modelId"], tv.get("baseModel"))
        elif base_ver.startswith("sd_v1") or base_ver.startswith("sd_v2"):
            fam, src = "sd15", "training notes: base %s" % base_ver
        else:
            fam, src = "unknown", "not on Civitai, and the training notes name no model that can be looked up"
        repo, card = _hf(name, sha)
        entry.update(family=fam, source=src, title=meta.get("modelspec.title") or meta.get("ss_output_name") or "",
                     trigger="", triggers=[], picture="", pictures=[],
                     picture_how="not on Civitai - no picture", training_notes=meta)
        if repo:
            entry.update(source=src + "; the same file is on Hugging Face: huggingface.co/" + repo,
                         link="https://huggingface.co/" + repo, maker=repo.split("/")[0],
                         description=card or "The Hugging Face page huggingface.co/%s has no model card." % repo)
        else:
            entry["description"] = ("Not on Civitai, and no Hugging Face page holds this exact file - no maker's "
                                    "description found. " + src)
    _write(LORA_STORE, name, entry)
    log.info("[Freedom] LoRA bank: family of LoRA %s = %s (%s)", name, entry["family"], entry["source"])


def check_lora_now(name):
    """Add LoRA: look one LoRA up right away, in the caller's thread. Returns (ok, entry or why it failed)."""
    try:
        _check_lora(name)
    except LookupFailed as e:
        with _lock:
            _failed[("lora", name)] = str(e)
        return False, str(e)
    with _lock:
        _failed.pop(("lora", name), None)
    return True, _read(LORA_STORE, name)


def _run(jobs):
    for kind, name in jobs:
        try:
            (_check_checkpoint if kind == "ckpt" else _check_lora)(name)
            with _lock:
                _failed.pop((kind, name), None)
        except LookupFailed as e:
            with _lock:
                _failed[(kind, name)] = str(e)
            log.warning("[Freedom] LoRA bank: Civitai look-up FAILED for %s %s (%s) - nothing saved, "
                        "tried again at the next check", kind, name, e)
        except Exception as e:
            log.warning("[Freedom] LoRA bank: could not check %s %s (%s)", kind, name, e)
        finally:
            with _lock:
                _pending.discard((kind, name))
        time.sleep(1.0)                        # stay well under Civitai's request limit


def _queue(kind, name):
    global _worker
    with _lock:
        if (kind, name) in _pending:
            return
        _pending.add((kind, name))
        if _worker is None:
            _worker = threading.Thread(target=_drain, daemon=True, name="freedom-lora-family")
            _worker.start()


def _drain():
    while True:
        with _lock:
            job = next(iter(_pending), None)
        if job is None:
            break
        _run([job])
    global _worker
    with _lock:
        _worker = None


def checkpoint_family(name):
    e = _read(CK_STORE, name)
    if e:
        return e
    with _lock:
        why = _failed.get(("ckpt", name))
    if why is not None:                        # not asked again until the next check
        return {"checkpoint": name, "family": "failed",
                "source": "Civitai look-up failed (%s) - tried again at the next check" % why}
    _queue("ckpt", name)
    return {"checkpoint": name, "family": "checking", "source": "fingerprint lookup running"}


def lora_info(name):
    e = _read(LORA_STORE, name)
    if e:
        return e
    with _lock:
        why = _failed.get(("lora", name))
    if why is not None:
        return {"lora": name, "family": "failed",
                "source": "Civitai look-up failed (%s) - tried again at the next check" % why,
                "description": "Not known yet: the Civitai look-up failed (%s). It is tried again when the "
                               "workflow opens or the model in STEP 1c changes." % why}
    _queue("lora", name)
    return {"lora": name, "family": "checking", "source": "fingerprint lookup running",
            "description": "Checking this LoRA's family and description..."}


def pending():
    with _lock:
        return len(_pending)


# --------------------------------------------------------------------------- #
# Automatic check (user, 2026-10-04: "a process that does this automatically when comfy
# launches, it should check for new loras and locate the correct information, and hide the
# lora from incompatible models").
# WHEN (user, 2026-10-30, Q41 = 1): no timer any more. The page asks (route /freedom/lorastack/check)
# when the workflow opens and whenever STEP 1c's model changes. Each time, the LOADED model and every
# LoRA (not the trained faces under faces/) are compared with what is stored; a file never checked, or
# whose size or date changed, is looked up again by its fingerprint (the queue above). When anything new
# turns up - and at the first check after ComfyUI starts - LoRA Manager (if installed) is asked to
# rescan and to fetch its own Civitai info and preview for the files it does not know yet (its "fetch
# all" only fetches models it has not identified). Results go to the ComfyUI log.
# STATUS is read by the STEP 7e WATCHER (route /freedom/lorastack/autocheck).
# --------------------------------------------------------------------------- #
STATUS = {"state": "waiting for the workflow", "last": "", "new": [], "lm": "",
          "started": time.strftime("%Y-%m-%d %H:%M:%S")}
_check_lock = threading.Lock()
_check_running = False
_check_again = None                                   # a model asked for while a check was running
_first_done = False


def _is_face(name):
    return name.replace("\\", "/").lower().startswith("faces/")


def _needs_check(store, name, kind):
    e = _read(store, name)
    if not e:
        return True
    if store == LORA_STORE and int(e.get("fields_version") or 0) < FIELDS_VERSION:
        return True                                         # stored before 2026-11-10: look up every piece again
    if "size" not in e:                                     # stored before the stamp existed: keep it
        return False
    path = _model_path(name) if kind == "checkpoints" else folder_paths.get_full_path(kind, name)
    st = _stamp(path) if path else {}
    return bool(st) and (st.get("size") != e.get("size") or st.get("mtime") != e.get("mtime"))


def _lm_port():
    try:
        from server import PromptServer
        return int(getattr(PromptServer.instance, "port", 8188) or 8188)
    except Exception:
        return 8188


def _lm_call(method, path):
    req = urllib.request.Request("http://127.0.0.1:%d%s" % (_lm_port(), path), method=method,
                                 data=b"{}" if method == "POST" else None,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=1800) as r:
        return json.loads(r.read().decode("utf-8") or "{}")


def _lora_manager_installed():
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.isdir(os.path.join(here, "ComfyUI-Lora-Manager"))


def _scan_once(checkpoint, first):
    new = []
    jobs = [("checkpoints", CK_STORE, "ckpt", [checkpoint] if checkpoint else [])]
    try:
        jobs.append(("loras", LORA_STORE, "lora", folder_paths.get_filename_list("loras")))
    except Exception:
        pass
    for kind, store, label, names in jobs:
        for name in names:
            if label == "lora" and _is_face(name):
                continue
            if _needs_check(store, name, kind):
                new.append("%s %s" % (label, name))
                with _lock:
                    _failed.pop((label, name), None)   # this check asks again
                _queue(label, name)
    STATUS.update(new=new, last=time.strftime("%Y-%m-%d %H:%M:%S"))
    log.info("[Freedom] LoRA bank check for %s: %s", checkpoint or "(no model)",
             ("%d new or changed file(s) - looking them up: %s" % (len(new), "; ".join(new))) if new
             else "nothing new")
    if (new or first) and _lora_manager_installed():
        results = []
        for prefix in ("loras", "checkpoints"):
            try:
                _lm_call("GET", "/api/lm/%s/scan" % prefix)
                r = _lm_call("POST", "/api/lm/%s/fetch-all-civitai" % prefix)
                results.append("%s: %s" % (prefix, r.get("message") or r.get("success")))
            except Exception as e:
                results.append("%s: could not ask LoRA Manager (%s)" % (prefix, e))
        STATUS["lm"] = "; ".join(results)
        log.info("[Freedom] LoRA bank check: LoRA Manager - %s", STATUS["lm"])


def _check_thread(checkpoint):
    global _check_running, _check_again, _first_done
    while True:
        STATUS["state"] = "checking"
        try:
            _scan_once(checkpoint, not _first_done)
            _first_done = True
        except Exception as e:
            log.warning("[Freedom] LoRA bank check failed (%s)", e)
        STATUS["state"] = "looking up" if pending() else "up to date"
        while pending():                                     # report "up to date" only when done
            time.sleep(2)
        STATUS["state"] = "up to date"
        with _check_lock:
            if _check_again is None:
                _check_running = False
                return
            checkpoint, _check_again = _check_again, None


def check_now(checkpoint):
    """The page asks: the workflow opened, or STEP 1c's model changed (user, 2026-10-30, Q41 = 1)."""
    global _check_running, _check_again
    with _check_lock:
        if _check_running:
            _check_again = checkpoint or ""
            return auto_status()
        _check_running = True
    threading.Thread(target=_check_thread, args=(checkpoint,), daemon=True, name="freedom-lora-check").start()
    return auto_status()


def auto_status():
    with _lock:
        failed = ["%s %s (%s)" % (k, n, why) for (k, n), why in sorted(_failed.items())]
    return {**STATUS, "pending": pending(), "failed": failed}
