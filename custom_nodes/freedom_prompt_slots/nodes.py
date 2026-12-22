# =============================================================================
# FREEDOM SYSTEM - Prompt Slots and Phrase Slots
#
# Two shelves that live in the STEP 7 group, next to the box you type your
# prompt into.
#
#   FreedomPromptSlots  - whole prompts. A dial walks you through them one at a
#                         time. Load drops the one you are on into the STEP 7
#                         box. Save overwrite, Save as and Create new put things
#                         back on the shelf.
#
#   FreedomPhraseSlots  - single phrases. Highlight a stretch of words in either
#                         text box, click Save phrase, and it lands here. Dial to
#                         it later and click Copy phrase, then paste where you
#                         want it.
#
# WHY THE DIAL IS A REAL NUMBER FIELD, NOT A DROP-DOWN LIST
# ---------------------------------------------------------
# A phone can open this server two ways, and they behave differently.
#
# The CueForge mobile app (served at /mobile) does not load custom node
# JavaScript - it draws whatever /object_info reports, and nothing else. Its
# number field is drawn as a minus button, the value, and a plus button (see
# that app's src/components/InputControls/NumberControl.tsx), so an INT widget
# is literally a dial-up / dial-down control there.
#
# ComfyUI's own page - the plain address, no /mobile - DOES load custom node
# JavaScript, on a phone just as on this PC, so it gives the whole shelf with
# every button.
#
# Everything the shelves need to REMEMBER is therefore an ordinary widget, so it
# survives in either place.
#
# The buttons are drawn by web/prompt_slots.js, so they exist anywhere ComfyUI's
# own page is open - this PC or a phone at the plain address - but not in the
# CueForge mobile app.
#
# Nothing here runs during a generation. Neither node has an output, so the
# picture-making never reaches them; they are worked entirely through the small
# web routes at the bottom of this file.
#
# The shelves themselves are two plain JSON files:
#     user/default/freedom_prompt_slots.json
#     user/default/freedom_phrases.json
# Slot number is just the position in the list - slot 1 is the first entry.
# =============================================================================
import json
import logging
import re
import os

import folder_paths

try:
    from server import PromptServer
    from aiohttp import web
    _HAS_SERVER = True
except Exception:                       # pragma: no cover - ComfyUI always has it
    _HAS_SERVER = False


MAX_PROMPT_SLOTS = 99
MAX_PHRASE_SLOTS = 999


def _store(filename):
    """Full path of one of the two shelf files, inside the user folder."""
    return os.path.join(folder_paths.get_user_directory(), "default", filename)


PROMPTS_FILE = _store("freedom_prompt_slots.json")
PHRASES_FILE = _store("freedom_phrases.json")


# --------------------------------------------------------------------------- #
# reading and writing the two shelf files
# --------------------------------------------------------------------------- #
def _read(path, key):
    """Return the shelf, or an empty shelf if the file is missing or damaged."""
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError):
        return []
    items = data.get(key) if isinstance(data, dict) else None
    return items if isinstance(items, list) else []


def _write(path, key, items):
    """Save the shelf. Written beside the real file then swapped into place, so a
    crash half way through can never leave you with half a shelf."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump({"version": 1, key: items}, fh, indent=2, ensure_ascii=False)
    os.replace(tmp, path)


def _read_prompts():
    """Every saved prompt, as name plus positive text, in slot order."""
    out = []
    for entry in _read(PROMPTS_FILE, "prompts"):
        if isinstance(entry, dict):
            out.append({"name": str(entry.get("name", "")),
                        "positive": str(entry.get("positive", ""))})
    return out


def _read_phrases():
    """Every saved phrase, as plain strings, in slot order."""
    return [str(p) for p in _read(PHRASES_FILE, "phrases") if isinstance(p, str)]


# --------------------------------------------------------------------------- #
# the two nodes
# --------------------------------------------------------------------------- #
class FreedomPromptSlots:
    """A shelf of whole prompts, walked with a dial."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "slot": ("INT", {
                    "default": 1, "min": 1, "max": MAX_PROMPT_SLOTS, "step": 1,
                    "tooltip": "The dial. Turn it up or down to walk through your "
                               "saved prompts one at a time. Slot 1 is the first "
                               "one you ever saved. The name and the text below "
                               "change to match.",
                }),
                "name": ("STRING", {
                    "default": "", "multiline": False,
                    "tooltip": "What this saved prompt is called. Type a name in "
                               "here first, then press Save as to put the text "
                               "from your STEP 7 box on the shelf under that name.",
                }),
                "saved_prompt": ("STRING", {
                    "default": "", "multiline": True,
                    "tooltip": "A window onto the saved prompt you are dialled to. "
                               "You cannot type in here - it only shows you what is "
                               "on the shelf. Press Load to send it to your STEP 7 "
                               "box, where you CAN edit it. You can still highlight "
                               "words in here and press Save phrase.",
                }),
            },
        }

    RETURN_TYPES = ()
    FUNCTION = "noop"
    CATEGORY = "Freedom"
    DESCRIPTION = ("A shelf of whole prompts. Dial through them, load one into the "
                   "STEP 7 box, or put the box's current text back on the shelf.")

    def noop(self, slot, name, saved_prompt):
        # Never called. The node has no output, so a generation never reaches it.
        return ()


class FreedomPhraseSlots:
    """A shelf of single phrases, walked with a dial."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "slot": ("INT", {
                    "default": 1, "min": 1, "max": MAX_PHRASE_SLOTS, "step": 1,
                    "tooltip": "The dial. Turn it up or down to walk through your "
                               "saved phrases one at a time. The phrase below "
                               "changes to match.",
                }),
                "phrase": ("STRING", {
                    "default": "", "multiline": True,
                    "tooltip": "A window onto the phrase you are dialled to. You "
                               "cannot type in here. When the one you want shows "
                               "up, press Copy phrase, then click into your STEP 7 "
                               "box and paste it wherever you like.",
                }),
            },
        }

    RETURN_TYPES = ()
    FUNCTION = "noop"
    CATEGORY = "Freedom"
    DESCRIPTION = ("A shelf of single phrases. Highlight words anywhere in STEP 7, "
                   "press Save phrase, and they land here to be copied later.")

    def noop(self, slot, phrase):
        # Never called. The node has no output, so a generation never reaches it.
        return ()


# --------------------------------------------------------------------------- #
# STEP 7 in two boxes (2026-09-24)
#
# The positive prompt split in two: PHYSICAL (how she looks - body, face, hair,
# skin, clothing) and EVERYTHING ELSE (pose, action, scene, camera, light,
# style). Her trigger word from STEP 5 comes in on a wire.
#
# Join order (user, 2026-09-29, Q61 = 2 - action and scene before physical, for
# every model; ComfyUI itself has no preferred order):
#   front (the checkpoint's starting words, e.g. CyberRealistic Pony's score tags) ->
#   trigger (her code word, or Portrait Master's text) -> EVERYTHING ELSE -> PHYSICAL
# Before 2026-09-29 it was trigger -> physical -> everything else.
#
# Each box has its OWN shelf (user's choice), so any saved look can be paired
# with any saved scene. Each shelf has the same package as the prompt shelf:
# dial, name, read-only window, Load, Save (overwrite), Save as, Create new,
# Delete, Save phrase. The buttons are drawn by web/prompt_slots.js.
# --------------------------------------------------------------------------- #
PART_FILES = {
    "physical": _store("freedom_physical_slots.json"),
    "scene": _store("freedom_scene_slots.json"),
    # STEP 7g Actions and poses (user, 2026-11-09, items 13-15 "clone 7f"; Q140 = 2): its own list, which
    # started as a copy of every Scene prompt saved on 2026-11-09; after that the two lists are separate.
    "actions": _store("freedom_actions_slots.json"),
    # STEP 7f Don't-want Prompt (user, 2026-10-03): was STEP 8b, one text per art model; now a
    # shelf like 7e. The old per-model texts stay in checkpoint_negative/ until they are moved.
    "negative": _store("freedom_negative_slots.json"),
}


def _read_parts(kind):
    out = []
    for entry in _read(PART_FILES[kind], "items"):
        if isinstance(entry, dict):
            out.append({"name": str(entry.get("name", "")),
                        "text": str(entry.get("text", ""))})
    return out


def _shelf_inputs(prefix, what, box_tip):
    return {
        prefix + "_slot": ("INT", {
            "default": 1, "min": 1, "max": MAX_PROMPT_SLOTS, "step": 1,
            "tooltip": "The dial for your saved " + what + ". Turn it to walk "
                       "through them; the name and window below change to match.",
        }),
        prefix + "_name": ("STRING", {
            "default": "", "multiline": False,
            "tooltip": "What this saved " + what + " is called. Type a name, then "
                       "press Save as to put the box's text on the shelf.",
        }),
        prefix + "_saved": ("STRING", {
            "default": "", "multiline": True,
            "tooltip": "A window onto the saved " + what + " you are dialled to. "
                       "Read-only - press Load to put it in the box below.",
        }),
    }


# --------------------------------------------------------------------------- #
# Portrait Master's two-nationality mix, in plain words (user, 2026-09-29, Q69 = 2)
#
# With two nationalities set, Portrait Master writes "[togolese:south sudanese:0.5]".
# That bracket was Prompt Control's "switch halfway" syntax; Prompt Control was removed
# on 2026-09-29, and ComfyUI's own encoder reads square brackets as ordinary words. So
# the TRIGGER input only (Portrait Master's text, or her code word) has any such mix
# rewritten to "togolese and south sudanese". Portrait Master's own files are not
# touched, and the user's own STEP 7 boxes are never rewritten. Its mix slider does
# nothing any more and is hidden on the page (freedom_portrait_control).
# --------------------------------------------------------------------------- #
_MIX = re.compile(r"\[([^\[\]:]+):([^\[\]:]+):\s*[0-9.]+\s*\]")


def plain_nationality_mix(text):
    if not isinstance(text, str) or "[" not in text:
        return text
    new = _MIX.sub(lambda m: "%s and %s" % (m.group(1).strip(), m.group(2).strip()), text)
    if new != text:
        logging.getLogger("freedom_prompt_slots").info(
            "[Freedom] STEP 7k: Portrait Master's nationality mix written in plain words")
    return new


class FreedomPromptParts:
    """STEP 7 - the positive prompt in two boxes, each with its own shelf."""

    @classmethod
    def INPUT_TYPES(cls):
        required = {}
        required.update(_shelf_inputs("physical", "looks", ""))
        required["physical"] = ("STRING", {
            "default": "", "multiline": True,
            "tooltip": "PHYSICAL - how she looks: body, face, hair, skin, "
                       "clothing. Type here.",
        })
        required.update(_shelf_inputs("scene", "everything-else texts", ""))
        required["everything_else"] = ("STRING", {
            "default": "", "multiline": True,
            "tooltip": "EVERYTHING ELSE - pose, action, scene, camera, lighting, "
                       "style. Type here.",
        })
        return {
            "required": required,
            "optional": {
                "front": ("STRING", {
                    "forceInput": True,
                    "tooltip": "Page 1 text, wired from STEP 7e Summary Signal "
                               "(the model's own text, e.g. CyberRealistic Pony's "
                               "score tags, then your summary words). Goes first of all.",
                }),
                "trigger": ("STRING", {
                    "forceInput": True,
                    "tooltip": "Her trigger word (or Portrait Master's text), wired "
                               "from STEP 5. Goes right after the model's starting words.",
                }),
            },
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("prompt",)
    FUNCTION = "combine"
    CATEGORY = "Freedom"
    DESCRIPTION = ("Your positive prompt in two boxes - physical, and everything "
                   "else - each with its own saved shelf. Joined into the finished "
                   "prompt in this order: STEP 7e Summary Signal, her trigger word, "
                   "everything else, physical.")

    def combine(self, physical="", everything_else="", trigger="", front="", **_shelf):
        trigger = plain_nationality_mix(trigger)
        parts = [p.strip() for p in (front, trigger, everything_else, physical)
                 if isinstance(p, str) and p.strip()]
        finished = ", ".join(parts)
        # STEP 7b Prompt Watcher (its own node since 2026-09-30) shows this text.
        return {"ui": {"finished_prompt": [finished]}, "result": (finished,)}


# --------------------------------------------------------------------------- #
# STEP 7 split into its own boxes (user, 2026-09-30)
#
#   7d Scene Prompt                - the old EVERYTHING ELSE box, with its own shelf
#   7e Physical Description Prompt - the old PHYSICAL box, with its own shelf
#   7g FINAL COMBINED PROMPT       - read-only; shows what goes to the engine (7f until 2026-10-03)
#
# Each prompt box has a green "Update the FINAL COMBINED PROMPT" button (page side).
# A button writes that box's text into the final box's hidden "final_parts" field.
# Nothing updates by itself.
#
# At Run the engine gets EXACTLY what the final box shows (user, Q = 1), in this
# order (user): Positive Summary Signal, her trigger word, Physical, Scene. In random-face
# mode Portrait Master invents its words at Run, so the final box holds a marker in
# that spot and the words from STEP 5 go into it at Run.
# FreedomPromptParts above stays so older workflows still open.
# --------------------------------------------------------------------------- #
FINAL_ORDER = ("front", "face", "physical", "actions", "scene")
PM_MARKER = "[Portrait Master's words - written at Run]"

# The six orders of the three parts after the Positive Summary Signal (user, 2026-11-09, Q144 = 4: six
# numbered buttons in 7k; Q139 = 1: the prompt starts on 1). Looks = Physical (Portrait Master's words in
# random face), actions = 7g Actions and poses, camera = 7f Camera, framing, lighting, scene (kept together).
ORDERS = {
    1: ("physical", "actions", "scene"),
    2: ("physical", "scene", "actions"),
    3: ("actions", "physical", "scene"),
    4: ("actions", "scene", "physical"),
    5: ("scene", "physical", "actions"),
    6: ("scene", "actions", "physical"),
}
ORDER_WORDS = {1: "looks, actions, camera", 2: "looks, camera, actions", 3: "actions, looks, camera",
               4: "actions, camera, looks", 5: "camera, looks, actions", 6: "camera, actions, looks"}


def order_number(parts):
    """The order in use, 1-6. Saved as "order" in the final box's parts. The old blue button's
    "scene_first" (Scene before Physical, 2026-10-02) is order 5; no order saved is order 1."""
    o = (parts or {}).get("order")
    if o == "scene_first":
        return 5
    try:
        o = int(o)
    except (TypeError, ValueError):
        return 1
    return o if o in ORDERS else 1


class FreedomScenePrompt:
    """STEP 7f - Camera, framing, lighting, scene (named "Scene Prompt" until 2026-11-09, user items 13-15).
    The class name stays, so saved workflows still open."""

    @classmethod
    def INPUT_TYPES(cls):
        required = {}
        required.update(_shelf_inputs("scene", "camera, framing, lighting and scene texts", ""))
        required["scene"] = ("STRING", {
            "default": "", "multiline": True,
            "tooltip": "CAMERA, FRAMING, LIGHTING, SCENE - the kind of shot, the camera angle, how much of the "
                       "body is in the picture, the light, the place and the background. Type here, then press "
                       "the green button to put it in the FINAL COMBINED PROMPT.",
        })
        return {"required": required}

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("scene",)
    FUNCTION = "run"
    CATEGORY = "Freedom"
    DESCRIPTION = "STEP 7f Camera, framing, lighting, scene - with its own shelf."

    def run(self, scene="", **_shelf):
        return (str(scene or ""),)


class FreedomActionsPrompt:
    """STEP 7g - Actions and poses (user, 2026-11-09: "clone 7f, clone becomes new 7g node"). A copy of the
    Scene box with its own shelf (Q140 = 2) and its own hints chart (Q142 = 4)."""

    @classmethod
    def INPUT_TYPES(cls):
        required = {}
        required.update(_shelf_inputs("actions", "actions and poses texts", ""))
        required["actions"] = ("STRING", {
            "default": "", "multiline": True,
            "tooltip": "ACTIONS AND POSES - what the people are doing: the pose, the position, the gestures, "
                       "the movement. Type here, then press the green button to put it in the FINAL COMBINED PROMPT.",
        })
        return {"required": required}

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("actions",)
    FUNCTION = "run"
    CATEGORY = "Freedom"
    DESCRIPTION = "STEP 7g Actions and poses - what the people are doing, with its own shelf."

    def run(self, actions="", **_shelf):
        return (str(actions or ""),)


class FreedomPhysicalPrompt:
    """STEP 7h - Physical Description Prompt (7g until 2026-11-09): body, face, hair, skin, clothing."""

    @classmethod
    def INPUT_TYPES(cls):
        required = {}
        required.update(_shelf_inputs("physical", "looks", ""))
        required["physical"] = ("STRING", {
            "default": "", "multiline": True,
            "tooltip": "PHYSICAL - how she looks: body, face, hair, skin, clothing. Type "
                       "here, then press the green button to put it in the FINAL COMBINED PROMPT.",
        })
        return {"required": required}

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("physical",)
    FUNCTION = "run"
    CATEGORY = "Freedom"
    DESCRIPTION = "STEP 7h Physical Description Prompt - how she looks, with its own shelf."

    def run(self, physical="", **_shelf):
        return (str(physical or ""),)


class FreedomNegativePrompt:
    """STEP 7j - Don't-want Prompt (7i until 2026-11-09, 7h until 2026-10-30): what the picture must NOT have, with its own shelf
    (user, 2026-10-03: was STEP 8b; moved into STEP 7 with the same package as 7e)."""

    @classmethod
    def INPUT_TYPES(cls):
        required = {}
        required.update(_shelf_inputs("negative", "don't-want texts", ""))
        required["negative"] = ("STRING", {
            "default": "", "multiline": True,
            "tooltip": "DON'T WANT - what the picture must not have. This box's text goes to "
                       "the engine at Run as the don't-want (negative) prompt.",
        })
        return {"required": required}

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("negative",)
    FUNCTION = "run"
    CATEGORY = "Freedom"
    DESCRIPTION = "STEP 7j Don't-want Prompt - what the picture must not have, with its own shelf."

    def run(self, negative="", **_shelf):
        return (str(negative or ""),)


def join_final(parts, face_live="", order=None):
    """The finished prompt from the final box's saved parts, in order 1-6 (order=None: the one saved in the
    parts). The face part is the marker in random-face mode; Portrait Master's words from the run replace it."""
    out = []
    # The six numbered buttons under the final box pick the order (user, 2026-11-09, Q144 = 4); before that the
    # blue button could put Scene before Physical (2026-10-02), which is order 5.
    order = ("front", "face") + ORDERS[order if order in ORDERS else order_number(parts)]
    # Random face (user, 2026-10-06): Portrait Master's words ARE the Physical words - 7g's Physical
    # part holds the marker, so the order switch moves them in front of or behind the Scene. Older
    # saved layouts kept the marker in the face part or in the Positive Summary Signal part ("front"); for
    # those the typed Physical words are still left out (user, 2026-10-03).
    p = parts or {}
    old_layout = (str(p.get("physical") or "").strip() != PM_MARKER
                  and (str(p.get("face") or "").strip() == PM_MARKER or PM_MARKER in str(p.get("front") or "")))
    for key in order:
        text = str(p.get(key) or "").strip()
        if key == "physical" and old_layout:
            continue
        if PM_MARKER in text:
            text = text.replace(PM_MARKER, plain_nationality_mix(str(face_live or "")).strip())
            text = ", ".join(x for x in (y.strip() for y in text.split(",")) if x)   # no empty slot if no words
        text = trim_commas(text)
        if text:
            out.append(text)
    return ", ".join(out)


def trim_commas(text):
    """A part without its own first and last commas, so the joiner's ", " is the only comma between two parts - no
    ",," (user, 2026-11-11, Q168 = 1). The same rule as the page's joinParts in prompt_slots.js."""
    return re.sub(r"^[\s,]+|[\s,]+$", "", str(text or ""))


class FreedomFinalPrompt:
    """STEP 7k - FINAL COMBINED PROMPT: read-only, filled by the green buttons (7j until 2026-11-09, 7i until
    2026-10-30, 7h before)."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                # Hidden on the page. JSON: {"front", "face", "physical", "actions", "scene", "negfront",
                # "negative", "order" (1-6), "all_orders" (true/false)} as last put there by the green buttons,
                # the six order buttons and the tick box.
                "final_parts": ("STRING", {"default": "{}", "multiline": True}),
            },
            "optional": {
                "front": ("STRING", {"forceInput": True,
                          "tooltip": "From STEP 7e Positive Summary Signal (only checked, not used)."}),
                "face_text": ("STRING", {"forceInput": True,
                              "tooltip": "From STEP 5: her trigger word, or Portrait Master's words. "
                                         "Portrait Master's words are used from here at Run."}),
                "physical": ("STRING", {"forceInput": True,
                             "tooltip": "From STEP 7h Physical Description (only checked, not used)."}),
                "scene": ("STRING", {"forceInput": True,
                          "tooltip": "From STEP 7f Camera, framing, lighting, scene (only checked, not used)."}),
                "negative": ("STRING", {"forceInput": True,
                             "tooltip": "From STEP 7j Don't-want Prompt (only checked, not used)."}),
                "negfront": ("STRING", {"forceInput": True,
                             "tooltip": "From STEP 7i Negative Summary Signal (only checked, not used)."}),
                # last, so the older inputs keep their places (saved wires point at them by number)
                "actions": ("STRING", {"forceInput": True,
                            "tooltip": "From STEP 7g Actions and poses (only checked, not used)."}),
            },
        }

    # "negative": the DON'T WANT section, as last put there by the Don't-want box's green button (user,
    # 2026-10-03, answer 4: it has the same button package as the Scene and Physical boxes).
    # "negfront": the Negative Summary Signal's part, as last put there by its green button; it goes in
    # front of "negative" (user, 2026-10-30, Q36 = 1, Q42 = 1).
    # Every output is a LIST (user, 2026-11-09, Q144 = 4): one item normally, or six - one per order - when the
    # "make all six orders" tick box is ticked. ComfyUI then runs every box after this one once per item, with
    # the same seed, so only the order differs. "order" says which order each item is (1-6), for STEP 11b.
    RETURN_TYPES = ("STRING", "STRING", "INT")
    RETURN_NAMES = ("prompt", "negative", "order")
    OUTPUT_IS_LIST = (True, True, True)
    FUNCTION = "run"
    CATEGORY = "Freedom"
    DESCRIPTION = ("STEP 7k FINAL COMBINED PROMPT. Read-only. Shows, and sends to the engine, "
                   "the Positive Summary Signal, her trigger word, then Physical, Actions and poses, and Camera, "
                   "framing, lighting, scene in the order picked with the six numbered buttons, and the don't-want "
                   "words (the Negative Summary Signal, then the Don't-want box), as last put there "
                   "by the green buttons. With the tick box on, one Run makes all six orders.")

    def run(self, final_parts="{}", front="", face_text="", physical="", scene="", negative=None, negfront=None,
            actions=None):
        log = logging.getLogger("freedom_prompt_slots")
        try:
            parts = json.loads(final_parts or "{}")
        except Exception:
            parts = {}
        if not isinstance(parts, dict):
            parts = {}
        orders = sorted(ORDERS) if parts.get("all_orders") is True else [order_number(parts)]
        prompts = [join_final(parts, face_text, o) for o in orders]
        finished = prompts[0]
        # Only a note in the log: option 1 sends the final box as it is, even when a
        # box has changed since its green button was last pressed.
        # Her trigger word sits inside the Positive Summary Signal part (after the model's text, since
        # 2026-10-01) but is not part of the Positive Summary Signal node's own text - leave it out here.
        saved_front = str(parts.get("front") or "")
        trig = str(parts.get("trig") or "").strip()
        if trig:
            saved_front = ", ".join(x for x in (p.strip() for p in saved_front.replace(trig, "").split(", ")) if x)
        saved = {"Positive Summary Signal": saved_front, "Physical": parts.get("physical"),
                 "Camera, framing, lighting, scene": parts.get("scene"), "Actions and poses": parts.get("actions"),
                 "Don't-want": parts.get("negative"), "Negative Summary Signal": parts.get("negfront")}
        checked = [("Positive Summary Signal", front), ("Physical", physical), ("Camera, framing, lighting, scene", scene)]
        if actions is not None:
            checked.append(("Actions and poses", actions))
        if negative is not None:
            checked.append(("Don't-want", negative))
        if negfront is not None:
            checked.append(("Negative Summary Signal", negfront))
        stale = [name for name, live in checked
                 if str(live or "").strip().rstrip(",").strip() != str(saved[name] or "").strip().rstrip(",").strip()]
        # the don't-want words: the Negative Summary Signal first, then the Don't-want box (Q42 = 1)
        finished_negative = ", ".join(x for x in (str(parts.get(k) or "").strip().strip(",").strip()
                                                  for k in ("negfront", "negative")) if x)
        log.info("[Freedom] STEP 7k FINAL COMBINED PROMPT sent (order%s %s, %d characters, don't-want %d characters)%s",
                 "s" if len(orders) > 1 else "", ", ".join(str(o) for o in orders), len(finished), len(finished_negative),
                 ("; changed since its green button: " + ", ".join(stale)) if stale else "")
        return {"ui": {"finished_prompt": prompts, "finished_negative": [finished_negative],
                       "finished_orders": orders},
                "result": (prompts, [finished_negative] * len(orders), orders)}


NODE_CLASS_MAPPINGS = {
    "FreedomPromptSlots": FreedomPromptSlots,
    "FreedomPhraseSlots": FreedomPhraseSlots,
    "FreedomPromptParts": FreedomPromptParts,
    "FreedomScenePrompt": FreedomScenePrompt,
    "FreedomActionsPrompt": FreedomActionsPrompt,
    "FreedomPhysicalPrompt": FreedomPhysicalPrompt,
    "FreedomNegativePrompt": FreedomNegativePrompt,
    "FreedomFinalPrompt": FreedomFinalPrompt,
}
NODE_DISPLAY_NAME_MAPPINGS = {
    "FreedomPromptSlots": "Freedom Prompt Slots",
    "FreedomPhraseSlots": "Freedom Phrase Slots",
    "FreedomPromptParts": "Freedom Prompt - physical + everything else",
    "FreedomScenePrompt": "Camera, framing, lighting, scene",
    "FreedomActionsPrompt": "Actions and poses",
    "FreedomPhysicalPrompt": "Physical Description Prompt",
    "FreedomNegativePrompt": "Don't-want Prompt",
    "FreedomFinalPrompt": "FINAL COMBINED PROMPT",
}


# --------------------------------------------------------------------------- #
# web routes - everything the buttons do goes through here
# --------------------------------------------------------------------------- #
if _HAS_SERVER:
    routes = PromptServer.instance.routes

    @routes.get("/freedom/promptslots/list")
    async def _prompts_list(request):
        return web.json_response({"prompts": _read_prompts()})

    @routes.post("/freedom/promptslots/save")
    async def _prompts_save(request):
        """Write over the slot the dial is on. Slot numbers arrive 1-based."""
        body = await request.json()
        try:
            slot = int(body.get("slot", 0))
        except (TypeError, ValueError):
            return web.json_response({"ok": False,
                                      "error": "that slot number is not a number"})
        prompts = _read_prompts()
        if slot < 1 or slot > len(prompts):
            return web.json_response({"ok": False,
                                      "error": "slot " + str(slot) +
                                               " is empty - use Save as instead"})
        name = str(body.get("name", "")).strip()
        prompts[slot - 1] = {"name": name or prompts[slot - 1]["name"],
                             "positive": str(body.get("positive", ""))}
        _write(PROMPTS_FILE, "prompts", prompts)
        return web.json_response({"ok": True, "slot": slot, "prompts": prompts})

    @routes.post("/freedom/promptslots/saveas")
    async def _prompts_saveas(request):
        """Add a new prompt at the end of the shelf and report its slot number."""
        body = await request.json()
        name = str(body.get("name", "")).strip()
        if not name:
            return web.json_response({"ok": False,
                                      "error": "type a name in the name box first"})
        prompts = _read_prompts()
        if len(prompts) >= MAX_PROMPT_SLOTS:
            return web.json_response({"ok": False,
                                      "error": "the shelf is full at " +
                                               str(MAX_PROMPT_SLOTS)})
        prompts.append({"name": name, "positive": str(body.get("positive", ""))})
        _write(PROMPTS_FILE, "prompts", prompts)
        return web.json_response({"ok": True, "slot": len(prompts), "prompts": prompts})

    @routes.post("/freedom/promptslots/rename")
    async def _prompts_rename(request):
        """Give the slot the dial is on a new name. Its text is left alone."""
        body = await request.json()
        try:
            slot = int(body.get("slot", 0))
        except (TypeError, ValueError):
            return web.json_response({"ok": False,
                                      "error": "that slot number is not a number"})
        name = str(body.get("name", "")).strip()
        if not name:
            return web.json_response({"ok": False,
                                      "error": "type the new name in the name box first"})
        prompts = _read_prompts()
        if slot < 1 or slot > len(prompts):
            return web.json_response({"ok": False,
                                      "error": "slot " + str(slot) + " is empty"})
        old = prompts[slot - 1]["name"]
        prompts[slot - 1]["name"] = name
        _write(PROMPTS_FILE, "prompts", prompts)
        return web.json_response({"ok": True, "slot": slot, "old": old, "prompts": prompts})

    @routes.post("/freedom/promptslots/delete")
    async def _prompts_delete(request):
        """Take one prompt off the shelf. Everything after it moves up a slot."""
        body = await request.json()
        try:
            slot = int(body.get("slot", 0))
        except (TypeError, ValueError):
            return web.json_response({"ok": False,
                                      "error": "that slot number is not a number"})
        prompts = _read_prompts()
        if slot < 1 or slot > len(prompts):
            return web.json_response({"ok": False,
                                      "error": "slot " + str(slot) + " is already empty"})
        gone = prompts.pop(slot - 1)
        _write(PROMPTS_FILE, "prompts", prompts)
        return web.json_response({"ok": True, "deleted": gone["name"], "prompts": prompts})

    # ---- the two STEP 7 box shelves: /freedom/partslots/<physical|scene>/... ----
    def _kind(request):
        kind = request.match_info.get("kind", "")
        return kind if kind in PART_FILES else None

    def _slot_of(body):
        try:
            return int(body.get("slot", 0))
        except (TypeError, ValueError):
            return None

    @routes.get("/freedom/partslots/{kind}/list")
    async def _parts_list(request):
        kind = _kind(request)
        if not kind:
            return web.json_response({"ok": False, "error": "unknown shelf"})
        return web.json_response({"ok": True, "items": _read_parts(kind)})

    @routes.post("/freedom/partslots/{kind}/save")
    async def _parts_save(request):
        kind = _kind(request)
        if not kind:
            return web.json_response({"ok": False, "error": "unknown shelf"})
        body = await request.json()
        slot = _slot_of(body)
        if slot is None:
            return web.json_response({"ok": False,
                                      "error": "that slot number is not a number"})
        items = _read_parts(kind)
        if slot < 1 or slot > len(items):
            return web.json_response({"ok": False,
                                      "error": "slot " + str(slot) +
                                               " is empty - use Save as instead"})
        name = str(body.get("name", "")).strip()
        # A rename on overwrite (an old preset getting its rf_/tf_ name) may not take another's name.
        if name and any(j != slot - 1 and i["name"].strip().lower() == name.lower() for j, i in enumerate(items)):
            return web.json_response({"ok": False,
                                      "error": '"' + name + '" is already on this shelf - nothing was saved'})
        items[slot - 1] = {"name": name or items[slot - 1]["name"],
                           "text": str(body.get("text", ""))}
        _write(PART_FILES[kind], "items", items)
        return web.json_response({"ok": True, "slot": slot, "items": items})

    @routes.post("/freedom/partslots/{kind}/saveas")
    async def _parts_saveas(request):
        kind = _kind(request)
        if not kind:
            return web.json_response({"ok": False, "error": "unknown shelf"})
        body = await request.json()
        name = str(body.get("name", "")).strip()
        if not name:
            return web.json_response({"ok": False,
                                      "error": "type a name in the name box first"})
        items = _read_parts(kind)
        # No Save as duplicates (user, 2026-10-03): a name already on this shelf is refused.
        if any(i["name"].strip().lower() == name.lower() for i in items):
            return web.json_response({"ok": False,
                                      "error": '"' + name + '" is already on this shelf - pick that one and '
                                               "press Save (overwrite), or type a different name"})
        if len(items) >= MAX_PROMPT_SLOTS:
            return web.json_response({"ok": False,
                                      "error": "the shelf is full at " +
                                               str(MAX_PROMPT_SLOTS)})
        items.append({"name": name, "text": str(body.get("text", ""))})
        _write(PART_FILES[kind], "items", items)
        return web.json_response({"ok": True, "slot": len(items), "items": items})

    @routes.post("/freedom/partslots/{kind}/rename")
    async def _parts_rename(request):
        """Give the slot the dial is on a new name. Its text is left alone."""
        kind = _kind(request)
        if not kind:
            return web.json_response({"ok": False, "error": "unknown shelf"})
        body = await request.json()
        slot = _slot_of(body)
        if slot is None:
            return web.json_response({"ok": False,
                                      "error": "that slot number is not a number"})
        name = str(body.get("name", "")).strip()
        if not name:
            return web.json_response({"ok": False,
                                      "error": "type the new name in the name box first"})
        items = _read_parts(kind)
        if slot < 1 or slot > len(items):
            return web.json_response({"ok": False,
                                      "error": "slot " + str(slot) + " is empty"})
        old = items[slot - 1]["name"]
        items[slot - 1]["name"] = name
        _write(PART_FILES[kind], "items", items)
        return web.json_response({"ok": True, "slot": slot, "old": old, "items": items})

    @routes.post("/freedom/partslots/{kind}/delete")
    async def _parts_delete(request):
        kind = _kind(request)
        if not kind:
            return web.json_response({"ok": False, "error": "unknown shelf"})
        body = await request.json()
        slot = _slot_of(body)
        if slot is None:
            return web.json_response({"ok": False,
                                      "error": "that slot number is not a number"})
        items = _read_parts(kind)
        if slot < 1 or slot > len(items):
            return web.json_response({"ok": False,
                                      "error": "slot " + str(slot) + " is already empty"})
        gone = items.pop(slot - 1)
        _write(PART_FILES[kind], "items", items)
        return web.json_response({"ok": True, "deleted": gone["name"], "items": items})

    @routes.get("/freedom/phrases/list")
    async def _phrases_list(request):
        return web.json_response({"phrases": _read_phrases()})

    @routes.post("/freedom/phrases/add")
    async def _phrases_add(request):
        """Put a highlighted stretch of words on the phrase shelf."""
        body = await request.json()
        text = str(body.get("text", "")).strip()
        if not text:
            return web.json_response({"ok": False,
                                      "error": "highlight some words first"})
        phrases = _read_phrases()
        if text in phrases:
            return web.json_response({"ok": True, "slot": phrases.index(text) + 1,
                                      "phrases": phrases, "already": True})
        if len(phrases) >= MAX_PHRASE_SLOTS:
            return web.json_response({"ok": False,
                                      "error": "the shelf is full at " +
                                               str(MAX_PHRASE_SLOTS)})
        phrases.append(text)
        _write(PHRASES_FILE, "phrases", phrases)
        return web.json_response({"ok": True, "slot": len(phrases), "phrases": phrases})


    @routes.post("/freedom/phrases/rename")
    async def _phrases_rename(request):
        """A phrase has no separate name - the words ARE its name. Renaming one
        changes its words, in place, at the same slot."""
        body = await request.json()
        try:
            slot = int(body.get("slot", 0))
        except (TypeError, ValueError):
            return web.json_response({"ok": False,
                                      "error": "that slot number is not a number"})
        text = str(body.get("text", "")).strip()
        if not text:
            return web.json_response({"ok": False, "error": "the new words are empty"})
        phrases = _read_phrases()
        if slot < 1 or slot > len(phrases):
            return web.json_response({"ok": False,
                                      "error": "slot " + str(slot) + " is empty"})
        if text in phrases and phrases.index(text) != slot - 1:
            return web.json_response({"ok": False,
                                      "error": "that phrase is already on the shelf at slot "
                                               + str(phrases.index(text) + 1)})
        old = phrases[slot - 1]
        phrases[slot - 1] = text
        _write(PHRASES_FILE, "phrases", phrases)
        return web.json_response({"ok": True, "slot": slot, "old": old, "phrases": phrases})

    @routes.post("/freedom/phrases/delete")
    async def _phrases_delete(request):
        """Take one phrase off the shelf. Everything after it moves up a slot."""
        body = await request.json()
        try:
            slot = int(body.get("slot", 0))
        except (TypeError, ValueError):
            return web.json_response({"ok": False,
                                      "error": "that slot number is not a number"})
        phrases = _read_phrases()
        if slot < 1 or slot > len(phrases):
            return web.json_response({"ok": False,
                                      "error": "slot " + str(slot) + " is already empty"})
        gone = phrases.pop(slot - 1)
        _write(PHRASES_FILE, "phrases", phrases)
        return web.json_response({"ok": True, "deleted": gone, "phrases": phrases})
