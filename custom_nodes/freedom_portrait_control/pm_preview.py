# =============================================================================
# FREEDOM SYSTEM - STEP 7e Portrait Master preview (user, 2026-10-03)
#
# "7e displays, from the active node(s), only what will be sent to 7f and the Run button.
#  If a field is '-' or blank, or a node is not used - if it is not sent at Run - it does not
#  appear in 7e or 7f." (answer 1: every Portrait Master box that really adds words)
#
# How it stays exactly what Run sends:
#   1. a COPY of the page's job is put through the same change a real Run gets
#      (this package's _apply: which of 4c Face Generator / 4d Base Character is on, Prompt Styler bypassed or not, presets);
#   2. the Portrait Master boxes feeding the face router's "random_appearance" input are run
#      with Portrait Master's OWN code (a private copy of the module, so a real run is never
#      touched), in the order the wires give;
#   3. the same two-nationality rewrite 7f uses (plain_nationality_mix) is applied;
#   4. a "random" pick does not exist until Run, so the private copy's random.choice returns a
#      marker, shown as e.g. (hair color:random). Display only - this text is never sent.
# =============================================================================
import copy
import importlib.util
import os
import re
import sys
import threading

_LOCK = threading.Lock()
_PM = None
_ROUTER = "FreedomFaceRouter"
_TOK = re.compile(r"⟨([a-z_]+)⟩")


def _pm_copy():
    """A private copy of Portrait Master's module, whose random.choice gives markers."""
    global _PM
    if _PM is not None:
        return _PM
    here = os.path.dirname(os.path.abspath(__file__))
    pm_dir = os.path.normpath(os.path.join(here, "..", "comfyui-portrait-master"))
    name = "freedom_pm_preview_copy"
    spec = importlib.util.spec_from_file_location(name, os.path.join(pm_dir, "__init__.py"),
                                                  submodule_search_locations=[pm_dir])
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    names = {id(v): k for k, v in (getattr(mod, "lists", {}) or {}).items()}

    class _Marker:
        @staticmethod
        def choice(seq):
            return "⟨%s⟩" % names.get(id(seq), "random").lower()
    mod.random = _Marker()
    _PM = mod
    return mod


def _label(key):
    return {"face_expression": "expression", "body_type": "body type"}.get(key, key.replace("_", " "))


def _markers_to_text(s):
    # Nationality, gender and age sit together inside one (... :1.15) group: mark them in place,
    # so the rest of that group and its weight stay visible.
    s = re.sub(r"\[[^\[\]]*⟨nationality⟩[^\[\]]*\]", "⟨nationality⟩", s)
    for key in ("nationality", "gender", "age"):
        s = s.replace("⟨%s⟩" % key, "(%s:random)" % key)
    # (⟨x⟩ words:1.05) -> (x:random)
    s = re.sub(r"\(⟨([a-z_]+)⟩[^():]*:[0-9.]+\)", lambda m: "(%s:random)" % _label(m.group(1)), s)
    # a marker followed by its own name word (strength 1 = no brackets), e.g. "⟨face_expression⟩ expression"
    s = re.sub(r"⟨([a-z_]+)⟩ (expression|face-shape|breasts|butt|body|cheekbones|jawline|face symmetry|"
               r"face proportions|face balance|face harmony|eyes|eyebrows|nose size|nose|neck|beard color|"
               r"hair style|hair color|hair length)\b", lambda m: "(%s:random)" % _label(m.group(1)), s)
    # any other marker: just the marker
    s = _TOK.sub(lambda m: "(%s:random)" % _label(m.group(1)), s)
    return s


def _nationality_mix():
    for m in list(sys.modules.values()):
        f = getattr(m, "plain_nationality_mix", None)
        if callable(f) and "freedom_prompt_slots" in (getattr(m, "__file__", "") or ""):
            return f
    return lambda t: t


def preview(prompt, apply_fn):
    """{active, text, random} for the job the page would send right now."""
    job = copy.deepcopy(prompt)
    apply_fn({"prompt": job})
    routers = [(nid, n) for nid, n in job.items() if isinstance(n, dict) and n.get("class_type") == _ROUTER]
    if len(routers) != 1:
        return {"ok": False, "error": "expected one face router (STEP 5), found %d" % len(routers)}
    rin = routers[0][1].get("inputs") or {}
    mode = rin.get("mode")
    if isinstance(mode, list):
        src = job.get(str(mode[0]), {})
        mode = (src.get("inputs") or {}).get("mode")
    if mode != "random_face":
        return {"ok": True, "active": False, "text": "", "random": False}
    link = rin.get("random_appearance")
    if not isinstance(link, list):
        return {"ok": True, "active": True, "text": "", "random": False}
    pm = _pm_copy()
    memo = {}

    def run(nid):
        nid = str(nid)
        if nid in memo:
            return memo[nid]
        node = job.get(nid) or {}
        cls = node.get("class_type", "")
        C = getattr(pm, cls, None)
        if C is None or not cls.startswith("PortraitMaster"):
            raise ValueError("box %s (%s) is not a Portrait Master box" % (nid, cls))
        args = {}
        for k, v in (node.get("inputs") or {}).items():
            if isinstance(v, list) and len(v) == 2:
                if k == "text_in":
                    args[k] = run(v[0])
                continue                      # other wires (e.g. a seed box) are not words
            args[k] = v
        with _LOCK:
            out = getattr(C(), C.FUNCTION)(**args)[0]
        memo[nid] = out
        return out

    try:
        raw = run(link[0])
    except Exception as e:
        return {"ok": False, "error": "could not build the preview: %s" % e}
    text = _nationality_mix()(raw)
    has_random = "⟨" in text
    text = _markers_to_text(text).strip().strip(",").strip()
    return {"ok": True, "active": True, "text": text, "random": has_random}
