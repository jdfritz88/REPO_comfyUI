# =============================================================================
# FREEDOM SYSTEM - picture conversion (STEP 12), added 2026-11-16
#
# User, 2026-11-16: STEP 2a gets a third choice, "picture_conversion", with its own path (STEP 12: an existing
# picture, such as a game drawing, is turned into a lifelike photo by the Qwen editor) and its own recipes. "The
# prompts that were used to create what you've already done: the first set up conversions from illustration to
# lifelike, the monika glitch, the scene conversions, all need to be saved prompt templates in the new node group".
#
# FreedomPictureTemplates - the template package (STEP 12b). Screen only: no inputs or outputs, so the server never
# runs it. Its panel (web/templates_panel.js) lists the saved prompt templates, shows each one's plain-words
# description, LOADS one into STEP 12's word boxes, and has Save, Save as and Delete (house rule: only a Save
# button writes a template; every package has Save as; Rename gives a saved one a new name).
#
# A template is one file in user/default/picture_conversion_templates/<name>.json:
#   {"name", "description", "fields": {role: text}}
# where each role is the hidden tag of one text field in STEP 12's word boxes (WORD_BOXES below) - the same tags the
# batch scripts read, so a loaded template is what the next batch run uses once the workflow is saved.
# Names follow STEP 7's saved-prompt rule: pc_<family>_family_<name>; pc = picture conversion, family Qwen.
#
# The page also greys out (mutes) the boxes the chosen 2a mode does not use (web/mode_lock.js); the server-side
# lock-out is freedom_face_router's FreedomModeGate.
# =============================================================================
import json
import logging
import os
import re

import folder_paths

from . import sansclothes

try:
    from server import PromptServer
    from aiohttp import web
    _HAS_SERVER = True
except Exception:                       # pragma: no cover
    _HAS_SERVER = False

log = logging.getLogger("freedom_picture_conversion")
STORE = os.path.join(folder_paths.get_user_directory(), "default", "picture_conversion_templates")
PREFIX = "pc_Qwen_family_"

# The text fields of STEP 12's word boxes that a template fills, by their hidden role tag, with the label the
# templates panel uses in its messages.
ROLES = [
    ("prompt_start", "Instruction start"),
    ("girl_Monika", "Monika's look"),
    ("girl_Sayori", "Sayori's look"),
    ("girl_Natsuki", "Natsuki's look"),
    ("girl_Yuri", "Yuri's look"),
    ("prompt_end", "Instruction end (character looks)"),
    ("expression", "Her expression ({face} = the look's face word)"),
    ("face_words", "Face words in place of the look's face word (empty = the look's own)"),
    ("look_extra", "Extra words at the very end"),
    ("scene_end", "Story scenes - instruction end"),
    ("scene_clothes_end", "Story scenes - stage 2 ending (only the clothes)"),
    ("scene_face_stage", "Story scenes - stage 3 words (her expression; {face} = the scene's face words)"),
    ("clothes_Monika", "Stage 2 - Monika's clothes"),
    ("clothes_Sayori", "Stage 2 - Sayori's clothes"),
    ("clothes_Natsuki", "Stage 2 - Natsuki's clothes"),
    ("clothes_Yuri", "Stage 2 - Yuri's clothes"),
    ("clothes_end", "Stage 2 - clothes ending"),
    # the new fashion set (2026-11-23, sansclothes.py; first used for spring, hence the role names): the user writes
    # each woman's new clothes by hand
    ("spring_Monika", "New fashion - Monika's new clothes"),
    ("spring_Sayori", "New fashion - Sayori's new clothes"),
    ("spring_Natsuki", "New fashion - Natsuki's new clothes"),
    ("spring_Yuri", "New fashion - Yuri's new clothes"),
    ("spring_end", "New fashion - ending ({clothes} = her new clothes)"),
    ("spring_negative", "New fashion - what to avoid"),
]
ROLE_NAMES = [r for r, _ in ROLES]

# ---- the prompts of the work done on 2026-11-16, exactly as the runs used them ---------------------------------
# Sources: logs/ddlc_lifelike_2026-11-16/RECORD.md, workflow_tools/make_v05_ddlc_lifelike.py, ddlc_lifelike_batch.py,
# ddlc_scenes_batch.py, input/ddlc_looks/_index.json, and Freedom_SDXL_v05's STEP 12 boxes.
_START = "change the picture 1 to realistic photograph,"
_LOOKS = {
    "girl_Monika": "a real woman in her twenties with long coral-brown hair in a high ponytail tied with a white bow "
                   "and green eyes, wearing modern everyday clothes: a cream knit sweater and dark blue jeans",
    "girl_Sayori": "a real woman in her twenties with short strawberry-blonde hair with a red bow and blue eyes, "
                   "wearing modern everyday clothes: a light blue hoodie and light wash jeans",
    "girl_Natsuki": "a real woman in her twenties with short pink hair with red hair clips and pink eyes, wearing "
                    "modern everyday clothes: a pink t-shirt under an open denim jacket and black jeans",
    "girl_Yuri": "a real woman in her twenties with long straight dark purple hair with purple hair clips and purple "
                 "eyes, wearing modern everyday clothes: a long burgundy cardigan over a black top and dark trousers",
}
_END_FIRST = ("Keep the same pose, the same framing and the same facial expression as picture 1. Real skin, real hair, "
              "natural soft daylight, plain white studio background.")
_END_ONE = _END_FIRST + " Show exactly one woman in the picture."
_EXPR = "Her facial expression: {face}, exactly as in picture 1."
# The last sentences of "WHEN TO PICK IT" say which group a starting template belongs to: a drawing of one person
# (the background is cut away) or a full-screen drawing with a room, and how the two "new_fashion" sets differ.
_NEW_FASHION = (" The two \"new_fashion\" sets do a different job: they start from finished photos, and their words "
                "ask the editor to change her clothes and keep the rest.")
_GROUP_ONE = (" It is one of the three sets for a drawing of one person; the two \"story_scenes\" sets are for a "
              "full-screen drawing with a room." + _NEW_FASHION)
_GROUP_ROOM = (" It is one of the two sets for a full-screen drawing with a room; the three other \"ddlc\" sets are "
               "for a drawing of one person with the background cut away." + _NEW_FASHION)
# A field given as "__V05__" below is read from v05's own STEP 12 word boxes when the template is first written
# (see _seed), so its words exist in one place only.

SEEDS = [
    (PREFIX + "ddlc_looks_first_try",
     "WHAT IT IS FOR: This set of words turns a drawing of one person into a lifelike photo of that person"
     " in everyday clothes. It does the job in one pass. The background is cut away, so only she is left in "
     "the picture.\n\n"
     "HOW IT WORKS: The words have four parts. The start tells the editor to make the drawing a real "
     "photograph. The look describes the person: hair, eyes and clothes. The end asks for the same pose "
     "and the same framing on a plain white background. The last line names the person's expression.\n\n"
     "EXAMPLE: A cartoon drawing of a smiling woman with a long ponytail becomes a photo of a real woman "
     "with a long ponytail, smiling, standing the same way, in a sweater and jeans.\n\n"
     "WHEN TO PICK IT: Pick it when a close likeness is enough and you want the quickest result. Its weak "
     "point is that the face shape, the hair and the pose can drift away from the drawing. If that bothers"
     " you, pick the \"looks_exact\" set." + _GROUP_ONE + "\n\n"
     "IS IT A STEP? No. This set stands alone. You load one set, not one after another.",
     dict(prompt_start=_START, **_LOOKS, prompt_end=_END_FIRST, expression=_EXPR, face_words="", look_extra="")),
    (PREFIX + "ddlc_monika_glitch",
     "WHAT IT IS FOR: This set of words is for a drawing that has a picture error on purpose, such as torn"
     " blocks and shifted slices, like a broken video frame. Monika's glitch picture in the game is one. The "
     "photo must keep that error. The background is cut away, so only she is left in the picture.\n\n"
     "HOW IT WORKS: It is the one-pass set with two additions. The face words are fixed to \"a calm, eerie "
     "smile\", so the editor does not guess the expression from a damaged face. The extra words at the very"
     " end tell the editor to keep the glitch exactly where it is. The end also says to show exactly one "
     "person, because a glitch drawing can look like two people.\n\n"
     "EXAMPLE: A drawing of a woman whose left side is broken into square blocks becomes a photo of a real"
     " woman whose left side is broken into the same square blocks.\n\n"
     "WHEN TO PICK IT: Pick it only for a drawing with a deliberate glitch. On a normal drawing the extra "
     "words would add an error that is not there." + _GROUP_ONE + "\n\n"
     "IS IT A STEP? No. This set stands alone.",
     dict(prompt_start=_START, **_LOOKS, prompt_end=_END_ONE, expression=_EXPR, face_words="a calm, eerie smile",
          look_extra="Keep the digital glitch effect of picture 1 exactly where it is, as a glitch on the photo: the "
                     "torn rectangular blocks and displaced slices over her left side, like a corrupted video frame.")),
    (PREFIX + "ddlc_story_scenes",
     "WHAT IT IS FOR: This set of words turns a full-screen drawing of a person in a room into a lifelike "
     "photo, and keeps the room. It does the job in one pass.\n\n"
     "HOW IT WORKS: The words are the start, the person's look, and a scene ending that says to keep the "
     "same room and everything in it. There is no expression line. The background is not cut away, so the "
     "photo fills the whole screen like the drawing.\n\n"
     "EXAMPLE: A drawing of a woman sitting at a desk in a classroom becomes a photo of a real woman "
     "sitting at the same desk in the same classroom.\n\n"
     "WHEN TO PICK IT: Pick it when a close likeness of the scene is enough. Its weak point is that the "
     "pose, the hands and the expression can drift away from the drawing. If that bothers you, pick the "
     "\"story_scenes_exact\" set." + _GROUP_ROOM + "\n\n"
     "IS IT A STEP? No. This set stands alone. You load one set, not one after another.",
     dict(prompt_start=_START, **_LOOKS, scene_end="__V05__")),
    (PREFIX + "new_fashion_copy_from",
     "WHAT IT IS FOR: This set of words makes a new fashion out of a finished one. For every picture of the "
     "finished fashion the editor generates the whole picture anew from that picture and the words, and the "
     "words ask it to change only the clothes.\n\n"
     "HOW IT WORKS: You pick two folders in the \"Batch folders\" box: the copy from folder holds the "
     "finished pictures, and the copy to folder is where the new ones are saved under the same names. This "
     "set fills the two fields that tell the editor how to work: the ending, which says to change only the "
     "clothes and keep the face, hair, pose and room, and the words for what to avoid. It does not fill "
     "the clothes fields. You write each person's new clothes yourself.\n\n"
     "EXAMPLE: The copy from folder holds 200 photos of people in winter coats. You write \"a light yellow "
     "sundress\" for one person and \"a white shirt and beige shorts\" for another. One press of Run saves "
     "200 photos of the same people in the same poses, now in the summer clothes.\n\n"
     "WHEN TO PICK IT: Pick it each time you begin a new fashion from a finished one. After Load, pick the "
     "two folders, write the clothes, and press Run. Use Save as to keep your clothes words under the new "
     "fashion's name.\n\n"
     "IS IT A STEP? No. This set stands alone. It leaves the clothes fields and the other word boxes as "
     "they are.",
     dict(spring_end="__V05__", spring_negative="__V05__")),
]


def _safe(name):
    return re.sub(r'[\\/:*?"<>|]+', "_", str(name or "")).strip()


def _path(name):
    return os.path.join(STORE, _safe(name) + ".json")


# Which job each template is for: Load sets STEP 12's "Run makes" box to it (user, 2026-11-24: "Can it just copy
# the template choice?"). A template saved from the page stores the job "Run makes" was on at that moment. The
# templates below were written before that and carry no job in their files, so theirs is listed here.
# The copy-from-to recipe has its own choice in box 2a (Group 13, 2026-12-05), so its templates name no Group 12 job.
JOBS = sansclothes.FreedomStep12Job.JOBS                      # one look try / one scene try
JOB_OF_OLD = {PREFIX + "ddlc_looks_first_try": JOBS[0], PREFIX + "ddlc_looks_exact": JOBS[0],
              PREFIX + "ddlc_monika_glitch": JOBS[0], PREFIX + "ddlc_story_scenes": JOBS[1],
              PREFIX + "ddlc_story_scenes_exact": JOBS[1]}


def _job(name, stored):
    return stored if stored in JOBS else JOB_OF_OLD.get(name, "")


def _write(name, description, fields, job=""):
    os.makedirs(STORE, exist_ok=True)
    data = {"name": name, "description": str(description or ""), "job": _job(name, job),
            # only the boxes this template has words for: a box it has no words for is left as it is at Load
            # (the templates made before stage 2 existed have no clothes words)
            "fields": {r: str(v or "") for r, v in (fields or {}).items() if r in ROLE_NAMES}}
    tmp = _path(name) + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    os.replace(tmp, _path(name))
    return data


def _read_all():
    out = []
    if os.path.isdir(STORE):
        for fn in sorted(os.listdir(STORE)):
            if fn.endswith(".json"):
                try:
                    with open(os.path.join(STORE, fn), encoding="utf-8") as f:
                        d = json.load(f)
                    out.append({"name": d.get("name") or fn[:-5], "description": d.get("description") or "",
                                "job": _job(d.get("name") or fn[:-5], d.get("job")),
                                "fields": {r: str(v or "") for r, v in (d.get("fields") or {}).items()
                                           if r in ROLE_NAMES}})
                except Exception as e:
                    log.warning("[Freedom] picture conversion: template %s could not be read (%s)", fn, e)
    return out


def _v05_words():
    """The words now in v05's STEP 12 word boxes, by role - exactly what the batch scripts read."""
    p = os.path.join(folder_paths.get_user_directory(), "default", "workflows", "Freedom_SDXL_v05.json")
    try:
        with open(p, encoding="utf-8") as f:
            return step12_words(json.load(f))
    except Exception as e:
        log.warning("[Freedom] picture conversion: could not read v05's STEP 12 word boxes (%s)", e)
    return {}


SEEDED = os.path.join(STORE, "starting_templates_written.txt")


def _seed():
    """Writes each starting template once, ever - never over a saved one (house rule: only a Save button writes),
    and not again after the user renamed or deleted it: the names already written are kept in SEEDED."""
    try:
        with open(SEEDED, encoding="utf-8") as f:
            done = set(f.read().split())
    except OSError:
        done = set()
    v05 = None
    for name, desc, fields in SEEDS:
        if name in done:
            continue
        if not os.path.exists(_path(name)):
            fields = dict(fields)
            lacking = [r for r, v in fields.items() if v == "__V05__"]
            if lacking:
                v05 = _v05_words() if v05 is None else v05
                empty = [r for r in lacking if not v05.get(r)]
                if empty:
                    log.warning("[Freedom] picture conversion: template %s not written - v05's word boxes have "
                                "no words for %s", name, ", ".join(empty))
                    continue
                fields.update({r: v05[r] for r in lacking})
            _write(name, desc, fields)
            log.info("[Freedom] picture conversion: starting template %s written", name)
        done.add(name)
    os.makedirs(STORE, exist_ok=True)
    with open(SEEDED, "w", encoding="utf-8") as f:
        f.write("\n".join(sorted(done)) + "\n")


# ---- STEP 12's word boxes: one box per job, many text fields in it (user, 2026-11-24) -------------------------------
# Until 2026-11-24 every text of STEP 12 sat in its own ComfyUI text box (29 boxes). The user asked for them combined,
# grouped by job, each text field resizable in width and height, and the same day for the joining boxes
# (StringConcatenate, StringReplace) to go: the photo and story scene word boxes now hand out the finished
# instruction themselves. Each class below is one job's box with one text input per field. Its panel (web/word_boxes.js) shows the fields; the role of each field is the same
# hidden tag as before, kept in the box's properties.freedom_ddlc_roles (in field order), so the templates of STEP
# 12b, the Run button of the spring set and the batch scripts still find every text by its role.
# No "dynamicPrompts" here: these texts hold {face} and {clothes}, which must reach the next box as written.
# (role, field name, label shown above the field)
WORD_BOXES = {
    "FreedomWordsPhotoPerson": ("words_photo_person", [
        ("prompt_start", "instruction_start", "Instruction start (the LoRA maker's trigger words)"),
        ("girl_Monika", "monika_look", "Monika's look (hair, eyes, clothes)"),
        ("girl_Sayori", "sayori_look", "Sayori's look (hair, eyes, clothes)"),
        ("girl_Natsuki", "natsuki_look", "Natsuki's look (hair, eyes, clothes)"),
        ("girl_Yuri", "yuri_look", "Yuri's look (hair, eyes, clothes)"),
        ("prompt_end", "instruction_end", "Instruction end: copy the drawing exactly (same for every look)"),
        ("expression", "expression", "Her expression (the face word goes in place of {face})"),
        ("face_words", "face_words", "Face words for a try on this page, put in place of {face} (the batch uses each look's own)"),
        ("look_extra", "extra_words", "Extra words at the very end (a try on this page; the batch uses each look's own)"),
    ]),
    "FreedomWordsPhotoClothes": ("words_photo_clothes", [
        ("clothes_Monika", "monika_clothes", "Monika's clothes"),
        ("clothes_Sayori", "sayori_clothes", "Sayori's clothes"),
        ("clothes_Natsuki", "natsuki_clothes", "Natsuki's clothes"),
        ("clothes_Yuri", "yuri_clothes", "Yuri's clothes"),
        ("clothes_end", "clothes_ending", "Clothes ending: remove the uniform, keep everything else"),
    ]),
    "FreedomWordsStoryScenes": ("words_story_scenes", [
        ("scene_end", "scene_instruction_end", "Stage 1 instruction end: copy the drawing exactly"),
        ("scene_pose", "scene_pose", "The try scene's pose words (the batch uses each scene's own)"),
        ("scene_face_words", "scene_face_words", "The try scene's face words, in place of {face} (the batch uses each scene's own)"),
        ("scene_clothes_end", "scene_clothes_ending", "Stage 2 ending: remove the uniform, keep everything else"),
        ("scene_face_stage", "scene_face_stage", "Stage 3 words: paint her face with the drawing's expression ({face} = the face words)"),
        ("scene_ear_stage", "scene_extra_place_stage", "Stage 4 words: an extra place on its own (batch only; its boxes are switched off on this page)"),
    ]),
    "FreedomWordsHair": ("words_hair", [
        ("hair_sizes", "hair_sizes", "Sizes, one line per woman: name, hair, head (hair = how far her hair reaches past her face, "
                                     "head = her head's size, both compared with today). A woman with no numbers is not run yet"),
        ("hair_look_words", "hair_words_photos", "Words for the 153 photos (cut-out): what the editor paints where the smaller hair uncovered"),
        ("hair_scene_words", "hair_words_scenes", "Words for the 35 story scenes (the room stays): batch only"),
    ]),
    "FreedomWordsSpring": ("words_spring", [
        ("spring_Monika", "monika_spring", "Monika's new clothes (you write them)"),
        ("spring_Sayori", "sayori_spring", "Sayori's new clothes (you write them)"),
        ("spring_Natsuki", "natsuki_spring", "Natsuki's new clothes (you write them)"),
        ("spring_Yuri", "yuri_spring", "Yuri's new clothes (you write them)"),
        ("spring_end", "spring_ending", "Ending ({clothes} = her new clothes)"),
        ("spring_negative", "spring_avoid", "What to avoid"),
    ]),
    # Group 13's sentences that the batch box adds after her words (user 2026-12-05:
    # every prompt word lives in a prompt box; until then they were written in sansclothes.py)
    "FreedomWordsSizeSentence": ("words_size", [
        ("size_cut_out", "size_cut_out", "Size sentence for a cut-out photo (added after her words when her body is new)"),
        ("size_kept", "size_kept", "Size sentence for a scene or menu picture (added after her words when her body is new)"),
    ]),
    "FreedomWordsCardSentence": ("words_card", [
        ("card_body", "card_body", "Card sentence when picture 2 is her body card (added last)"),
        ("card_outfit", "card_outfit", "Card sentence when picture 2 is her outfit card (added last)"),
    ]),
    # the words Claude's tests add (logs/ddlc_nude_redo/models/feature_points_test/feature_points_test.py reads them
    # from the saved workflow by their role tags; a normal Run leaves these boxes out)
    "FreedomWordsTestHands": ("words_test_hands", [
        ("test_hands_sentence", "hands_sentence", "Hands sentence ({hands} = each hand's words below, joined)"),
        ("test_hand_one", "hand_one", "One hand ({side} = left or right of the picture, {state} = its words below)"),
        ("test_hand_and", "hand_and", "The word between two hands"),
        ("test_hand_fisted", "hand_fisted", "A hand closed into a fist"),
        ("test_hand_open", "hand_open", "A hand fully open"),
        ("test_hand_partly", "hand_partly", "A hand partly open"),
        ("test_hand_unknown", "hand_unknown", "A hand whose state the finger scan could not judge"),
    ]),
    "FreedomWordsTestCircles": ("words_test_circles", [
        ("test_circles", "circles_sentence", "Circles sentence ({circled} = the names of the circled parts, joined)"),
        ("test_circle_eye", "circle_eye", "Name of her circled eyes"),
        ("test_circle_mouth", "circle_mouth", "Name of her circled mouth"),
        ("test_circle_hand", "circle_hand", "Name of her circled hands"),
        ("test_circle_and", "circle_and", "The word before the last circled name"),
        ("test_head", "head_sentence", "Head circle sentence ({hair} = her hairstyle below)"),
        ("test_hair_monika", "hair_monika", "Monika's hairstyle"),
        ("test_hair_sayori", "hair_sayori", "Sayori's hairstyle"),
        ("test_hair_natsuki", "hair_natsuki", "Natsuki's hairstyle"),
        ("test_hair_yuri", "hair_yuri", "Yuri's hairstyle"),
        ("test_colour_monika", "colour_monika", "Monika's hair colour"),
        ("test_colour_sayori", "colour_sayori", "Sayori's hair colour"),
        ("test_colour_natsuki", "colour_natsuki", "Natsuki's hair colour"),
        ("test_colour_yuri", "colour_yuri", "Yuri's hair colour"),
        ("test_pubic_plain", "pubic_plain", "Pubic circle sentence"),
        ("test_pubic_named", "pubic_named", "Pubic circle sentence naming her hair colour ({colour})"),
        ("test_strands", "strands_sentence", "Pubic hair strands sentence"),
    ]),
    "FreedomWordsTestMasks": ("words_test_masks", [
        ("test_part_eye", "part_eye", "Mask layer words: her eyes"),
        ("test_part_nose", "part_nose", "Mask layer words: her nose"),
        ("test_part_mouth", "part_mouth", "Mask layer words: her mouth"),
        ("test_part_shoulder", "part_shoulder", "Mask layer words: her shoulders"),
        ("test_part_hand", "part_hand", "Mask layer words: a hand ({state} = its words in the hands box)"),
        ("test_part_breast", "part_breast", "Mask layer words: the outer edge of a breast"),
        ("test_part_waistline", "part_waistline", "Mask layer words: her waistline"),
        ("test_part_hips", "part_hips", "Mask layer words: her hips"),
        ("test_mask_6a", "mask_6a", "Mask way 6a: white boxes as picture 2"),
        ("test_mask_6b", "mask_6b", "Mask way 6b: her body area as picture 2"),
        ("test_mask_6c", "mask_6c", "Mask way 6c: red circles as picture 2"),
    ]),
    "FreedomWordsTestAvoid": ("words_test_avoid", [
        ("test_pubic_from", "pubic_from", "Her pubic hair words the tests change (found in her words)"),
        ("test_pubic_to", "pubic_to", "... changed into these words"),
        ("test_avoid_always", "avoid_always", "Added to the don't-want words in every test run"),
        ("test_avoid_out", "avoid_out", "Taken out of the don't-want words from test t04 on (comma between them)"),
        ("test_avoid_out_more", "avoid_out_more", "Also taken out from test t06 on"),
        ("test_avoid_add", "avoid_add", "Added to the don't-want words from test t05 on"),
    ]),
}


WOMEN = ["Monika", "Sayori", "Natsuki", "Yuri"]
BUNDLE = "FREEDOM_WORDS"        # one word box's texts, handed to another word box over a single wire
# The joins between the texts, as the batch scripts make them (workflow_tools/ddlc_lifelike_batch.py instruction,
# ddlc_scenes_batch.py instruction): a space after the instruction start, ". " after her look, a space elsewhere.
AFTER_START, AFTER_LOOK = " ", ". "


def _texts(boxes):
    return {name: ("STRING", {"multiline": True, "default": "", "freedom_role": role, "freedom_label": label})
            for role, name, label in boxes}


def _try_with(default):
    return (WOMEN, {"default": default})


class FreedomWordsPhotoPerson:
    """Photo job, first pass. Gives the finished instruction for a try on this page: start + the picked woman's look
    + end + her expression (the face words in place of {face}) + the extra words. Until 2026-11-24 seven
    StringConcatenate / StringReplace boxes made this join on the canvas."""
    BOXES = WORD_BOXES["FreedomWordsPhotoPerson"][1]

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {**_texts(cls.BOXES), "try_on_this_page_with": _try_with("Sayori")}}

    RETURN_TYPES = ("STRING", BUNDLE)
    RETURN_NAMES = ("first_pass_instruction", "person_words")
    FUNCTION = "run"
    CATEGORY = "Freedom"

    def run(self, try_on_this_page_with="Sayori", **w):
        text = w["instruction_start"] + AFTER_START + w[try_on_this_page_with.lower() + "_look"]
        text = text + AFTER_LOOK + w["instruction_end"]
        text = text + " " + w["expression"].replace("{face}", w["face_words"])
        text = text + " " + w["extra_words"]
        return (text, dict(w, woman=try_on_this_page_with))


class FreedomWordsPhotoClothes:
    """Photo job, second pass: the picked woman's clothes + the clothes ending + the first pass's extra words."""
    BOXES = WORD_BOXES["FreedomWordsPhotoClothes"][1]

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {**_texts(cls.BOXES), "person_words": (BUNDLE,)}}

    RETURN_TYPES = ("STRING", BUNDLE)
    RETURN_NAMES = ("second_pass_instruction", "clothes_words")
    FUNCTION = "run"
    CATEGORY = "Freedom"

    def run(self, person_words, **w):
        text = w[person_words["woman"].lower() + "_clothes"] + " " + w["clothes_ending"] + " " + person_words["extra_words"]
        return (text, dict(w))


class FreedomWordsStoryScenes:
    """Story scenes: the finished words of stages 1 to 4 for a try on this page. Stage 1 = the first pass's start +
    the picked woman's look + the scene ending + the pose + her expression with the scene's face words; stage 2 =
    her clothes + the stage 2 ending + the pose + the same expression; stage 3 = its words with the face words in
    place of {face}; stage 4 = its words as written."""
    BOXES = WORD_BOXES["FreedomWordsStoryScenes"][1]

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {**_texts(cls.BOXES), "try_on_this_page_with": _try_with("Natsuki"),
                             "person_words": (BUNDLE,), "clothes_words": (BUNDLE,)}}

    RETURN_TYPES = ("STRING",) * 4
    RETURN_NAMES = ("stage_1_instruction", "stage_2_instruction", "stage_3_instruction", "stage_4_instruction")
    FUNCTION = "run"
    CATEGORY = "Freedom"

    def run(self, person_words, clothes_words, try_on_this_page_with="Natsuki", **w):
        woman = try_on_this_page_with.lower()
        face = person_words["expression"].replace("{face}", w["scene_face_words"])
        one = person_words["instruction_start"] + AFTER_START + person_words[woman + "_look"]
        one = one + AFTER_LOOK + w["scene_instruction_end"] + " " + w["scene_pose"] + " " + face
        two = clothes_words[woman + "_clothes"] + " " + w["scene_clothes_ending"] + " " + w["scene_pose"] + " " + face
        three = w["scene_face_stage"].replace("{face}", w["scene_face_words"])
        return (one, two, three, w["scene_extra_place_stage"])


def _word_box_class(boxes):
    """A word box whose texts go out as they are written, one output per text field (hair job, spring fashion set)."""
    class _WordBox:
        @classmethod
        def INPUT_TYPES(cls):
            return {"required": _texts(boxes)}

        RETURN_TYPES = ("STRING",) * len(boxes)
        RETURN_NAMES = tuple(name for _, name, _ in boxes)
        FUNCTION = "run"
        CATEGORY = "Freedom"

        def run(self, **words):
            return tuple(words.get(name, "") for _, name, _ in boxes)
    return _WordBox


WORD_BOX_CLASSES = {"FreedomWordsPhotoPerson": FreedomWordsPhotoPerson,
                    "FreedomWordsPhotoClothes": FreedomWordsPhotoClothes,
                    "FreedomWordsStoryScenes": FreedomWordsStoryScenes,
                    "FreedomWordsHair": _word_box_class(WORD_BOXES["FreedomWordsHair"][1]),
                    **{c: _word_box_class(WORD_BOXES[c][1]) for c in
                       ("FreedomWordsSpring", "FreedomWordsSizeSentence", "FreedomWordsCardSentence",
                        "FreedomWordsTestHands", "FreedomWordsTestCircles", "FreedomWordsTestMasks",
                        "FreedomWordsTestAvoid")}}
WORD_BOX_TITLES = {"FreedomWordsPhotoPerson": "photo job, first pass (the person)",
                   "FreedomWordsPhotoClothes": "photo job, second pass (her clothes)",
                   "FreedomWordsStoryScenes": "story scenes", "FreedomWordsHair": "hair job",
                   "FreedomWordsSpring": "copy-from-to, each person's words",
                   "FreedomWordsSizeSentence": "copy-from-to, size sentence",
                   "FreedomWordsCardSentence": "copy-from-to, card sentence",
                   "FreedomWordsTestHands": "copy-from-to test, hands",
                   "FreedomWordsTestCircles": "copy-from-to test, picture 2 circles",
                   "FreedomWordsTestMasks": "copy-from-to test, mask ways",
                   "FreedomWordsTestAvoid": "copy-from-to test, don't-want changes"}


def step12_words(workflow):
    """Every text of STEP 12's word boxes in a saved workflow, by role."""
    out = {}
    for n in workflow.get("nodes", []):
        roles = (n.get("properties") or {}).get("freedom_ddlc_roles")
        if isinstance(roles, list):
            out.update(zip(roles, n.get("widgets_values") or []))
    return out


class FreedomPictureTemplates:
    """STEP 12b: the picture-conversion prompt templates (load / save / save as / rename / delete). Screen only."""

    @classmethod
    def INPUT_TYPES(cls):
        # the name picked in the menu, kept with the workflow (hidden by the panel)
        return {"required": {"template": ("STRING", {"default": "", "multiline": False})}}

    RETURN_TYPES = ()
    FUNCTION = "run"
    CATEGORY = "Freedom"

    def run(self, template=""):
        return ()


class FreedomBlankFaceLines:
    """Whitens the face's inside in the outline picture (face_blank.py), so the photo's face is not held to the
    drawing's eye and mouth lines while the hair, head, hands and pose stay traced."""

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"drawing": ("IMAGE",), "lines": ("IMAGE",),
                             "keep_edge": ("INT", {"default": 8, "min": 0, "max": 64,
                                                   "tooltip": "pixels of the face's own outline that stay traced"})}}

    RETURN_TYPES = ("IMAGE", "MASK")
    RETURN_NAMES = ("lines", "face_mask")
    FUNCTION = "run"
    CATEGORY = "Freedom"

    def run(self, drawing, lines, keep_edge=8):
        import numpy as np
        import torch
        from .face_blank import blank_face
        outs, masks = [], []
        for i in range(lines.shape[0]):
            d = drawing[min(i, drawing.shape[0] - 1)].cpu().numpy()[..., :3]
            out, m = blank_face(d, lines[i].cpu().numpy()[..., :3], keep_edge)
            outs.append(torch.from_numpy(out.astype(np.float32)))
            masks.append(torch.from_numpy(m.astype(np.float32)))
            log.info("[Freedom] picture conversion: face blanked in the outline picture (%d pixels)", int(m.sum()))
        return (torch.stack(outs), torch.stack(masks))


class FreedomOutlineFromMask:
    """The figure's outer outline only (hair included), as a black line on white, from a mask of the figure (e.g.
    RemoveBackground's). Given as picture 2 it holds the silhouette - hair shape, head, arms, pose - without the
    drawing's inner lines (face, clothes), which made the photo look drawn or doll-like (test options f, m, n, p, q)."""

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"mask": ("MASK",),
                             "thickness": ("INT", {"default": 4, "min": 1, "max": 32})}}

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("outline",)
    FUNCTION = "run"
    CATEGORY = "Freedom"

    def run(self, mask, thickness=4):
        import numpy as np
        import torch
        from scipy import ndimage
        outs = []
        for i in range(mask.shape[0]):
            m = mask[i].cpu().numpy() > 0.5
            # which side is the figure: the background is the side that covers the picture's border (so a
            # foreground mask, as RemoveBackground gives, and a background mask both work)
            border = np.concatenate([m[0], m[-1], m[:, 0], m[:, -1]])
            fig = ~m if border.mean() > 0.5 else m
            fig = ndimage.binary_fill_holes(fig)
            edge = fig & ~ndimage.binary_erosion(fig, iterations=int(thickness))
            img = np.ones(fig.shape + (3,), np.float32)
            img[edge] = 0.0
            outs.append(torch.from_numpy(img))
        return (torch.stack(outs),)


SEG_DIR = os.path.join(folder_paths.models_dir, "segformer_clothes")
_SEG_CACHE = {}


def _seg_models():
    try:
        return sorted(d for d in os.listdir(SEG_DIR) if os.path.isfile(os.path.join(SEG_DIR, d, "config.json")))
    except OSError:
        return []


def _segment(image_hwc, model):
    """the clothing model's label for every pixel of one picture (H x W numpy array of label ids)"""
    import numpy as np
    import torch
    from PIL import Image
    from transformers import SegformerImageProcessor, AutoModelForSemanticSegmentation
    path = os.path.join(SEG_DIR, model)
    if path not in _SEG_CACHE:
        _SEG_CACHE[path] = (SegformerImageProcessor.from_pretrained(path),
                            AutoModelForSemanticSegmentation.from_pretrained(path).eval())
    proc, net = _SEG_CACHE[path]
    im = Image.fromarray((image_hwc.cpu().numpy() * 255).clip(0, 255).astype("uint8"))
    with torch.no_grad():
        lg = net(**proc(images=im, return_tensors="pt")).logits
    return torch.nn.functional.interpolate(lg, size=im.size[::-1], mode="bilinear",
                                           align_corners=False).argmax(1)[0].numpy()


class FreedomClothesMask:
    """The stencil box, now with no stencil (Fashion Nude Rulebook rule C1; user, 2026-12-02 and 2026-12-03, Q253 = 2
    and Q254 = 3: "Lets remove the stencil everything, the group 12 templates, the copy to/from test, this 10 test").
    Every job generates the whole picture: both masks are the whole picture, and canvas_to_repaint is an empty
    canvas of the picture's size, as ComfyUI's own Qwen-Image 2.1 box gives for an edit (comfy_extras/nodes_qwen.py:
    "Empty latent on the first reference image's size"). In the story scenes' job ComfyUI's own Set Latent Noise
    Mask and Image Composite Masked boxes get the whole-picture mask from it, so the whole scene is generated and
    taken. Its settings stay so that saved workflows open; the whole picture is generated whatever they are set to."""

    @classmethod
    def INPUT_TYPES(cls):
        same = {"tooltip": "The whole picture is generated whatever this is set to; the setting stays so that saved "
                           "workflows open."}
        return {"required": {"image": ("IMAGE",),
                             "model": (_seg_models(),),
                             "grow": ("INT", {"default": 16, "min": 0, "max": 128, **same}),
                             "legs_too": ("BOOLEAN", {"default": True, **same}),
                             "keep_hands_face_hair": ("BOOLEAN", {"default": True, **same}),
                             "also_repaint": ("STRING", {"default": "", **same})},
                "optional": {"keep": ("MASK", dict(same)),
                             "skin_guard": ("BOOLEAN", {"default": False, **same}),
                             "top_strength": ("FLOAT", {"default": 1.0, "min": 0.5, "max": 1.0, "step": 0.01, **same}),
                             "lower_grow_on_cut_out": ("INT", {"default": 0, "min": 0, "max": 256, **same}),
                             "editor_square": ("INT", {"default": 16, "min": 1, "max": 64, **same}),
                             "cut_out": ("BOOLEAN", {"forceInput": True, **same}),
                             "vae": ("VAE", {"tooltip": "the editor's VAE, to get canvas_to_repaint: an empty canvas "
                                             "of the picture's size"})}}

    RETURN_TYPES = ("MASK", "MASK", "LATENT")
    RETURN_NAMES = ("clothes_mask", "sampler_mask", "canvas_to_repaint")
    FUNCTION = "run"
    CATEGORY = "Freedom"

    def run(self, image, model, grow=16, legs_too=True, keep_hands_face_hair=True, also_repaint="", keep=None,
            skin_guard=False, top_strength=1.0, lower_grow_on_cut_out=0, editor_square=16, cut_out=False, vae=None):
        import torch
        whole = torch.ones(image.shape[:3], dtype=torch.float32)          # one mask a picture: every pixel
        canvas = None
        if vae is not None:
            import nodes
            canvas = {"samples": torch.zeros_like(nodes.VAEEncode().encode(vae, image)[0]["samples"])}
        return (whole, whole, canvas)


class FreedomFaceCrop:
    """Cuts her face out of the photo, and the same place out of the drawing, enlarged, for the expression stage
    (story scenes, 2026-11-16: stage 1 kept the pose but opened eyes that are closed in the drawing). Works like a face
    detailer: the face is found by the clothing model (label Face), the square around it is `context` times the face's
    size, and both crops are scaled so their longer side is `size` pixels. The mask is the face, grown by `grow`
    pixels (in the crop), hair left out. Gives the crop's place in the photo for the paste-back box."""

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"photo": ("IMAGE",), "drawing": ("IMAGE",), "model": (_seg_models(),),
                             "context": ("FLOAT", {"default": 2.2, "min": 1.0, "max": 6.0, "step": 0.1}),
                             "size": ("INT", {"default": 1024, "min": 256, "max": 2048, "step": 16}),
                             "grow": ("INT", {"default": 12, "min": 0, "max": 128}),
                             "blank_style": (["skin around the face", "her face blurred"], {
                                 "default": "skin around the face",
                                 "tooltip": "how photo_face_blank hides her face: filled with the skin color around it "
                                            "(the expression stage), or her own face blurred until no eyes or mouth "
                                            "are left - keeps her skin tone and light (a drawing with a blank face)"})},
                "optional": {"add_mask": ("MASK", {"tooltip": "white = also repaint here with her face (e.g. an ear "
                                                              "that the drawing shows and the photo hid under hair)"}),
                             "find": (["her face", "only the add_mask area"], {
                                 "default": "her face",
                                 "tooltip": "what is cut out and repainted: her face (plus add_mask), or only the "
                                            "add_mask area (a small part such as an ear, on its own)"})}}

    RETURN_TYPES = ("IMAGE", "IMAGE", "MASK", "FREEDOM_CROP", "IMAGE")
    RETURN_NAMES = ("photo_face", "drawing_face", "face_mask", "crop", "photo_face_blank")
    FUNCTION = "run"
    CATEGORY = "Freedom"

    def run(self, photo, drawing, model, context=2.2, size=1024, grow=12, blank_style="skin around the face",
            add_mask=None, find="her face"):
        import numpy as np
        import torch
        import torch.nn.functional as F
        from scipy import ndimage
        if find == "only the add_mask area":
            if add_mask is None:
                raise ValueError("FreedomFaceCrop: 'only the add_mask area' needs an add_mask")
            face = np.zeros(photo.shape[1:3], bool)
        else:
            seg = _segment(photo[0], model)
            face = seg == 11
            lab, n = ndimage.label(face)
            if n == 0:
                raise ValueError("FreedomFaceCrop: the clothing model found no face in the photo")
            face = lab == (1 + int(np.argmax(ndimage.sum(face, lab, range(1, n + 1)))))   # the biggest face
        if add_mask is not None:
            face = face | (F.interpolate(add_mask[:1][None].float(), size=face.shape, mode="nearest")[0, 0]
                           .cpu().numpy() > 0.5)
        ys, xs = np.nonzero(face)
        H, W = face.shape
        cy, cx = (ys.min() + ys.max()) / 2, (xs.min() + xs.max()) / 2
        side = int(max(ys.max() - ys.min(), xs.max() - xs.min()) * context)
        side = min(side, H, W)
        y0 = int(min(max(cy - side / 2, 0), H - side))
        x0 = int(min(max(cx - side / 2, 0), W - side))
        def cut(img):
            c = img[:, y0:y0 + side, x0:x0 + side, :].permute(0, 3, 1, 2)
            return F.interpolate(c, size=(size, size), mode="bicubic", align_corners=False).clamp(0, 1).permute(0, 2, 3, 1)
        if drawing.shape[1:3] != photo.shape[1:3]:
            drawing = F.interpolate(drawing.permute(0, 3, 1, 2), size=(H, W), mode="bicubic",
                                    align_corners=False).clamp(0, 1).permute(0, 2, 3, 1)
        m = torch.from_numpy(face[y0:y0 + side, x0:x0 + side].astype(np.float32))[None, None]
        m = F.interpolate(m, size=(size, size), mode="nearest")[0, 0].numpy() > 0.5
        if grow:
            m = ndimage.binary_dilation(m, iterations=int(grow))
        pf = cut(photo)
        # the same crop with her face blanked (the skin color around it, softly blurred): as the editor's picture 1 it
        # keeps her head, hair and light but shows no eyes or mouth, so the expression comes from the drawing and the
        # words, not from stage 1's face (which opened eyes that are shut in the drawing, 2026-11-16)
        blank = pf[0].cpu().numpy().copy()
        if blank_style == "her face blurred":
            # a blur of her face's own pixels only (hair and background left out of the average), strong enough
            # that no eyes, brows or mouth are left: smooth skin with its light and shading
            sig = max(8.0, size / 12.0)
            mf = m.astype(np.float32)
            num = np.stack([ndimage.gaussian_filter(blank[..., c] * mf, sig) for c in range(3)], -1)
            den = ndimage.gaussian_filter(mf, sig)[..., None]
            smooth = num / np.maximum(den, 1e-4)
            blank[m] = smooth[m]
            return (pf, cut(drawing), torch.from_numpy(m.astype(np.float32))[None],
                    {"x": x0, "y": y0, "side": side, "H": H, "W": W}, torch.from_numpy(blank)[None].float())
        ring = ndimage.binary_dilation(m, iterations=8) & ~m
        fill = blank[ring].mean(0) if ring.any() else blank.reshape(-1, 3).mean(0)
        blank[m] = fill
        soft = np.stack([ndimage.gaussian_filter(blank[..., c], 6) for c in range(3)], -1)
        blank[m] = soft[m]
        return (pf, cut(drawing), torch.from_numpy(m.astype(np.float32))[None],
                {"x": x0, "y": y0, "side": side, "H": H, "W": W}, torch.from_numpy(blank)[None].float())


class FreedomFacePaste:
    """Puts the repainted face back into the photo at the place FreedomFaceCrop cut it from, through the face mask
    with a soft edge (`feather` pixels in the crop), so nothing outside her face changes."""

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"photo": ("IMAGE",), "new_face": ("IMAGE",), "face_mask": ("MASK",),
                             "crop": ("FREEDOM_CROP",),
                             "feather": ("INT", {"default": 12, "min": 0, "max": 128})}}

    RETURN_TYPES = ("IMAGE",)
    FUNCTION = "run"
    CATEGORY = "Freedom"

    def run(self, photo, new_face, face_mask, crop, feather=12):
        import torch
        import torch.nn.functional as F
        from scipy import ndimage
        s, x0, y0 = crop["side"], crop["x"], crop["y"]
        m = face_mask[0].cpu().numpy()
        if feather:
            m = ndimage.gaussian_filter(m, sigma=feather / 2.0)
        m = torch.from_numpy(m)[None, None].float()
        nf = F.interpolate(new_face.permute(0, 3, 1, 2), size=(s, s), mode="bicubic", align_corners=False).clamp(0, 1)
        m = F.interpolate(m, size=(s, s), mode="bilinear", align_corners=False).clamp(0, 1)
        out = photo.clone()
        region = out[:, y0:y0 + s, x0:x0 + s, :].permute(0, 3, 1, 2)
        region = region * (1 - m) + nf[:1].to(region) * m
        out[:, y0:y0 + s, x0:x0 + s, :] = region.permute(0, 2, 3, 1)
        return (out,)


class FreedomHairShrink:
    """The last stage (user, 2026-11-17): makes her hair smaller around her head, everything else stays.
    The photos had the drawing's big cartoon hair on a real-sized head, so it looked like a wig. Her face never moves;
    hair past the edge of her face is pulled in toward it (scale 0.92 = 92 % as far out as before); head_scale makes the whole head a little smaller too, clips and ribbons
    move with it. The places the smaller hair uncovers come out as fill_mask, for the editor to paint what is behind
    her hair. Code: hair_scale.py (how it works, in plain words, at its top)."""

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"image": ("IMAGE",), "model": (_seg_models(),),
                             "scale": ("FLOAT", {"default": 0.92, "min": 0.3, "max": 1.0, "step": 0.01,
                                                 "tooltip": "how far her hair reaches past her face, after / before "
                                                            "(1.0 = no change; smaller = less hair)"}),
                             "head_scale": ("FLOAT", {"default": 0.95, "min": 0.5, "max": 1.0, "step": 0.01,
                                                      "tooltip": "her whole head (face, neck, hair) after / before, "
                                                                 "held at her collar; expression unchanged. Real "
                                                                 "women: shoulders 3.37 x the face width (ANSUR II)"}),
                             "grow": ("INT", {"default": 4, "min": 0, "max": 32,
                                              "tooltip": "the fill area is grown by this many pixels, so the editor "
                                                         "blends its edge"})},
                "optional": {"see_through": ("MASK", {"tooltip": "a cut-out photo's see-through places (Load "
                                                                  "Image's MASK: white = see-through). Leave empty "
                                                                  "for a story scene (a whole picture)"}),
                             "keep": ("MASK", {"tooltip": "white = never moved and never covered (another person)"})}}

    RETURN_TYPES = ("IMAGE", "IMAGE", "MASK", "MASK")
    RETURN_NAMES = ("photo", "for_editor", "fill_mask", "see_through")
    FUNCTION = "run"
    CATEGORY = "Freedom"

    def run(self, image, model, scale=0.92, head_scale=0.95, grow=4, see_through=None, keep=None):
        import numpy as np
        import torch
        import torch.nn.functional as F
        from . import hair_scale
        def fit(m, i, shape):
            return F.interpolate(m[min(i, m.shape[0] - 1)][None, None].float(), size=shape,
                                 mode="bilinear", align_corners=False)[0, 0].cpu().numpy()
        P, E, M, T = [], [], [], []
        for i in range(image.shape[0]):
            rgb = image[i, :, :, :3].cpu().numpy()
            H, W = rgb.shape[:2]
            alpha = None if see_through is None else 1.0 - fit(see_through, i, (H, W))
            # the clothing model reads the cut-out photo on white (as it was measured, 2026-11-17)
            look = rgb if alpha is None else rgb * alpha[..., None] + (1 - alpha[..., None])
            seg = _segment(torch.from_numpy(look.astype(np.float32)), model)
            kp = None if keep is None else fit(keep, i, (H, W)) > 0.5
            r = hair_scale.shrink(rgb, seg, float(scale), alpha, kp, int(grow), float(head_scale))
            P.append(torch.from_numpy(r["photo"]))
            E.append(torch.from_numpy(r["editor"]))
            M.append(torch.from_numpy(r["fill"].astype(np.float32)))
            T.append(torch.from_numpy(1.0 - r["alpha"]))
        return (torch.stack(P), torch.stack(E), torch.stack(M), torch.stack(T))


class FreedomColorMatch:
    """Gives the drawing's colors the photo's skin tone, inside the mask (mouth stage, 2026-11-17). The editor keeps
    the drawn mouth's SHAPE when it starts from the drawing; without this the cartoon's pale skin stayed as a patch.
    How: in Lab color (lightness + two color axes), the drawing's pixels inside the mask get the average and spread of
    the photo's skin in a ring just outside the mask - like re-tinting a sketch so its paper matches the photo."""

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"drawing": ("IMAGE",), "photo": ("IMAGE",), "mask": ("MASK",),
                             "ring": ("INT", {"default": 24, "min": 4, "max": 128,
                                              "tooltip": "how wide the band of photo skin around the mask is"})}}

    RETURN_TYPES = ("IMAGE", "MASK", "IMAGE", "MASK")
    RETURN_NAMES = ("image", "drawn_mouth", "photo_no_lips", "paint_area")
    FUNCTION = "run"
    CATEGORY = "Freedom"

    def run(self, drawing, photo, mask, ring=24):
        import numpy as np
        import cv2
        import torch
        from scipy import ndimage
        d = (drawing[0].cpu().numpy() * 255).clip(0, 255).astype(np.uint8)
        p = (photo[0].cpu().numpy() * 255).clip(0, 255).astype(np.uint8)
        m = mask[0].cpu().numpy() > 0.5
        band = ndimage.binary_dilation(m, iterations=int(ring)) & ~ndimage.binary_dilation(m, iterations=4)
        dl = cv2.cvtColor(d, cv2.COLOR_RGB2LAB).astype(np.float32)
        pl = cv2.cvtColor(p, cv2.COLOR_RGB2LAB).astype(np.float32)
        out = dl.copy()
        for c in range(3):
            src = dl[..., c][m]
            ref = pl[..., c][band] if band.any() else pl[..., c].ravel()
            # the drawing's skin (its most common value) goes to the photo's skin; the spread is matched so the
            # mouth's dark lines, lips and teeth keep their contrast
            s_med, r_med = np.median(src), np.median(ref)
            s_sd, r_sd = src.std() + 1e-3, ref.std() + 1e-3
            out[..., c] = (dl[..., c] - s_med) * min(r_sd / s_sd, 1.5) + r_med
        rgb = cv2.cvtColor(out.clip(0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB)
        # drawn_mouth: only what is drawn on the skin near the middle of the mask (lips, teeth, the mouth line), with a
        # soft margin - so only the mouth comes from the drawing and the skin around it stays the real photo skin.
        # Marks far from the middle (blush lines on the cheeks) are left out.
        skin = np.median(dl[m], axis=0)
        diff = np.sqrt(((dl - skin) ** 2).sum(-1))
        marks = ndimage.binary_closing(m & (diff > 18), iterations=2)
        lab, n = ndimage.label(marks)
        ys, xs = np.nonzero(m)
        cy, cx = ys.mean(), xs.mean()
        hy, hx = (ys.max() - ys.min()) / 4, (xs.max() - xs.min()) / 4
        keep = np.zeros_like(m)
        for k in range(1, n + 1):
            yy, xx = np.nonzero(lab == k)
            # mouth lines are red-brown, teeth white; Yuri's navy/purple hair strand beside her mouth is blue-ish (Lab b
            # below 124 in OpenCV's 0-255 scale) and is left out (it smeared dark into the photo, 2026-11-17)
            bluish = dl[..., 2][lab == k].mean() < 124 and dl[..., 0][lab == k].mean() < 200
            if yy.size >= 12 and abs(yy.mean() - cy) < hy and abs(xx.mean() - cx) < hx and not bluish:
                keep |= lab == k
        # no drawn mouth near the middle (the drawing does not line up there, Yuri relaxed worried): nothing is pasted
        # and the words alone give the mouth - pasting the whole oval put a big pink patch on her face (2026-11-17)
        # the drawn tongue (pink, filling the bottom of an open drawn mouth down to its outline) came out as a tongue
        # sticking out over her lower lip, whatever the words; it goes in as the dark inside of a mouth instead and the
        # editor puts a real tongue low inside (2026-11-17)
        tongue = keep & (dl[..., 0] > 120) & (dl[..., 1] > 150) & (dl[..., 0] < 235)
        # only a big drawn tongue (an open mouth); a small open mouth darkened came out as a dark red blob (Yuri)
        if tongue.sum() > 0.15 * max(keep.sum(), 1) and tongue.sum() > 0.03 * m.sum():
            rgb[ndimage.binary_dilation(tongue, iterations=2) & keep] = (110, 45, 52)

        grow = max(4, int(0.035 * max(m.shape)))
        soft = ndimage.binary_dilation(keep, iterations=grow).astype(np.float32)
        soft = cv2.GaussianBlur(soft, (0, 0), grow / 2) * m
        # photo_no_lips: the photo with its own lips filled in with the skin around them, so the old mouth shape
        # cannot win over the drawn one (the lips = the reddest wide patch near the middle of the mask)
        pa = pl[..., 1]
        # measured on skin only: Yuri's purple hair in the band pulled the "normal" redness down and her whole lower
        # face counted as lips (relaxed worried, 2026-11-17)
        band_skin = band & (pl[..., 2] >= 124) & (pl[..., 0] > 0.5 * np.median(pl[..., 0][band]))
        if band_skin.sum() < 50:
            band_skin = band
        a_med, a_sd = np.median(pa[band_skin]), pa[band_skin].std() + 1e-3
        red = ndimage.binary_opening(m & (pa > a_med + max(6.0, 1.5 * a_sd)), iterations=1)
        lab2, n2 = ndimage.label(red)
        lips = np.zeros_like(m)
        for k in range(1, n2 + 1):
            yy, xx = np.nonzero(lab2 == k)
            if yy.size >= 30 and abs(yy.mean() - cy) < 2 * hy and abs(xx.mean() - cx) < 2 * hx:
                lips |= lab2 == k
        # only the main lips and pieces right next to them: a reddish bit of Yuri's purple hair counted too, and the
        # outline around all of them wiped a big triangle over her hair and jaw (2026-11-17)
        if lips.any():
            lab3, n3 = ndimage.label(lips)
            sz = ndimage.sum(lips, lab3, range(1, n3 + 1))
            main = lab3 == (1 + int(np.argmax(sz)))
            near_main = ndimage.binary_dilation(main, iterations=max(4, int(0.02 * max(m.shape))))
            keep_l = main.copy()
            for k in range(1, n3 + 1):
                part = lab3 == k
                if (part & near_main).any() and pl[..., 2][part].mean() >= 124:
                    keep_l |= part
            lips = keep_l
        # the drawn mouth takes her own lip color from the photo (its darker inside stays darker): re-tinted with the
        # skin's spread, Yuri's coral drawn mouths came out dark maroon (2026-11-17)
        if lips.any() and keep.any():
            ml = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB).astype(np.float32)
            mouth_px = keep & (ml[..., 0] > 60)
            if mouth_px.sum() > 20:
                shift = np.median(pl[lips], axis=0) - np.median(ml[mouth_px], axis=0)
                ml[keep] += shift
                rgb = cv2.cvtColor(ml.clip(0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB)
        clean = p
        if lips.any():
            # everything inside the lips' outline goes too (the teeth of an open grin are white, not red: they stayed
            # and the editor kept them - Natsuki "happy", 2026-11-17)
            hull = np.zeros(lips.shape, np.uint8)
            yy, xx = np.nonzero(lips)
            cv2.fillConvexPoly(hull, cv2.convexHull(np.stack([xx, yy], 1).astype(np.int32)), 1)
            lips = ndimage.binary_dilation(hull.astype(bool) | lips, iterations=grow)
            # the fill borrows color from around the lips; dark hair next to them (Yuri) is first painted over with
            # the skin color, or it smears into the fill
            src = p.copy()
            skin_rgb = np.median(p[band], axis=0) if band.any() else np.median(p.reshape(-1, 3), axis=0)
            not_skin = (pl[..., 0] < 0.6 * np.median(pl[..., 0][band])) | (pl[..., 2] < 124)
            src[not_skin & ~lips] = skin_rgb.astype(np.uint8)
            clean = cv2.inpaint(src, lips.astype(np.uint8) * 255, grow * 2, cv2.INPAINT_TELEA)
            clean[~lips] = p[~lips]
        # paint_area: only around the old lips and the drawn mouth is repainted (repainting the whole oval shifted the
        # skin tone across it and the oval's edge showed - Natsuki "horrified", 2026-11-17)
        area = ndimage.binary_dilation((soft > 0.05) | lips, iterations=grow * 2) & m
        # only skin is repainted: where the oval reaches past her jaw onto hair or the background, the editor's version
        # showed as a patch (Natsuki "relaxed annoyed", "shocked", 2026-11-17)
        skin_med = np.median(pl[band], axis=0) if band.any() else np.median(pl.reshape(-1, 3), axis=0)
        skin_like = np.sqrt(((pl - skin_med) ** 2).sum(-1)) < 28
        skin_like = ndimage.binary_opening(skin_like, iterations=2)
        area &= ndimage.binary_dilation(skin_like, iterations=3) | lips | (soft > 0.05)
        paint = cv2.GaussianBlur(area.astype(np.float32), (0, 0), grow) * m
        return (torch.from_numpy(rgb.astype(np.float32) / 255.0)[None], torch.from_numpy(soft)[None],
                torch.from_numpy(clean.astype(np.float32) / 255.0)[None], torch.from_numpy(paint)[None])


class FreedomFolderCompare:
    """Compare copy from and copy to (user, 2026-12-02): two columns side by side, the copy from folder and the copy to
    folder of Group 13's batch folders box (13c), each with a strip of three thumbnails and a large view; a click on one
    side shows the picture with the same name on the other side. Its Rerun button makes the shown picture again.
    A screen-only box: no inputs or outputs, so a Run never runs it. Its panel is web/folder_compare.js."""

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {}}

    RETURN_TYPES = ()
    FUNCTION = "run"
    CATEGORY = "Freedom"

    def run(self):
        return ()


NODE_CLASS_MAPPINGS = {"FreedomPictureTemplates": FreedomPictureTemplates,
                       "FreedomFolderCompare": FreedomFolderCompare,
                       "FreedomColorMatch": FreedomColorMatch,
                       "FreedomHairShrink": FreedomHairShrink,
                       "FreedomBlankFaceLines": FreedomBlankFaceLines,
                       "FreedomOutlineFromMask": FreedomOutlineFromMask,
                       "FreedomClothesMask": FreedomClothesMask,
                       "FreedomFaceCrop": FreedomFaceCrop,
                       "FreedomFacePaste": FreedomFacePaste,
                       "FreedomStep12Job": sansclothes.FreedomStep12Job,
                       "FreedomSpringSource": sansclothes.FreedomSpringSource,
                       "FreedomSpringSave": sansclothes.FreedomSpringSave,
                       "FreedomJawRepair": sansclothes.FreedomJawRepair, **WORD_BOX_CLASSES}
NODE_DISPLAY_NAME_MAPPINGS = {"FreedomPictureTemplates": "Freedom Picture Conversion - prompt templates",
                              "FreedomFolderCompare": "Freedom Picture Conversion - compare copy from and copy to",
                              "FreedomBlankFaceLines": "Freedom Picture Conversion - blank the face in the outline picture",
                              "FreedomOutlineFromMask": "Freedom Picture Conversion - the figure's outer outline",
                              "FreedomClothesMask": "Freedom Picture Conversion - empty canvas of the picture's size (no stencil)",
                              "FreedomFaceCrop": "Freedom Picture Conversion - cut out her face (photo and drawing)",
                              "FreedomFacePaste": "Freedom Picture Conversion - put the new face back",
                              "FreedomColorMatch": "Freedom Picture Conversion - give the drawing the photo's skin tone",
                              "FreedomHairShrink": "Freedom Picture Conversion - make her hair smaller (face stays)",
                              "FreedomStep12Job": "Freedom Picture Conversion - what Run makes in STEP 12",
                              "FreedomSpringSource": "Freedom Picture Conversion - copy-from-to: batch folders",
                              "FreedomSpringSave": "Freedom Picture Conversion - copy-from-to: check and save",
                              "FreedomJawRepair": "Freedom Picture Conversion - jaw check and repair",
                              **{c: "Freedom Picture Conversion - words: " + t for c, t in WORD_BOX_TITLES.items()}}
WEB_DIRECTORY = "./web"
__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS", "WEB_DIRECTORY"]


def _recycle(path):
    """To the Windows Recycle Bin (the same call as the LoRA box's Uninstall, freedom_lora_stack/nodes.py)."""
    import ctypes
    from ctypes import wintypes

    class SHFILEOPSTRUCTW(ctypes.Structure):
        _fields_ = [("hwnd", wintypes.HWND), ("wFunc", ctypes.c_uint), ("pFrom", wintypes.LPCWSTR),
                    ("pTo", wintypes.LPCWSTR), ("fFlags", ctypes.c_ushort), ("fAnyOperationsAborted", wintypes.BOOL),
                    ("hNameMappings", ctypes.c_void_p), ("lpszProgressTitle", wintypes.LPCWSTR)]
    op = SHFILEOPSTRUCTW(None, 3, os.path.abspath(path) + "\0\0", None, 0x40 | 0x10 | 0x4 | 0x400, False, None, None)
    rc = ctypes.windll.shell32.SHFileOperationW(ctypes.byref(op))
    return rc == 0 and not op.fAnyOperationsAborted and not os.path.exists(path)


if _HAS_SERVER:
    try:
        _seed()
    except Exception as e:                                    # noqa: BLE001
        log.warning("[Freedom] picture conversion: starting templates not written (%s)", e)
    routes = PromptServer.instance.routes

    @routes.get("/freedom/pictureconv/templates")
    async def _list(request):
        return web.json_response({"ok": True, "templates": _read_all(), "roles": ROLES, "prefix": PREFIX})

    def _name_of(body):
        name = str(body.get("name") or "").strip()
        if name and not name.startswith(PREFIX):
            name = PREFIX + name
        return name if _safe(name) == name else ""

    @routes.post("/freedom/pictureconv/templates/save")
    async def _save(request):
        """Save = write over the template picked in the menu (it must exist)."""
        body = await request.json()
        name = _name_of(body)
        if not name or not os.path.exists(_path(name)):
            return web.json_response({"ok": False, "error": "pick a saved template in the menu first - or use Save as"})
        old = next((t for t in _read_all() if t["name"] == name), {})
        d = _write(name, body.get("description", old.get("description", "")), body.get("fields"),
                   body.get("job") or old.get("job", ""))
        log.info("[Freedom] picture conversion: template %s saved (written over)", name)
        return web.json_response({"ok": True, "template": d, "templates": _read_all()})

    @routes.post("/freedom/pictureconv/templates/saveas")
    async def _saveas(request):
        """Save as = a new template; a name already used is refused (nothing is written over)."""
        body = await request.json()
        name = _name_of(body)
        if not name or name == PREFIX:
            return web.json_response({"ok": False, "error": "type a name for the new template (letters, numbers, "
                                                            "_ and -; it starts with %s)" % PREFIX})
        if os.path.exists(_path(name)):
            return web.json_response({"ok": False, "error": '"%s" already exists - pick it and press Save to '
                                                            'write over it, or type another name' % name})
        d = _write(name, body.get("description", ""), body.get("fields"), body.get("job"))
        log.info("[Freedom] picture conversion: template %s saved as new", name)
        return web.json_response({"ok": True, "template": d, "templates": _read_all()})

    @routes.post("/freedom/pictureconv/templates/rename")
    async def _rename(request):
        """Rename = the picked template under a new name; its words and description stay. A used name is refused."""
        body = await request.json()
        old, new = _name_of(body), _name_of({"name": body.get("new_name")})
        if not old or not os.path.exists(_path(old)):
            return web.json_response({"ok": False, "error": "pick a saved template in the menu first"})
        if not new or new == PREFIX:
            return web.json_response({"ok": False, "error": "type the new name (letters, numbers, _ and -; it "
                                                            "starts with %s)" % PREFIX})
        if new == old:
            return web.json_response({"ok": False, "error": "that is the name it already has"})
        if os.path.exists(_path(new)):          # also catches a name that differs only in capitals (Windows)
            return web.json_response({"ok": False, "error": '"%s" already exists - type another name' % new})
        t = next((x for x in _read_all() if x["name"] == old), None)
        if t is None:
            return web.json_response({"ok": False, "error": "that template's file could not be read"})
        d = _write(new, t["description"], t["fields"], t["job"])   # the new file first: nothing is lost if it fails
        os.remove(_path(old))
        log.info("[Freedom] picture conversion: template %s renamed to %s", old, new)
        return web.json_response({"ok": True, "template": d, "templates": _read_all()})

    @routes.post("/freedom/spring/start")
    async def _spring_start(request):
        """Run was pressed with STEP 12 on the spring fashion set: forget last Run's refusals and say how many jobs
        to queue (web/spring_run.js queues that many)."""
        b = await request.json()
        try:
            todo = sansclothes.start_run(b.get("source_folder") or sansclothes.FALL, b.get("dest_folder") or sansclothes.SPRING,
                                    bool(b.get("batch_whole_folder", True)), b.get("words"),
                                    b.get("copy_from_photo") or "", bool(b.get("words_only_test")),
                                    bool(b.get("write_over")))
        except Exception as e:                                # noqa: BLE001
            return web.json_response({"ok": False, "error": str(e)})
        return web.json_response({"ok": True, "left": len(todo), "first": todo[:3]})

    @routes.post("/freedom/spring/folders")
    async def _spring_folders(request):
        """The batch folders panel: how many pictures each folder holds and how many are still to make."""
        b = await request.json()
        return web.json_response(dict(sansclothes.folder_facts(b.get("source_folder"), b.get("dest_folder"),
                                                          bool(b.get("batch_whole_folder", True)),
                                                          b.get("copy_from_photo") or ""), ok=True))

    @routes.post("/freedom/spring/browse")
    async def _spring_browse(request):
        """Set Copy From Folder / Set Copy To Folder: a Windows folder window on the ComfyUI PC. Creates nothing."""
        b = await request.json()
        to = b.get("which") == "to"
        photo = b.get("which") == "photo"
        start = str(b.get("folder") or "")
        if photo and os.path.isfile(start):
            start = os.path.dirname(start)
        while start and not os.path.isdir(start):            # a folder not made yet: start in its parent
            parent = os.path.dirname(start.rstrip("\\/"))
            start = parent if parent != start else ""
        title = ("Copy to folder - where the new fashion is saved" if to
                 else "Copy from photo - the one picture to start from" if photo
                 else "Copy from folder - the finished fashion to start from (the whole set, or one woman's folder)")
        code = ("import sys, tkinter as tk\nfrom tkinter import filedialog\n"
                "r = tk.Tk(); r.withdraw(); r.attributes('-topmost', True); r.update()\n"
                + ("print(filedialog.askopenfilename(initialdir=sys.argv[1] or None, title=sys.argv[2], "
                   "filetypes=[('PNG pictures', '*.png')]) or '')\n" if photo else
                   "print(filedialog.askdirectory(initialdir=sys.argv[1] or None, title=sys.argv[2], "
                   "mustexist=sys.argv[3] == '1') or '')\n"))

        def ask():
            import subprocess
            import sys
            try:
                o = subprocess.run([sys.executable, "-c", code, start, title, "0" if to else "1"],
                                   capture_output=True, text=True, timeout=600)
                return o.stdout.strip(), o.stderr.strip()
            except Exception as e:                                # noqa: BLE001
                return "", str(e)
        import asyncio
        log.info("[Freedom spring] browse (%s) opened a window on this PC, starting in %s", b.get("which"), start or "(none)")
        chosen, err = await asyncio.get_event_loop().run_in_executor(None, ask)
        log.info("[Freedom spring] browse (%s) answered: chosen=%r error=%r", b.get("which"), chosen, err)
        if not chosen:
            return web.json_response({"ok": False, "cancelled": not err, "error": err})
        if photo:
            try:
                sansclothes.resolve_photo(chosen)
            except ValueError as e:
                return web.json_response({"ok": False, "error": str(e)})
        return web.json_response({"ok": True, "folder": os.path.abspath(chosen.replace("/", os.sep))})

    @routes.post("/freedom/spring/open")
    async def _spring_open(request):
        """Open Folder: shows the folder in Windows Explorer on the ComfyUI PC. Creates nothing."""
        folder = str((await request.json()).get("folder") or "").strip()
        if not folder:
            return web.json_response({"ok": False, "error": "no folder is picked"})
        if not os.path.isdir(folder):
            return web.json_response({"ok": False, "error": "this folder does not exist yet: %s. It is made when "
                                                            "the first picture is saved into it." % folder})
        try:
            os.startfile(folder)
        except Exception as e:                                    # noqa: BLE001
            return web.json_response({"ok": False, "error": str(e)})
        return web.json_response({"ok": True, "folder": folder})

    @routes.post("/freedom/pictureconv/templates/delete")
    async def _delete(request):
        body = await request.json()
        name = _name_of(body)
        p = _path(name) if name else ""
        if not p or not os.path.exists(p):
            return web.json_response({"ok": False, "error": "that template is not saved"})
        if not _recycle(p):
            return web.json_response({"ok": False, "error": "Windows did not move it to the Recycle Bin"})
        log.info("[Freedom] picture conversion: template %s moved to the Recycle Bin", name)
        return web.json_response({"ok": True, "templates": _read_all()})

    # ---- the compare box (FreedomFolderCompare, web/folder_compare.js) ----
    # Only pictures are listed (user, 2026-12-02: "the viewer should not show non images"), every kind below. HEIC/HEIF
    # (the iPhone's photo kind) is read through the pillow-heif package (Q246 = 1); HEIC, HEIF and TIFF are sent to the
    # page as PNG, because browsers on the PC cannot show them. The test's .her_map.png maps are left out.
    _PIC_KINDS = (".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".tif", ".tiff", ".avif", ".heic", ".heif")
    _TURN_INTO_PNG = (".heic", ".heif", ".tif", ".tiff")
    _THUMBS = {}

    def _is_picture(name):
        n = name.lower()
        return n.endswith(_PIC_KINDS) and not n.endswith(".her_map.png")

    def _open_picture(full):
        """The picture as a Pillow image, turned upright the way the camera saved it."""
        from PIL import Image, ImageOps
        if full.lower().endswith((".heic", ".heif")):
            import pillow_heif
            pillow_heif.register_heif_opener()
        im = Image.open(full)
        return ImageOps.exif_transpose(im)

    def _pictures(folder):
        """Every picture in the folder and the folders inside it, as paths inside the folder with / (the test's
        her_map pictures left out), sorted, with each file's change time."""
        out = []
        for root, dirs, files in os.walk(folder):
            dirs.sort()
            for f in sorted(files):
                if _is_picture(f):
                    full = os.path.join(root, f)
                    rel = os.path.relpath(full, folder).replace(os.sep, "/")
                    try:
                        out.append([rel, os.path.getmtime(full)])
                    except OSError:
                        pass
        return out

    def _inside(folder, rel):
        """The full path of rel inside folder, or None when rel would lead outside it or is not a picture."""
        base = os.path.abspath(folder)
        full = os.path.abspath(os.path.join(base, *str(rel).split("/")))
        ok = full.startswith(base + os.sep) and os.path.isfile(full) and _is_picture(full)
        return full if ok else None

    @routes.post("/freedom/compare/list")
    async def _compare_list(request):
        """The pictures of one folder, for the compare box's strip."""
        folder = str((await request.json()).get("folder") or "").strip()
        if not folder or not os.path.isdir(folder):
            return web.json_response({"ok": False, "error": "this folder does not exist: %s" % (folder or "(none)")})
        import asyncio
        pics = await asyncio.get_event_loop().run_in_executor(None, _pictures, folder)
        return web.json_response({"ok": True, "folder": os.path.abspath(folder), "pictures": pics})

    @routes.post("/freedom/compare/folders")
    async def _compare_folders(request):
        """The compare box's Browse list (works on the phone and the PC alike): the folders inside one folder of the
        ComfyUI PC, its parent, and how many pictures lie directly in it. No folder (or one that does not exist yet):
        the nearest folder above it that exists, else the PC's drives. Creates nothing."""
        folder = str((await request.json()).get("folder") or "").strip()
        while folder and not os.path.isdir(folder):
            parent = os.path.dirname(folder.rstrip("\\/"))
            folder = parent if parent != folder else ""
        if not folder:
            drives = os.listdrives() if hasattr(os, "listdrives") else []
            return web.json_response({"ok": True, "folder": "", "parent": None, "folders": [d for d in drives if os.path.isdir(d)],
                                      "pictures": 0, "drives": True})
        folder = os.path.abspath(folder)
        subs, pics = [], 0
        try:
            with os.scandir(folder) as it:
                for e in it:
                    try:
                        if e.is_dir() and not e.name.startswith(("$", ".")) and e.name != "System Volume Information":
                            subs.append(e.name)
                        elif e.is_file() and _is_picture(e.name):
                            pics += 1
                    except OSError:
                        pass
        except OSError as e:
            return web.json_response({"ok": False, "error": "this folder cannot be read: %s" % e})
        parent = os.path.dirname(folder.rstrip("\\/"))
        parent = "" if (not parent or os.path.abspath(parent) == folder) else parent
        return web.json_response({"ok": True, "folder": folder, "parent": parent,
                                  "folders": sorted(subs, key=str.lower), "pictures": pics, "drives": False})

    @routes.get("/freedom/compare/image")
    async def _compare_image(request):
        """One picture of a folder: the file itself (HEIC, HEIF and TIFF turned into PNG), or with size=N a thumbnail
        at most N pixels on its longer side (kept in memory by the file's change time)."""
        q = request.rel_url.query
        full = _inside(q.get("folder", ""), q.get("rel", ""))
        if not full:
            return web.Response(status=404, text="no such picture in that folder")
        size = int(q.get("size") or 0)
        if not size and not full.lower().endswith(_TURN_INTO_PNG):
            return web.FileResponse(full, headers={"Cache-Control": "no-cache"})
        key = (full, size, os.path.getmtime(full))
        data = _THUMBS.get(key)
        if data is None:
            def make():
                import io
                im = _open_picture(full)
                if size:
                    im.thumbnail((size, size))
                if im.mode not in ("RGB", "RGBA", "L", "LA", "P"):
                    im = im.convert("RGBA" if "A" in im.getbands() else "RGB")
                b = io.BytesIO()
                im.save(b, format="PNG")
                return b.getvalue()
            import asyncio
            try:
                data = await asyncio.get_event_loop().run_in_executor(None, make)
            except Exception as e:                                # noqa: BLE001
                log.warning("[Freedom compare] %s could not be opened: %s", full, e)
                return web.Response(status=415, text="this picture could not be opened: %s" % e)
            if size:                                              # a full-size PNG is too big to keep in memory
                if len(_THUMBS) > 3000:
                    _THUMBS.clear()
                _THUMBS[key] = data
        return web.Response(body=data, content_type="image/png", headers={"Cache-Control": "no-cache"})
