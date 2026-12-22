# =============================================================================
# FREEDOM SYSTEM - picture ratings and where each picture came from (user, 2026-11-09, Q144 = 4, plan part A, Q145)
#
# A2. Every picture STEP 11b shows remembers where it came from: the art model (STEP 1c), the prompt order (1-6, from
#     STEP 7k), her face LoRA when STEP 2 is on trained face (the Face Shelf's file and strength, and each extra pass
#     of STEP 3c that is on), and every STEP 6c LoRA bank row that was really applied (same rules as the bank: on, a
#     file, a strength, not a face file, the loaded model's family). Read from the job itself, with the boxes' own
#     helper code, so the record matches what the boxes did.
# A1. The picture viewer's rating buttons (web/preview_pick.js): good, barely okay, bad. Rating again replaces the
#     earlier rating. Bad also deletes the picture (the viewer's own DELETE with its Confirm step); its rating stays.
# A3. STEP 11c Score (FreedomPictureScore): the ratings counted by model, by prompt order and by set of LoRAs.
#
# Kept in user/default/freedom_picture_ratings.json: {"version", "pictures": {<11b picture file>: {...}}}.
# Nothing here changes a picture; only the rating buttons change a rating.
# =============================================================================
import json
import logging
import os
import sys
import threading
import time

import folder_paths

log = logging.getLogger("freedom_save")
RATINGS_FILE = os.path.join(folder_paths.get_user_directory(), "default", "freedom_picture_ratings.json")
RATINGS = {"good": "good", "okay": "barely okay", "bad": "bad"}
ORDER_WORDS = {1: "looks, actions, camera", 2: "looks, camera, actions", 3: "actions, looks, camera",
               4: "actions, camera, looks", 5: "camera, looks, actions", 6: "camera, actions, looks"}
_LOCK = threading.Lock()


def _read():
    try:
        with open(RATINGS_FILE, encoding="utf-8") as f:
            d = json.load(f)
        if isinstance(d, dict) and isinstance(d.get("pictures"), dict):
            return d
    except FileNotFoundError:
        pass
    return {"version": 1, "pictures": {}}


def _write(d):
    tmp = RATINGS_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, indent=1, ensure_ascii=False)
    os.replace(tmp, RATINGS_FILE)


def _module_with(cls_name):
    """The loaded add-on module that defines cls_name (the LoRA bank, the Face Shelf), so their own helper code is
    used. None when that add-on is not loaded."""
    for m in list(sys.modules.values()):
        c = getattr(m, cls_name, None) if m is not None else None
        if isinstance(c, type) and getattr(c, "__module__", None) == getattr(m, "__name__", ""):
            return m
    return None


def _nodes(prompt, cls):
    return [(nid, n.get("inputs") or {}) for nid, n in (prompt or {}).items()
            if isinstance(n, dict) and n.get("class_type") == cls]


def origin_of(prompt, order=None):
    """Where the pictures of this job came from, read from the job (the hidden "prompt" ComfyUI hands a box)."""
    out = {"model": None, "order": order, "face": None, "loras": [], "unknown": []}
    if not isinstance(prompt, dict):
        out["unknown"].append("the job was not handed to STEP 11b")
        return out
    lora_mod = _module_with("FreedomLoraStack")
    banks = _nodes(prompt, "FreedomLoraStack")
    # the model: the checkpoint feeding the LoRA bank (the one that makes the picture), else the only loader
    if lora_mod and banks:
        out["model"] = lora_mod._feeding_checkpoint(prompt, banks[0][0])
    if not out["model"]:
        loaders = [i.get("ckpt_name") for _, i in _nodes(prompt, "CheckpointLoaderSimple") if isinstance(i.get("ckpt_name"), str)]
        out["model"] = loaders[0] if len(loaders) == 1 else None
        if len(loaders) > 1:
            out["unknown"].append("more than one art model in the job")
    # her face (trained face only), as the Face Shelf and the Face Lora Stack decide it
    modes = [i.get("mode") for _, i in _nodes(prompt, "FreedomFaceSource") if isinstance(i.get("mode"), str)]
    shelves = _nodes(prompt, "FreedomFaceShelf")
    if shelves and modes and modes[0] == "trained_face":
        sh = shelves[0][1]
        face_mod = _module_with("FreedomFaceShelf")
        card = face_mod._card(sh.get("selected")) if face_mod and sh.get("selected") else None
        st = sh.get("strength")
        if card and card.get("lora_file") and isinstance(st, (int, float)) and st != 0:
            passes = []
            for _, fs in _nodes(prompt, "FreedomSelectedFaceLoraStack")[:1]:
                passes = [fs.get(f"strength_{k}") for k in (1, 2, 3)
                          if fs.get(f"enabled_{k}") and isinstance(fs.get(f"strength_{k}"), (int, float)) and fs.get(f"strength_{k}")]
            out["face"] = {"lora": card["lora_file"], "person": card.get("person", ""), "strength": st, "passes": passes}
        elif not face_mod:
            out["unknown"].append("the Face Shelf add-on is not loaded")
    # the LoRA bank rows that were really applied (the bank's own rules)
    if banks and not lora_mod:
        out["unknown"].append("the LoRA bank add-on is not loaded")
    for nid, b in banks:
        ck = lora_mod._feeding_checkpoint(prompt, nid) if lora_mod else None
        ckf = lora_mod._fam.checkpoint_family(ck).get("family", "unknown") if (lora_mod and ck) else "unknown"
        for k in range(1, 100):
            if f"lora_{k}" not in b and f"enabled_{k}" not in b:
                break
            name = (b.get(f"lora_{k}") or "").strip() if isinstance(b.get(f"lora_{k}"), str) else ""
            st = b.get(f"strength_{k}")
            if not b.get(f"enabled_{k}") or not name or not isinstance(st, (int, float)) or not st:
                continue
            if lora_mod and (lora_mod._is_face_lora(name)
                             or ckf in ("unknown", "checking", "failed")
                             or lora_mod._fam.lora_info(name).get("family", "unknown") != ckf):
                continue
            out["loras"].append({"name": name, "strength": st})
    return out


def record_pictures(prompt, files, archived, order=None):
    """Called by STEP 11b for every picture it shows (files = its hold files, archived = the auto-save copies)."""
    try:
        o = origin_of(prompt, order)
        now = time.strftime("%Y-%m-%d %H:%M:%S")
        with _LOCK:
            d = _read()
            for i, f in enumerate(files):
                a = archived[i] if i < len(archived) else None
                d["pictures"][f["filename"]] = {
                    "made": now, "model": o["model"], "order": o["order"], "face": o["face"], "loras": o["loras"],
                    "unknown": o["unknown"], "archive": (a.get("subfolder", "") + "/" + a["filename"]).lstrip("/") if a else None,
                    "rating": None, "rated": None}
            _write(d)
    except Exception as e:                       # a picture is never lost over its record; the problem is reported
        log.warning("[Freedom] Picture records: could not record where these pictures came from (%s)", e)


def rate(file, rating):
    with _LOCK:
        d = _read()
        p = d["pictures"].get(file)
        if p is None:
            return None
        p["rating"] = rating
        p["rated"] = time.strftime("%Y-%m-%d %H:%M:%S")
        _write(d)
        return p


def lora_set(p):
    """The LoRAs of one picture as one label: her face file first, then the bank's files (names only, so the same
    LoRAs at other strengths count together)."""
    names = (["face: " + p["face"]["lora"]] if p.get("face") else []) + [x["name"] for x in p.get("loras") or []]
    return ", ".join(names) if names else "no LoRAs"


def summary():
    d = _read()
    tables = {"model": {}, "order": {}, "loras": {}}
    rated = 0
    for p in d["pictures"].values():
        r = p.get("rating")
        if r not in RATINGS:
            continue
        rated += 1
        keys = {"model": (p.get("model") or "unknown model").replace(".safetensors", ""),
                "order": ("%s - %s" % (p["order"], ORDER_WORDS.get(p["order"], ""))) if p.get("order") else "order not recorded",
                "loras": lora_set(p)}
        for t, k in keys.items():
            row = tables[t].setdefault(k, {"good": 0, "okay": 0, "bad": 0})
            row[r] += 1
    return {"rated": rated, "pictures": len(d["pictures"]), "tables": tables}


# --------------------------------------------------------------------------- #
# STEP 11c Score - screen only (no inputs, no outputs, never run); web/picture_score.js draws it.
# --------------------------------------------------------------------------- #
class FreedomPictureScore:
    """STEP 11c Score (user, 2026-11-09): your ratings from the picture viewer, counted by art model, by prompt
    order and by set of LoRAs."""

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {}}

    RETURN_TYPES = ()
    FUNCTION = "run"
    CATEGORY = "Freedom"
    DESCRIPTION = ("STEP 11c Score - the ratings you give pictures in the STEP 11b viewer (good, barely okay, bad), "
                   "counted by art model, by prompt order and by set of LoRAs. Screen only.")

    def run(self):
        return ()


def add_routes(routes, web):
    @routes.post("/freedom/ratings/rate")
    async def _rate(request):
        body = await request.json()
        file, rating = str(body.get("file") or ""), str(body.get("rating") or "")
        if rating not in RATINGS:
            return web.json_response({"ok": False, "error": "unknown rating '%s'" % rating})
        p = rate(file, rating)
        if p is None:
            return web.json_response({"ok": False, "error": "This picture has no record (it was made before ratings "
                                                            "existed, or by another ComfyUI). Nothing was saved."})
        log.info("[Freedom] Picture rated %s: %s (model %s, order %s, %s)", RATINGS[rating], file, p.get("model"),
                 p.get("order"), lora_set(p))
        return web.json_response({"ok": True, "rating": rating, "picture": p})

    @routes.get("/freedom/ratings/get")
    async def _get(request):
        p = _read()["pictures"].get(request.query.get("file", ""))
        return web.json_response({"ok": True, "picture": p})

    @routes.get("/freedom/ratings/summary")
    async def _summary(request):
        return web.json_response({"ok": True, **summary()})
