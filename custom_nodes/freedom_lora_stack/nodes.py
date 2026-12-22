# =============================================================================
# FREEDOM SYSTEM - LoRA Stack
# A general-purpose LoRA loader for the "everything except her face" LoRAs -
# clothing, styles, poses, objects, whatever. Four rows, always shown (limit
# set by the user 2026-09-25); a row's X empties it. Deliberately
# excludes anything under models/loras/faces/ - those are the trained face
# identities and are picked from the Face Shelf node instead, never from here.
#
# Applies enabled rows onto the model + CLIP passing through, in row order,
# each at its own strength.
#
# The dropdown only offers LoRAs that match the checkpoint actually wired into
# this node - reusing freedom_folder_inspector's real architecture classifier
# (reads the safetensors header, and falls back to tensor shapes when a file
# carries no training metadata) so a Flux or Wan Video LoRA can never be picked
# for an SDXL checkpoint and silently fail at run time.
# =============================================================================
import json
import logging
import os
import re
import shutil
import threading
import time

import folder_paths

try:
    import comfy.sd
    import comfy.utils
    _HAS_COMFY = True
except Exception:                       # pragma: no cover
    _HAS_COMFY = False

try:
    from server import PromptServer
    from aiohttp import web
    _HAS_SERVER = True
except Exception:                       # pragma: no cover
    _HAS_SERVER = False

# Limited to 4 by the user (2026-09-25); all 4 rows are always shown.
MAX_ROWS = 4
STARTER_ROWS = 4


def _is_face_lora(name: str) -> bool:
    return name.replace("\\", "/").lower().startswith("faces/")


def _lora_choices() -> list[str]:
    """Every LoRA file ComfyUI knows about, except the trained face ones."""
    try:
        all_loras = folder_paths.get_filename_list("loras")
    except Exception:
        all_loras = []
    return [f for f in all_loras if not _is_face_lora(f)]


# --------------------------------------------------------------------------- #
# Base-model compatibility, reusing freedom_folder_inspector's classifier.
#
# The two packages are independent custom_nodes folders with no shared package
# structure, so this loads model_inspect.py directly by file path rather than
# assuming ComfyUI puts custom_nodes on sys.path (verified working, not
# guessed - see the sibling package's own header: "pure Python, no ComfyUI
# imports - safe to test alone", which is exactly what makes this safe).
# --------------------------------------------------------------------------- #
_MI = None
_MI_LOAD_TRIED = False


def _model_inspect():
    global _MI, _MI_LOAD_TRIED
    if _MI is not None or _MI_LOAD_TRIED:
        return _MI
    _MI_LOAD_TRIED = True
    try:
        import importlib.util
        here = os.path.dirname(os.path.abspath(__file__))
        target = os.path.normpath(os.path.join(
            here, "..", "freedom_folder_inspector", "model_inspect.py"))
        spec = importlib.util.spec_from_file_location("freedom_model_inspect", target)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _MI = mod
    except Exception as e:                                    # noqa: BLE001
        print(f"[freedom_lora_stack] could not load the compatibility "
              f"classifier ({e}) - compatibility filtering is disabled, "
              f"every LoRA will be offered")
        _MI = None
    return _MI


# path -> (mtime, size, base). Header-only reads are already fast (milliseconds
# even on a multi-GB file), but this avoids re-reading on every dropdown open.
_CLASSIFY_CACHE: dict[str, tuple] = {}


def _base_of(path: str) -> str:
    """This file's base model ('SDXL', 'Flux', 'Wan Video', ... or 'unknown')."""
    mi = _model_inspect()
    if mi is None or not path or not os.path.isfile(path):
        return "unknown"
    try:
        st = os.stat(path)
    except OSError:
        return "unknown"
    key = os.path.abspath(path)
    cached = _CLASSIFY_CACHE.get(key)
    if cached and cached[0] == st.st_mtime and cached[1] == st.st_size:
        return cached[2]
    try:
        base = mi.inspect_file(path).get("base") or "unknown"
    except Exception:                                          # noqa: BLE001
        base = "unknown"
    _CLASSIFY_CACHE[key] = (st.st_mtime, st.st_size, base)
    return base


def _checkpoint_base(checkpoint_name: str) -> str:
    if not checkpoint_name:
        return "unknown"
    try:
        path = folder_paths.get_full_path_or_raise("checkpoints", checkpoint_name)
    except Exception:
        return "unknown"
    return _base_of(path)


def _compatible_choices(checkpoint_name: str) -> dict:
    """
    {"checkpoint_base": ..., "compatible": [names], "unverified": [names],
     "incompatible": [{"name", "base"}]}

    A name never classifiable (or the classifier itself unavailable) is
    "unverified", not silently dropped - an "unsure" verdict is shown with a
    reason, never hidden, matching the Folder Inspector's own principle.
    A checkpoint that cannot be classified disables filtering entirely rather
    than hiding everything - failing open, not closed.
    """
    ck_base = _checkpoint_base(checkpoint_name)
    names = _lora_choices()
    if ck_base == "unknown":
        return {"checkpoint_base": ck_base, "compatible": names,
                "unverified": [], "incompatible": []}

    compatible, unverified, incompatible = [], [], []
    for name in names:
        try:
            path = folder_paths.get_full_path_or_raise("loras", name)
        except Exception:
            unverified.append(name)
            continue
        base = _base_of(path)
        if base == "unknown":
            unverified.append(name)
        elif base == ck_base:
            compatible.append(name)
        else:
            incompatible.append({"name": name, "base": base})
    return {"checkpoint_base": ck_base, "compatible": compatible,
            "unverified": unverified, "incompatible": incompatible}


from . import family as _fam


def _family_choices(checkpoint_name: str) -> dict:
    """The LoRA bank rule (CLAUDE.md, user 2026-10-03): a LoRA is offered only when the loaded
    checkpoint is of the SAME family it was trained for. The architecture check above stays as
    a first gate; then the family (looked up by fingerprint, family.py) must match. Anything
    not offered is listed in "hidden" with its reason - never silently dropped."""
    arch = _compatible_choices(checkpoint_name)
    ck = _fam.checkpoint_family(checkpoint_name)
    ck_family = ck.get("family", "unknown")
    allowed, hidden, info = [], [], {}
    for item in arch["incompatible"]:
        hidden.append({"name": item["name"], "reason": "wrong architecture (%s)" % item["base"]})
    fits = _fits_by_family()
    for name in arch["compatible"] + arch["unverified"]:
        li = _fam.lora_info(name)
        info[name] = box_info(name, li, fits)
        lf = li.get("family")
        if ck_family in ("checking",) or lf == "checking":
            hidden.append({"name": name, "reason": "family still being checked"})
        elif ck_family == "failed" or lf == "failed":       # tried again at the next check (Q91 = 1)
            hidden.append({"name": name, "reason": "the Civitai look-up failed"})
        elif ck_family == "unknown":
            hidden.append({"name": name, "reason": "the loaded model's family is unknown (%s)" % ck.get("source")})
        elif lf == ck_family:
            allowed.append(name)
        else:
            hidden.append({"name": name, "reason": "trained for %s, not %s" % (
                _fam.LABEL.get(lf, lf), _fam.LABEL.get(ck_family, ck_family))})
    return {"loras": allowed, "hidden": hidden, "info": info,
            "checkpoint_base": arch["checkpoint_base"], "family": ck_family,
            "family_label": _fam.LABEL.get(ck_family, ck_family), "family_source": ck.get("source", ""),
            "pending": _fam.pending()}


# --------------------------------------------------------------------------- #
# The 6c box of each LoRA (user, 2026-11-10, Q151-Q155): ONE text box per LoRA with seven fields - Name, Family,
# Source, Description, Trigger words, Models it fits, Extra notes - filled by the script from the look-up
# (family.py), with Edit and Save. Saved edits live in user/default/lora_info_edits/<lora>.json, apart from the
# look-up, so a new look-up never writes over them. Only the fields you changed are kept there.
# --------------------------------------------------------------------------- #
FIELDS = ("name", "family", "source", "description", "trigger", "fits", "notes")
EDITS = os.path.join(_fam.USER, "lora_info_edits")


def _read_edits(name):
    try:
        with open(os.path.join(EDITS, _fam._safe(name) + ".json"), encoding="utf-8") as f:
            d = json.load(f)
        return {k: str(v) for k, v in (d.get("fields") or {}).items() if k in FIELDS}
    except Exception:
        return {}


def _fits_by_family():
    """family -> the installed models of that family (from their fingerprint look-up, family.py)."""
    out = {}
    try:
        names = folder_paths.get_filename_list("checkpoints")
    except Exception:
        names = []
    for ck in names:
        out.setdefault(_fam.checkpoint_family(ck).get("family", "unknown"), []).append(ck)
    return out


def _num(x):
    return "not saved" if x is None or x == "" else str(x)


def auto_fields(name, li, fits):
    """The seven fields as the script fills them, before your edits."""
    fam = li.get("family") or "unknown"
    title = li.get("title") or ""
    name_f = (title or os.path.splitext(os.path.basename(name))[0]) \
        + ((" - version " + li["version_name"]) if li.get("version_name") else "") + "\nFile: " + name
    family_f = "Trained for " + _fam.LABEL.get(fam, fam) + "." \
        + ((' Civitai names its base model "%s".' % li["base_model"]) if li.get("base_model") else "")
    src = [li.get("source") or ""]
    if li.get("link"):
        src.append("Page: " + li["link"])
    if li.get("maker"):
        src.append("Made by: " + li["maker"])
    if li.get("model_id"):
        src.append("Civitai model number %s, version number %s." % (li.get("model_id"), li.get("version_id")))
    if li.get("published"):
        src.append("Published on Civitai: " + li["published"])
    words = li.get("triggers")
    if words is None:                                   # an entry from before 2026-11-10: one line
        words = [li["trigger"]] if li.get("trigger") else []
    if fam in ("checking", "failed"):
        fits_f = "Not known yet - this LoRA's family is still being looked up."
    else:
        mine = [os.path.splitext(c)[0] for c in fits.get(fam, [])]
        fits_f = "\n".join(mine) if mine else "None of the models installed on this PC is of this LoRA's family."
    notes = ["Looked up: " + li["checked"]] if li.get("checked") else []
    if li.get("maker"):
        notes.append("Posted on Civitai by: " + li["maker"])
    if li.get("tags"):
        notes.append("Civitai's tags: " + ", ".join(li["tags"]))
    pics = li.get("pictures") or []
    if pics:
        notes.append("")
        notes.append("The maker's example pictures (%d), with the settings saved in each:" % len(pics))
        for i, p in enumerate(pics, 1):
            notes.append("Picture %d%s: %s" % (i, " (a video)" if p.get("type") == "video" else "",
                                                p.get("link") or p.get("url") or "no link"))
            if not p.get("has_settings"):
                notes.append("  No saved settings.")
                continue
            notes.append("  Prompt: " + (p.get("prompt") or "not saved"))
            notes.append("  Don't-want words: " + (p.get("negative") or "not saved"))
            notes.append("  This LoRA's strength: " + _num(p.get("strength")))
            notes.append("  Seed: %s   Clip skip: %s" % (_num(p.get("seed")), _num(p.get("clip_skip"))))
            notes.append("  Other LoRAs: " + (", ".join(p.get("other_loras") or []) or "none"))
    elif li.get("picture_how"):
        notes.append("Pictures: " + li["picture_how"])
    return {"name": name_f, "family": family_f, "source": "\n".join(x for x in src if x),
            "description": li.get("description") or "", "trigger": "\n".join(words),
            "fits": fits_f, "notes": "\n".join(notes).strip()}


def box_info(name, li, fits):
    auto = auto_fields(name, li, fits)
    edits = _read_edits(name)
    fields = {k: edits.get(k, auto[k]) for k in FIELDS}
    # the words sent to 7e follow the Trigger words field: one word or word set per line
    # (a maker's set often ends with a comma: it is dropped so the joined words never get ",,")
    sets = [l.strip().rstrip(",").strip() for l in fields["trigger"].split("\n") if l.strip().rstrip(",").strip()]
    trig = ", ".join(sets)
    return {"family": li.get("family", ""), "family_label": _fam.LABEL.get(li.get("family"), li.get("family")),
            "source": li.get("source", ""), "title": li.get("title", ""), "description": li.get("description", ""),
            "trigger": trig, "trigger_sets": sets, "fields": fields, "edited": sorted(edits), "auto": auto,
            "picture": bool(li.get("picture")), "picture_how": li.get("picture_how", "")}


class FreedomLoraStack:
    """A growing list of (on/off, LoRA file, strength) rows applied in order.
    Never offers or applies a face LoRA - use the Face Shelf node for that."""

    @classmethod
    def INPUT_TYPES(cls):
        req = {"model": ("MODEL",), "clip": ("CLIP",)}
        opt = {}
        for i in range(1, MAX_ROWS + 1):
            # UNTICKED by default (user, 2026-11-10; was ON since 2026-09-25). Ticked = the LoRA is used and its
            # trigger words go into the Positive Summary Signal (7e).
            opt[f"enabled_{i}"] = ("BOOLEAN", {"default": False})
            opt[f"lora_{i}"] = ("STRING", {"default": "", "multiline": False})
            opt[f"strength_{i}"] = ("FLOAT", {"default": 0.8, "min": -2.0, "max": 2.0, "step": 0.05})
        # the job itself and this node's id: used to find the checkpoint feeding this node, so a
        # LoRA of another family is never applied even if it is still in a row (user, 2026-10-04)
        return {"required": req, "optional": opt, "hidden": {"prompt": "PROMPT", "unique_id": "UNIQUE_ID"}}

    RETURN_TYPES = ("MODEL", "CLIP")
    RETURN_NAMES = ("model", "clip")
    FUNCTION = "run"
    CATEGORY = "Freedom"

    def run(self, model, clip, prompt=None, unique_id=None, **kw):
        m, c = model, clip
        applied, refused, wrong_family = [], [], []
        ckpt = _feeding_checkpoint(prompt, unique_id)
        ck_family = _fam.checkpoint_family(ckpt).get("family", "unknown") if ckpt else "unknown"
        for i in range(1, MAX_ROWS + 1):
            if not kw.get(f"enabled_{i}"):
                continue
            name = (kw.get(f"lora_{i}") or "").strip()
            strength = kw.get(f"strength_{i}", 0.0)
            if not name or not strength:
                continue
            if _is_face_lora(name):
                refused.append(name)
                continue          # defensive: never apply a face LoRA from here
            # same rule as the bank's menu: only a LoRA of the loaded model's own family is applied
            lf = _fam.lora_info(name).get("family", "unknown")
            if ck_family in ("unknown", "checking", "failed") or lf != ck_family:
                wrong_family.append(f"{name} ({_fam.LABEL.get(lf, lf)}; model {ckpt or '?'} is "
                                    f"{_fam.LABEL.get(ck_family, ck_family)})")
                continue
            try:
                path = folder_paths.get_full_path_or_raise("loras", name)
            except Exception:
                continue          # a stale/renamed file - skip it, don't fail the whole queue
            lora, meta = comfy.utils.load_torch_file(path, safe_load=True, return_metadata=True)
            m, c = comfy.sd.load_lora_for_models(m, c, lora, strength, strength, lora_metadata=meta)
            applied.append(f"{name} @ {strength:g}")
        # One line per run, so the log shows what this stack really did - a face
        # LoRA typed into a row was once silently ignored for days (2026-09-25).
        logging.info("[Freedom] General LoRA Stack: applied %s; refused face LoRAs %s; skipped, not the "
                     "loaded model's family: %s", applied or "none", refused or "none", wrong_family or "none")
        return (m, c)


def _feeding_checkpoint(prompt, unique_id):
    """The ckpt_name of the checkpoint loader whose model reaches this node in the job, following
    the 'model' links upstream. None when it cannot be found (then no LoRA is applied)."""
    if not isinstance(prompt, dict) or unique_id is None:
        return None
    seen, nid = set(), str(unique_id)
    while nid and nid not in seen:
        seen.add(nid)
        node = prompt.get(nid) or {}
        inputs = node.get("inputs") or {}
        if isinstance(inputs.get("ckpt_name"), str):
            return inputs["ckpt_name"]
        if isinstance(inputs.get("unet_name"), str):      # a separate diffusion model (STEP 12's Qwen editor, 2026-11-16)
            return inputs["unet_name"]
        link = inputs.get("model")
        nid = str(link[0]) if isinstance(link, list) and link else None
    return None


# --------------------------------------------------------------------------- #
# Add LoRA (user, 2026-11-10: "Add Lora working exactly like Add model ... checks the internet for all the pieces").
# 1. a Windows file box on this PC; 2. only a .safetensors LoRA of the SDXL family is accepted (the same classifier
# as the menu's first gate); 3. moved into the LoRA folder that holds the other SDXL LoRAs (extra_model_paths "Lora");
# 4. its fingerprint; 5. Civitai by fingerprint, else Hugging Face (family.py check_lora_now) - every piece the 6c
# box shows. A failed look-up saves nothing and is tried again at the next check. Nothing saved is written over.
# --------------------------------------------------------------------------- #
ADD = {"state": "idle"}
_ADD_LOCK = threading.Lock()


def _add_say(text, ok=True):
    ADD.setdefault("steps", []).append({"t": time.strftime("%H:%M:%S"), "ok": ok, "text": text})
    logging.info("[Freedom] Add LoRA: %s", text)


def lora_folder():
    """The LoRA folder beside the SDXL models (extra_model_paths.yaml 'loras: Lora')."""
    for p in folder_paths.get_folder_paths("loras"):
        if os.path.basename(os.path.normpath(p)).lower() == "lora" and os.path.isdir(p):
            return p
    return None


def _pick_lora_file():
    import tkinter
    from tkinter import filedialog
    root = tkinter.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    try:
        path = filedialog.askopenfilename(parent=root, title="Add LoRA - pick an SDXL-family or Qwen-Image LoRA .safetensors file",
                                          filetypes=[("LoRA files", "*.safetensors"), ("All files", "*.*")])
    finally:
        root.destroy()
    return path or ""


ADD_FAMILIES = {"SDXL": "an SDXL-family LoRA (plain SDXL, Pony or Illustrious)",
                "Qwen-Image": "a Qwen-Image / Qwen-Image-Edit LoRA (used by STEP 12, picture conversion)"}


def add_job(path=None):
    """path: given = that file goes through the same steps without the Windows file box (a script, or the picture
    conversion set-up of 2026-11-16 while the user was away); not given = the file box, as the button does."""
    try:
        ADD.update(state="picking", steps=[])
        if path:
            _add_say("File given by its path (no file box): %s" % path)
        else:
            _add_say("Opening the Windows file box on this PC - pick a .safetensors LoRA file.")
            path = _pick_lora_file()
        if not path:
            _add_say("No file picked - nothing done.", False)
            return
        path = os.path.normpath(path)
        name = os.path.basename(path)
        _add_say("Picked: %s (%.1f MB)" % (path, os.path.getsize(path) / 1e6))
        ADD["state"] = "checking"
        if not name.lower().endswith(".safetensors"):
            _add_say("Refused: only .safetensors files are accepted. The file was not moved.", False)
            return
        mi = _model_inspect()
        if mi is None:
            _add_say("Refused: the file checker could not be loaded, so the file cannot be checked. Not moved.", False)
            return
        rep = mi.inspect_file(path)
        if rep.get("kind") != "loras":
            _add_say("Refused: this file is not a LoRA (the checker reads it as %s). Not moved." % rep.get("kind"), False)
            return
        if rep.get("base") not in ADD_FAMILIES:
            _add_say("Refused: this LoRA is made for %s. The LoRA list only takes SDXL-family LoRAs (plain SDXL, "
                     "Pony, Illustrious) and, since 2026-11-16, Qwen-Image / Qwen-Image-Edit LoRAs for STEP 12. "
                     "Not moved." % rep.get("base"), False)
            return
        _add_say("Checked: %s." % ADD_FAMILIES[rep["base"]])
        dest_dir = lora_folder()
        if not dest_dir:
            _add_say("Refused: the 'Lora' folder from extra_model_paths.yaml was not found. Not moved.", False)
            return
        dest = os.path.join(dest_dir, name)
        if os.path.normcase(os.path.abspath(path)) != os.path.normcase(os.path.abspath(dest)):
            if os.path.exists(dest):
                _add_say("Refused: a LoRA named %s is already in %s. Nothing was moved." % (name, dest_dir), False)
                return
            ADD["state"] = "moving"
            shutil.move(path, dest)
            _add_say("Moved to %s" % dest)
        else:
            _add_say("Already in the LoRA folder - not moved.")
        try:
            folder_paths.filename_list_cache.pop("loras", None)
        except Exception:
            pass
        listed = next((n for n in folder_paths.get_filename_list("loras")
                       if os.path.normcase(folder_paths.get_full_path("loras", n) or "") == os.path.normcase(dest)), name)
        ADD["state"] = "looking up"
        _add_say("Working out the fingerprint and asking Civitai (then Hugging Face if Civitai does not have it).")
        ok, e = _fam.check_lora_now(listed)
        if not ok:
            _add_say("The look-up FAILED (%s). Nothing was saved for it; it is tried again when the workflow opens "
                     "or the model in STEP 1c changes." % e, False)
            return
        fam = e.get("family", "unknown")
        _add_say("Family: %s (%s)." % (_fam.LABEL.get(fam, fam), e.get("source", "")), fam not in ("unknown",))
        _add_say("Trigger words: %s" % (" | ".join(e.get("triggers") or []) or "the maker lists none"))
        _add_say("Maker's description: %s" % ("found (%d characters)" % len(e.get("description") or "")))
        _add_say("Example pictures with settings: %d; picture for the box: %s" % (
            len(e.get("pictures") or []), e.get("picture_how") or "none"), bool(e.get("picture")))
        # an older or newer version of this LoRA already installed? (user, 2026-11-19, plan D1/D4)
        mv = _mv()
        new_v = {"name": listed, "kind": "loras", "model_id": e.get("model_id"), "version_id": e.get("version_id"),
                 "version": e.get("version_name"), "published": e.get("published"), "sha256": e.get("sha256")}
        older, newer = mv.split_versions(new_v, mv.lora_entries(_fam.LORA_STORE, exclude=listed))             if e.get("model_id") else ([], [])
        if e.get("model_id") and not older and not newer:
            _add_say("Other versions: none of this LoRA's other versions is installed (checked by Civitai's model number).")
        for old in mv.offer_removal(ADD, _add_say, "LoRA", mv.describe(new_v), older, newer):
            replace_old_lora(old, new_v)
        _add_say(("Done. Pick %s in a row of STEP 12's LoRA box (fed by the Qwen editor; STEP 2a on picture_conversion)."
                  if fam == "qwen" else
                  "Done. Pick %s in a row's menu when a model of its family is loaded in STEP 1c.") % listed)
    except Exception as ex:
        logging.exception("[Freedom] Add LoRA stopped")
        _add_say("Stopped by an error: %s" % ex, False)
    finally:
        ADD["state"] = "done"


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


def replace_old_lora(old, new_v):
    """D5 for a LoRA: the new look-up wins, facts only the old version had are kept unless the maker's update notes
    say they were removed, your own edits move to the new LoRA, saved presets and workflows are pointed at it, and
    the old LoRA with its files goes to the Recycle Bin."""
    mv = _mv()
    oname, nname = old["name"], new_v["name"]
    _add_say("Replacing the older version %s with %s." % (oname, nname))
    try:
        notes, where = mv.update_notes(old, new_v)
        _add_say("The maker's update notes: %s" % (("read from %s (%d characters)" % (where, len(notes))) if notes
                                                   else "none written between the two versions"))
    except Exception as ex:
        notes = ""
        _add_say("The maker's update notes could not be read (%s) - every old fact the new version lacks is kept." % ex,
                 False)
    o, n = _fam._read(_fam.LORA_STORE, oname), _fam._read(_fam.LORA_STORE, nname)
    if o is not None and n is not None:
        m = mv.merge_record(o, n, notes, oname, nname, name_key="lora", say=_add_say)
        for k in ("picture", "picture_how", "pictures"):          # the old picture file goes with the old LoRA
            if k in n:
                m[k] = n[k]
            else:
                m.pop(k, None)
        if m != n:
            mv.write_json(os.path.join(_fam.LORA_STORE, _fam._safe(nname) + ".json"), m)
            _add_say("LoRA facts merged: %s" % (m.get("carried_over_from") or "nothing missing in the new version"))
    oe, ne = (os.path.join(EDITS, _fam._safe(x) + ".json") for x in (oname, nname))
    if os.path.isfile(oe) and not os.path.isfile(ne):
        rec = mv.read_json(oe) or {}
        if isinstance(rec, dict):
            rec["carried_over_from"] = oname
        mv.write_json(ne, rec)
        _add_say("Your own edits of %s were moved to %s." % (oname, nname))
    files = lora_files(oname)
    mv.point_references(oname, nname, _add_say, skip_dirs=("lora_info", "lora_info_edits", "model_info"))
    ok, err = _recycle(files)
    try:
        folder_paths.filename_list_cache.pop("loras", None)
    except Exception:
        pass
    _add_say(("The older version and its files went to the Recycle Bin: %s" % "; ".join(os.path.basename(f) for f in files))
             if ok else "The older version could NOT be sent to the Recycle Bin (%s)" % err, ok)


SIDECARS = (".metadata.json", ".json", ".civitai.info", ".preview.png", ".preview.jpeg", ".preview.jpg",
            ".preview.webp", ".jpeg", ".jpg", ".png", ".webp", ".mp4", ".gif")


def lora_files(name):
    """Every file belonging to a LoRA: the file, the files beside it with the same name (LoRA Manager's
    .metadata.json and preview), our look-up, its picture and your saved edits."""
    out = []
    full = folder_paths.get_full_path("loras", name)
    if full:
        out.append(full)
        stem = os.path.splitext(full)[0]
        out += [stem + x for x in SIDECARS if os.path.isfile(stem + x)]
    info = os.path.join(_fam.LORA_STORE, _fam._safe(name) + ".json")
    if os.path.isfile(info):
        pic = (_fam._read(_fam.LORA_STORE, name) or {}).get("picture")
        out.append(info)
        if pic and os.path.isfile(os.path.join(_fam.PIC_STORE, os.path.basename(pic))):
            out.append(os.path.join(_fam.PIC_STORE, os.path.basename(pic)))
    ed = os.path.join(EDITS, _fam._safe(name) + ".json")
    if os.path.isfile(ed):
        out.append(ed)
    return out


def _recycle(paths):
    """To the Windows Recycle Bin, the same way Remove checkpoint/model does (model_adder.recycle)."""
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


NODE_CLASS_MAPPINGS = {"FreedomLoraStack": FreedomLoraStack}
# Display name only - the class name stays FreedomLoraStack so every saved
# workflow (v02-v07) still finds the node.
NODE_DISPLAY_NAME_MAPPINGS = {"FreedomLoraStack": "Freedom General LoRA Stack (trained face and random face)"}


# --------------------------------------------------------------------------- #
# web API
# --------------------------------------------------------------------------- #
if _HAS_SERVER:
    routes = PromptServer.instance.routes

    @routes.get("/freedom/lorastack/list")
    async def _list(request):
        checkpoint = request.query.get("checkpoint", "")
        if not checkpoint:
            # No checkpoint found upstream: nothing can be matched by family, so nothing is offered.
            return web.json_response({"loras": [], "hidden": [], "info": {}, "checkpoint_base": "unknown",
                                      "family": "unknown", "family_label": "unknown", "pending": 0,
                                      "max_rows": MAX_ROWS, "starter_rows": STARTER_ROWS})
        return web.json_response({**_family_choices(checkpoint), "max_rows": MAX_ROWS,
                                  "starter_rows": STARTER_ROWS})

    # the picture shown flush left in a LoRA's 6c box (downloaded by the look-up, family.py)
    @routes.get("/freedom/lorastack/picture")
    async def _picture(request):
        name = request.query.get("lora", "")
        fn = (_fam._read(_fam.LORA_STORE, name) or {}).get("picture") or ""
        path = os.path.join(_fam.PIC_STORE, os.path.basename(fn)) if fn else ""
        if not path or not os.path.isfile(path):
            return web.Response(status=404, text="no picture")
        return web.FileResponse(path, headers={"Cache-Control": "no-cache"})

    # Save for a LoRA's box: only the fields that differ from what the script filled in are kept
    @routes.post("/freedom/lorastack/fields/save")
    async def _fields_save(request):
        body = await request.json()
        name = str(body.get("lora") or "").strip()
        if not name or name not in _lora_choices():
            return web.json_response({"ok": False, "error": "This LoRA is not installed."})
        li = _fam.lora_info(name)
        auto = auto_fields(name, li, _fits_by_family())
        got = body.get("fields") or {}
        keep = {k: str(got[k]).replace("\r\n", "\n") for k in FIELDS
                if k in got and str(got[k]).replace("\r\n", "\n").strip() != auto[k].strip()}
        os.makedirs(EDITS, exist_ok=True)
        p = os.path.join(EDITS, _fam._safe(name) + ".json")
        if keep:
            with open(p + ".tmp", "w", encoding="utf-8") as f:
                json.dump({"lora": name, "saved": time.strftime("%Y-%m-%d %H:%M"), "fields": keep}, f,
                          indent=2, ensure_ascii=False)
            os.replace(p + ".tmp", p)
        elif os.path.isfile(p):
            os.remove(p)                                   # everything back to what the script filled in
        return web.json_response({"ok": True, **box_info(name, li, _fits_by_family())})

    # Add LoRA (user, 2026-11-10): works like Add checkpoint/model - the page polls the status
    @routes.post("/freedom/lorastack/add/start")
    async def _add_start(request):
        with _ADD_LOCK:
            if ADD.get("state") not in ("idle", "done"):
                return web.json_response({"ok": False, "error": "An Add LoRA job is already running (%s)." % ADD["state"]})
            ADD.clear()
            ADD.update(state="starting", steps=[])
            try:
                body = await request.json()
            except Exception:
                body = {}
            given = str((body or {}).get("path") or "").strip() or None
            threading.Thread(target=add_job, args=(given,), daemon=True, name="freedom-add-lora").start()
        return web.json_response({"ok": True})

    @routes.get("/freedom/lorastack/add/status")
    async def _add_status(request):
        return web.json_response({"ok": True, **{k: v for k, v in ADD.items() if not k.startswith("_")}})

    # the page's answer to the "older version installed" popup (user, 2026-11-19)
    @routes.post("/freedom/lorastack/add/answer")
    async def _add_answer(request):
        ok, err = _mv().answer(ADD, await request.json())
        return web.json_response({"ok": ok, "error": err})

    # Uninstall LoRA (user, 2026-11-10): works like Remove checkpoint/model - everything to the Recycle Bin
    @routes.post("/freedom/lorastack/uninstall")
    async def _uninstall(request):
        body = await request.json()
        name = str(body.get("lora") or "").strip()
        if not name:
            return web.json_response({"ok": False, "error": "No LoRA picked in this row."})
        if _is_face_lora(name):
            return web.json_response({"ok": False, "error": "Her face LoRAs are not removed from here."})
        if body.get("ticked"):
            return web.json_response({"ok": False, "error": "%s is ticked - untick it first." % name})
        files = lora_files(name)
        if not files:
            return web.json_response({"ok": False, "error": "Nothing found for %s." % name})
        ok, err = _recycle(files)
        try:
            folder_paths.filename_list_cache.pop("loras", None)
        except Exception:
            pass
        logging.info("[Freedom] Uninstall LoRA: %s -> Recycle Bin %s (%s)", name, files, "ok" if ok else err)
        return web.json_response({"ok": ok, "error": err, "removed": [os.path.basename(f) for f in files]})

    # the automatic check's progress, for the STEP 7e WATCHER (user, 2026-10-04)
    @routes.get("/freedom/lorastack/autocheck")
    async def _autocheck(request):
        return web.json_response(_fam.auto_status())

    # the check itself: the page asks when the workflow opens and when STEP 1c's model changes
    # (user, 2026-10-30, Q41 = 1 - it ran on a 5-minute timer before)
    @routes.post("/freedom/lorastack/check")
    async def _check(request):
        body = await request.json()
        return web.json_response(_fam.check_now(str(body.get("checkpoint") or "").strip()))
