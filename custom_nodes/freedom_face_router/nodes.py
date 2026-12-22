# =============================================================================
# FREEDOM SYSTEM - Face Router
# One switch, not two. Before this existed, Face Shelf had its own on/off and
# Portrait Master had none at all, which meant nothing actually stopped both
# from contributing to the same prompt at once. Now there is exactly one
# control - FreedomFaceSource's "mode" - and everything downstream reads it
# instead of deciding for itself.
#
# FreedomFaceSource   - the switch. A single dropdown: off / trained_face /
#                       random_face / picture_conversion (2026-11-16). Its own selected value IS the readable
#                       state - no separate banner is needed, because Comfy
#                       Portal already renders a combo's current choice on a
#                       phone exactly as plainly as the desktop does.
#
# FreedomFaceRouter    - reads that switch and picks exactly one source of
#                       face text: Face Shelf's trigger, or Portrait Master's
#                       text, or nothing. A plain function of its current
#                       inputs, no memory of any previous run - so switching
#                       back and forth between modes is always clean; there is
#                       nothing left over to clear, because nothing is ever
#                       held onto between generations.
#
# 2026-09-16: Style & Pose is now IN the Portrait Master chain, the way the developer
# wires it (Base Character -> Skin Details -> Style & Pose -> Make-up). The router's
# second text input and its "include_style" switch were therefore removed: there is one
# Portrait Master text now, not two, so there is nothing left to splice in.
# =============================================================================

MODES = ["off", "trained_face", "random_face", "picture_conversion", "copy_from_to_illustrations"]
# picture_conversion (user, 2026-11-16): the third face-source choice. It turns an existing picture (a drawing) into a
# lifelike photo with STEP 12's own path (the Qwen editor), and locks out both face paths and every box that only
# serves them. The lock-out on the server is FreedomModeGate (below), so it holds for the desktop page, the phone
# page and scripts alike; the page also greys those boxes out (freedom_picture_conversion/web/mode_lock.js).

# copy_from_to_illustrations (user, 2026-12-05: "We essentially have four different work flows now ... a drop down
# selection for group 12 and group 13. Whichever is selected, the other three are lockout from the Run button"): the
# fourth workflow, Group 13 "Copy-from-to Illustrations", which turns each copy-from picture into a copy-to picture.

# Which modes each path of the workflow runs in (FreedomModeGate's "path").
PATHS = {
    "make a new picture (STEP 1-11)": ["off", "trained_face", "random_face"],
    "picture conversion (STEP 12)": ["picture_conversion"],
    # STEP 12's own jobs (2026-11-23): with the gate's step12_job wired to STEP 12's "Run makes" box
    # (freedom_picture_conversion FreedomStep12Job), a press of Run makes only the chosen one
    "copy-from-to illustrations (Group 13)": ["copy_from_to_illustrations"],
    "picture conversion: one look try": ["picture_conversion"],
    "picture conversion: one scene try": ["picture_conversion"],
}
JOB_OF = {p: p.split(": ", 1)[1] for p in PATHS if p.startswith("picture conversion: ")}


class FreedomFaceSource:
    """The single switch. Everything else reads this instead of deciding
    on its own, so trained face and random face can never both be active."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                # random_face is the default per current design intent: a
                # random face when nothing else says otherwise.
                "mode": (MODES, {"default": "random_face"}),
            }
        }

    RETURN_TYPES = (MODES, "STRING")
    RETURN_NAMES = ("mode", "mode_text")
    FUNCTION = "run"
    CATEGORY = "Freedom"

    def run(self, mode):
        return (mode, mode)


class FreedomFaceRouter:
    """Picks exactly one face text source, per the shared switch.

    A plain function of its current inputs only - it holds nothing from one
    run to the next, so there is nothing that needs to be "cleared" when the
    switch changes. Whatever mode is selected right now is what gets used
    right now, every time."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "mode": (MODES, {"default": "random_face"}),
            },
            "optional": {
                # LAZY: only the branch "mode" actually selects is ever built.
                # ComfyUI's own docs give this exact shape - a switch whose one
                # input decides which other input is passed through - as the
                # case lazy inputs exist for. check_lazy_status below names the
                # branch it wants; everything feeding the other one is never
                # executed, for every client (desktop, phone, raw API), because
                # this is decided in the server's execution graph.
                "trained_trigger": ("STRING", {"forceInput": True, "lazy": True}),
                "random_appearance": ("STRING", {"forceInput": True, "lazy": True}),
            },
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("face_text",)
    FUNCTION = "run"
    CATEGORY = "Freedom"

    @classmethod
    def IS_CHANGED(cls, mode, trained_trigger=None, random_appearance=None):
        # A lazy input that was never built arrives as None, not "".
        return f"{mode}|{trained_trigger or ''}|{random_appearance or ''}"

    def check_lazy_status(self, mode, trained_trigger=None, random_appearance=None):
        """Name only the branch this mode needs; the other is never evaluated.

        NOT a classmethod - it reads the real input values, per ComfyUI's docs.
        Returns the lazy inputs still required, or an empty list when it has
        everything it needs. "off" needs neither, so nothing upstream of either
        branch runs at all.
        """
        if mode == "trained_face":
            return [] if trained_trigger is not None else ["trained_trigger"]
        if mode == "random_face":
            return [] if random_appearance is not None else ["random_appearance"]
        return []

    def run(self, mode, trained_trigger=None, random_appearance=None):
        if mode == "trained_face":
            return ((trained_trigger or "").strip(),)
        if mode == "random_face":
            text = (random_appearance or "").strip()
            # shown in STEP 7e after the Run: exactly what Portrait Master sent (user, 2026-10-03)
            return {"ui": {"pm_text": [text]}, "result": (text,)}
        return ("",)          # off, and picture_conversion (no face words: STEP 12 has its own words)


class FreedomModeGate:
    """Lets one path of the workflow run only in the face-source modes it belongs to (user, 2026-11-16: 2a's
    "picture_conversion ... locks out the other two modes and not related nodes").

    It sits in front of a path's final box (Save Image, Preview & Pick). Its "value" input is LAZY: when 2a's mode
    is not one of this path's modes, the value is never asked for, so nothing upstream of it runs (no model is
    loaded, nothing is made), and the gate hands on ComfyUI's ExecutionBlocker(None), which makes the final box
    skip silently. That is the case comfy_execution/graph_utils.py names for it: "You want to conditionally prevent
    an output node from executing. (Particularly a built-in node like SaveImage.)"
    """

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "mode": (MODES, {"default": "random_face"}),
                # freedom_modes: read by the page (freedom_picture_conversion/web/gate_label.js), which shows this
                # setting as a line of text instead of a menu - it is set once when the gate is placed
                "path": (list(PATHS), {"default": list(PATHS)[0], "freedom_modes": PATHS}),
            },
            "optional": {
                "value": ("*", {"lazy": True}),
                "step12_job": ("STRING", {"forceInput": True, "tooltip": "STEP 12's 'Run makes' box: a STEP 12 job "
                                          "path runs only when it is the chosen job"}),
            },
        }

    RETURN_TYPES = ("*",)
    RETURN_NAMES = ("value",)
    FUNCTION = "run"
    CATEGORY = "Freedom"

    @classmethod
    def VALIDATE_INPUTS(cls, input_types=None, **kw):
        return True                                   # "value" passes any type through

    @staticmethod
    def _open(mode, path, step12_job):
        return mode in PATHS.get(path, []) and (step12_job is None or path not in JOB_OF
                                                or JOB_OF[path] == step12_job)

    def check_lazy_status(self, mode, path, value=None, step12_job=None):
        if self._open(mode, path, step12_job):
            return ["value"] if value is None else []
        return []

    def run(self, mode, path, value=None, step12_job=None):
        import logging
        if self._open(mode, path, step12_job):
            return (value,)
        from comfy_execution.graph_utils import ExecutionBlocker
        if mode in PATHS.get(path, []):
            logging.info("[Freedom] Mode gate: STEP 12 is set to make \"%s\", so the path \"%s\" is not run.",
                         step12_job, path)
        else:
            logging.info("[Freedom] Mode gate: STEP 2a is on %s, so the path \"%s\" is locked out (not run).", mode, path)
        return (ExecutionBlocker(None),)


class FreedomShowText:
    """Displays whatever string reaches it - a debugging/verification tap,
    not a workflow-facing control. Echoes the value back through the same
    'ui' mechanism the other Freedom nodes already use for their own status
    reporting, so it shows up in the history API without needing a render."""

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"text": ("STRING", {"forceInput": True})}}

    RETURN_TYPES = ()
    FUNCTION = "run"
    OUTPUT_NODE = True
    CATEGORY = "Freedom"

    def run(self, text):
        return {"ui": {"text": [text]}}


NODE_CLASS_MAPPINGS = {
    "FreedomFaceSource": FreedomFaceSource,
    "FreedomFaceRouter": FreedomFaceRouter,
    "FreedomShowText": FreedomShowText,
    "FreedomModeGate": FreedomModeGate,
}
NODE_DISPLAY_NAME_MAPPINGS = {
    "FreedomFaceSource": "Freedom Face Source (the switch)",
    "FreedomFaceRouter": "Freedom Face Router",
    "FreedomShowText": "Freedom Show Text (debug)",
    "FreedomModeGate": "Freedom Mode Gate (runs a path only in its own 2a modes)",
}
