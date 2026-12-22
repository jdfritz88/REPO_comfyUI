# =============================================================================
# FREEDOM SYSTEM - the spring fashion set (STEP 12, STEP 2a = picture_conversion), added 2026-11-23
#
# User, 2026-11-23: "update the third node 2a recipe. I especially want to manually control the detail of spring
# fashion so this needs to be a separate prompt box. I will manually click run to make it start. I want the workflow
# to look at the existing fashion line up and build copies of each image AND ALL SCENES. so fashion, uniform, fashion
# spring should have the same number of images." Question 184 = 1 (2026-11-23) kept each finished photo's own face,
# hair, hands and arms exactly and repainted only her clothes, by a stencil. Since 2026-12-03 (the user, Q253 = 2 and
# Q254 = 3: "Lets remove the stencil everything") there is no stencil: every job generates the whole picture.
#
# How one press of Run makes the whole set: the page's Run (web/spring_run.js) asks /freedom/spring/start how many
# pictures are left and queues that many jobs at once (ComfyUI's own batch count). Each job is the same workflow:
# FreedomSpringSource takes the NEXT copy-from picture that is not yet in the spring folder, the Qwen editor
# generates the whole picture from it and the words (no stencil: Fashion Nude Rulebook rule C1), and FreedomSpringSave
# saves the generated picture under the same name. So every finished picture is saved at once, and a stopped run goes on where it stopped at the
# next Run. (A single job holding all 442 pictures as one ComfyUI list would keep every picture in memory and save
# nothing until the very end - docs.comfy.org/custom-nodes/backend/lists runs each box over the whole list first.)
#
# Nothing of the copy-from picture is kept or laid back on: her see-through outline is the generated picture's own (the
# background finder's). The lessons from the fall and uniform sets are built in: guidance 2.5 with "not grainy"
# don't-want words (grain fix, 2026-11-20) and a grain check on every picture (Fashion Nude Rulebook rule E19; her own
# limit, REPO_ddlc tools/measure_photo_grain.py). A refused picture is not saved; its try goes to
# logs/ddlc_spring/refused/ and it is tried again with a new seed. The save box also refuses a cut-out photo with
# white flecks or with a hand too many (more than two hands in the picture, extra_hand), and a scene with a
# blank white patch where the room should be; it takes loose specks beside her out of a cut-out photo. A bare arm
# where a sleeve was is no fault: the new clothes may have short sleeves or none. A picture refused 3 times is saved
# anyway, so the set is always complete, and it is listed with the reason in logs/ddlc_spring/needs_a_look.txt for a
# person to look at. The page queues some spare jobs for those second tries, so one press of Run usually finishes
# the set.
# Two things the save box repairs in the picture itself, without a second try: in a fashion without clothes it gives
# the body hair between her hips the colour of her head hair (match_body_hair), and in every cut-out photo it fills
# the indents in her jaw line with her own skin (fill_jaw). workflow_tools/ddlc_picture_repair.py does the same
# repairs, and trims that hair (trim_body_hair), on pictures that are already saved.
# Record: logs/session_2026-11-23_full_record.md section 5; logs/ddlc_spring/run.log.
# =============================================================================
import importlib.util
import json
import logging
import os
import sys
import time
import zlib

import numpy as np

log = logging.getLogger("freedom_spring")

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(_HERE))                          # REPO_comfyUI
DDLC = os.path.join(os.path.dirname(REPO), "REPO_ddlc")
FALL = os.path.join(DDLC, "ddlc_assets_fashion_fall")
SPRING = os.path.join(DDLC, "ddlc_assets_fashion_spring")
LOGDIR = os.path.join(REPO, "logs", "ddlc_spring")
TRIED = os.path.join(LOGDIR, "tried_this_run.json")     # pictures already tried since Run was last pressed
REFUSALS = os.path.join(LOGDIR, "refused_tries.json")  # how often each picture's try was refused, per save folder
OUTFITS = os.path.join(LOGDIR, "outfit_reference.json")  # per save folder and woman: her outfit card and its words
CARDS = os.path.join(LOGDIR, "outfit_cards")              # the cards themselves
LOOK = os.path.join(LOGDIR, "needs_a_look.txt")         # pictures a person should look at, one line each with why
MAX_TRIES = 3              # a picture refused this often is saved anyway and listed in needs_a_look.txt
FLECK_PX = 40              # this many pure-white fleck pixels on non-white cloth or hair, still there after they
                           # were painted over (fill_flecks), is a fault
HANDS = os.path.join(REPO, "models", "hand_landmarker", "hand_landmarker.task")   # MediaPipe's hand finder
BLANK_PX = 1000            # a blank white patch this big in a scene, on a 1280 x 720 scene, is the
                           # editor's white background in place of the room (the one faulty scene of 35 measured
                           # 17,555, the 34 others at most 4)
SPECK_PX = 300             # a loose piece of her smaller than this, on a 960 x 960 photo, is taken out (loose_specks)
CARD_SIDE = 640            # the longer side of an outfit card
SEG = os.path.join(REPO, "models", "segformer_clothes", "segformer_b2_clothes")

WOMEN = ("monika", "natsuki", "sayori", "yuri")
MENU_WOMAN = {"m": "monika", "n": "natsuki", "s": "sayori", "y": "yuri"}

# The batch is the default (user, 2026-11-23: "this needs to be a batch project by default ... automatically queue
# each photo in the reference folder ... save it in the spring folder under the exact same name ... a checkbox it's
# already checked"). Checked = every picture of the source folder. Unchecked = a short test: 3 photos of each woman,
# 2 scenes and 1 title picture, to look at an outfit before the long run.
TEST_SCENES = ("natsuki_cg3", "sayori_cg1")       # one with another person's sleeves (a keep mask), one without
TEST_MENU = ("menu_art_s",)

TITLE_LOG = os.path.join(REPO, "logs", "ddlc_title_photos_2026-11-19")            # break_map.npz (the glitch picture)
DRAWINGS = os.path.join(DDLC, "logs", "title_screen_photos", "original_drawings")
BREAK_CODES = "symn"                           # workflow_tools/ddlc_title_break_map.py CODES: the map's picture order


def _save_png(img, dest):
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    tmp = dest + ".part"
    img.save(tmp, format="PNG")
    os.replace(tmp, dest)


def build_ghost(rel, source, dest):
    """A ghost title picture (hard black and white: clothes and hair black, skin white) without the editor: the fall
    ghost has exactly its normal picture's outline, so the spring ghost is the fall ghost with the changed clothes
    area redrawn from the SPRING normal picture - clothes solid black, bare skin plain white, and her new outline.
    Returns what it did, or raises ValueError with what is missing."""
    from PIL import Image
    from . import _segment, _seg_models
    normal = rel.replace("_ghost.png", ".png")
    sp = os.path.join(dest, *normal.split("/"))
    if not os.path.exists(sp):
        raise ValueError("its normal picture %s is not made yet in the copy to folder" % normal)
    import torch
    fall_n = np.asarray(Image.open(os.path.join(source, *normal.split("/"))).convert("RGBA")).astype(int)
    spring_im = Image.open(sp).convert("RGBA")
    spring_n = np.asarray(spring_im).astype(int)
    ghost = np.asarray(Image.open(os.path.join(source, *rel.split("/"))).convert("RGBA")).copy()
    if not (fall_n.shape == spring_n.shape == ghost.shape):
        raise ValueError("the ghost and its normal pictures are not the same size")
    changed = np.abs(fall_n - spring_n).max(-1) > 0
    white = Image.alpha_composite(Image.new("RGBA", spring_im.size, (255, 255, 255, 255)), spring_im).convert("RGB")
    seg = _segment(torch.from_numpy(np.asarray(white).astype(np.float32) / 255.0), _seg_models()[0])
    skin = np.isin(seg, (11, 12, 13, 14, 15))            # face, legs, arms: white in the ghost style
    ghost[changed & ~skin, :3] = 0
    ghost[changed & skin, :3] = 255
    ghost[..., 3] = np.where(changed, spring_n[..., 3], ghost[..., 3])
    _save_png(Image.fromarray(ghost.astype(np.uint8), "RGBA"), os.path.join(dest, *rel.split("/")))
    return "%d pixels redrawn from the spring normal picture (clothes black, skin white)" % int(changed.sum())


def build_break(rel, dest):
    """The glitch title picture, cut from the SPRING normal title pictures the same way the fall one was cut from the
    fall ones (workflow_tools/ddlc_title_photos.py do_break; break_map.npz says for each pixel which woman's picture
    it came from and its shift)."""
    from PIL import Image
    from scipy.ndimage import distance_transform_edt, uniform_filter
    mp_path, draw = os.path.join(TITLE_LOG, "break_map.npz"), os.path.join(DRAWINGS, "menu_art_s_break.png")
    for need in (mp_path, draw):
        if not os.path.exists(need):
            raise ValueError("a file it is built from is missing: %s" % need)
    missing = [c for c in BREAK_CODES if not os.path.exists(os.path.join(dest, "menu", f"menu_art_{c}.png"))]
    if missing:
        raise ValueError("these normal title pictures are not made yet in the copy to folder: %s"
                         % ", ".join(f"menu_art_{c}.png" for c in missing))
    mp = np.load(mp_path)
    who, sx, sy = mp["who"], mp["dx"], mp["dy"]
    brk = np.asarray(Image.open(draw).convert("RGBA")).astype(np.float32)
    vis = brk[..., 3] > 0
    lum = brk[..., :3].mean(-1)
    flat = (uniform_filter(lum ** 2, 7) - uniform_filter(lum, 7) ** 2) < 6.0
    block = vis & (who < 0) & flat
    fill = vis & (who < 0) & ~flat
    _, (iy, ix) = distance_transform_edt(who < 0, return_indices=True)
    who, sx, sy = np.where(fill, who[iy, ix], who), np.where(fill, sx[iy, ix], sx), np.where(fill, sy[iy, ix], sy)
    out = np.zeros_like(brk)
    H, W = who.shape
    yy, xx = np.mgrid[0:H, 0:W]
    for ci, code in enumerate(BREAK_CODES):
        c = Image.new("RGBA", (W, H))
        c.paste(Image.open(os.path.join(dest, "menu", f"menu_art_{code}.png")).convert("RGBA"), (0, 0))
        c = np.asarray(c).astype(np.float32)
        m = vis & (who == ci)
        out[m] = c[np.clip(yy - sy, 0, H - 1)[m], np.clip(xx - sx, 0, W - 1)[m]]
    out[block] = brk[block]
    out[..., 3] = np.minimum(out[..., 3], brk[..., 3])
    _save_png(Image.fromarray(out.clip(0, 255).astype(np.uint8), "RGBA"), os.path.join(dest, *rel.split("/")))
    return "%d pixels cut from the four spring normal title pictures" % int((who >= 0).sum())


def _rel(path, root):
    return os.path.relpath(path, root).replace("\\", "/")


def woman_of(rel):
    """monika/explain__x.png -> monika; scenes/natsuki_cg1.png -> natsuki; menu/menu_art_s_ghost.png -> sayori; a folder
    that does not name her (gui/menu_art_y.png) -> from the file name; "" when it cannot be told."""
    sub, name = rel.split("/", 1)
    if sub in WOMEN:
        return sub
    if sub == "scenes":
        return name.split("_", 1)[0]
    if sub == "menu":
        return MENU_WOMAN.get(name[len("menu_art_"):][:1], "")
    stem = os.path.splitext(name)[0].lower()
    for w in WOMEN:
        if w in stem:
            return w
    for tail, w in (("_m", "monika"), ("_s", "sayori"), ("_n", "natsuki"), ("_y", "yuri")):
        if stem.endswith(tail) or (tail + "_ghost") in stem:
            return w
    return ""


SUBS = WOMEN + ("scenes", "menu")

# How many times wider the picture a check looks at is than a 960 x 960 photo (user, 2026-12-01: the words-only test is
# for Qwen's own 2048 x 2048 picture, so its checks look at that size; Claude's choice, rule A9: every pixel length and
# count in a check is scaled by this, so the check reads her as it was set to on 960 x 960). 1.0 everywhere else.
_PX = 1.0


def _p(n):
    """A pixel length (a ring, a gap, a blur) scaled to the picture a check looks at."""
    return max(1, int(round(n * _PX)))


def _a(n):
    """A pixel count (an area) scaled the same way: lengths scale by _PX, counts by _PX squared."""
    return max(1, int(round(n * _PX * _PX)))


def _s(x):
    """A blur width scaled to the picture a check looks at."""
    return x * _PX


def resolve_photo(photo):
    """One picked photo: (the folder that holds her sub-folders, "natsuki/explain__angry.png"). The photo must lie in a
    folder named monika, natsuki, sayori, yuri, scenes or menu, because the words, the checks and the saved name all
    follow that folder (user, 2026-11-30: "I need to be able to pick a photo or indicate a folder and subfolders")."""
    photo = os.path.abspath(str(photo).strip())
    if not os.path.isfile(photo) or not photo.lower().endswith(".png"):
        raise ValueError("STEP 12 batch folders: the copy from photo does not exist or is not a .png picture: %s. "
                         "Press Set Copy From Photo and pick one." % photo)
    folder = os.path.dirname(photo)
    stem = os.path.splitext(os.path.basename(photo))[0].lower()
    name = os.path.basename(folder).lower()
    if name not in SUBS and woman_of(name + "/" + os.path.basename(photo)) == "":
        raise ValueError("STEP 12 batch folders: the copy from photo must lie in a folder named %s, or its file name "
                         "must say which woman she is (like menu_art_y): %s" % (", ".join(SUBS), photo))
    return os.path.dirname(folder), name + "/" + os.path.basename(photo)


def root_and_subs(source):
    """A copy from folder is either the whole set (the folder that holds monika, natsuki, sayori, yuri, scenes and
    menu: every one of them, with its pictures) or one of those sub-folders picked by itself (only that one)."""
    source = os.path.abspath(str(source))
    if os.path.basename(source).lower() in SUBS and os.path.isdir(source):
        return os.path.dirname(source), (os.path.basename(source).lower(),)
    return source, SUBS


def line_up(source, batch=True, photo=""):
    """The source pictures this run covers, in order: each woman's photos, then the scenes, then the title pictures.
    batch = every picture of the folder; not batch = the short test. With photo (one picked picture) only that one;
    with one sub-folder picked as the source, only that sub-folder's pictures."""
    if str(photo or "").strip():
        root, rel = resolve_photo(photo)
        return [rel]
    source, subs = root_and_subs(source)
    out = []
    for sub in SUBS:
        folder = os.path.join(source, sub)
        if sub not in subs or not os.path.isdir(folder):
            continue
        names = sorted(f for f in os.listdir(folder) if f.lower().endswith(".png"))
        if sub in WOMEN:
            base = [f for f in names if "__" in f]          # base photos have "__" in the name, feeling photos none
            feel = [f for f in names if "__" not in f]
            names = base + feel if batch else (base[:2] + (feel[:1] or base[2:3]))[:3]
        elif not batch:
            want = TEST_SCENES if sub == "scenes" else TEST_MENU
            names = [f for f in names if f[:-4] in want]
        if sub == "menu":       # the ghost and glitch pictures are built from the spring normal ones: those first
            names.sort(key=lambda f: (f.endswith("_break.png"), f.endswith("_ghost.png"), f))
        out += [sub + "/" + f for f in names]
    return out


def _tried():
    try:
        return set(json.load(open(TRIED, encoding="utf-8")))
    except Exception:
        return set()


def _set_tried(names):
    os.makedirs(LOGDIR, exist_ok=True)
    json.dump(sorted(names), open(TRIED, "w", encoding="utf-8"))


def left(source, dest, batch=True, tried=True, photo="", write_over=False):
    """The pictures of this run not yet made. A picture already in the folder to save into is kept and not made
    again, except one picked copy from photo with write_over on (user, 2026-12-02: the copy from photo "needs to give
    me to option to overwrite an existing photo"; the Rerun button of the compare box uses it): that one is made again
    and its new picture is saved over the old one. Each picture is tried once per Run: one that was refused, or whose
    job stopped with an error, is left for the next Run, so a single bad picture can never use up the whole queue."""
    gone = _tried() if tried else set()
    again = bool(write_over and str(photo or "").strip())
    return [r for r in line_up(source, batch, photo)
            if r not in gone and (again or not os.path.exists(os.path.join(dest, *r.split("/"))))]


def real_source(source, photo=""):
    """The folder the pictures are read from: the set's folder (for a picked photo, the folder above its woman's
    folder; for one sub-folder picked as the source, the folder above it)."""
    return resolve_photo(photo)[0] if str(photo or "").strip() else root_and_subs(source)[0]


def check_folders(source, dest, photo=""):
    if str(photo or "").strip():
        source = resolve_photo(photo)[0]
    if not str(source or "").strip() or not os.path.isdir(source):
        raise ValueError("STEP 12 batch folders: the copy from folder does not exist: %s. Press Set Copy From "
                         "Folder and pick the finished fashion to start from." % (source or "(none picked)"))
    if not str(dest or "").strip():
        raise ValueError("STEP 12 batch folders: no copy to folder is picked. Press Set Copy To Folder and pick "
                         "where the new fashion is saved.")
    if os.path.abspath(source) == os.path.abspath(dest):
        raise ValueError("STEP 12 batch folders: the copy to folder is the same as the copy from folder. The new "
                         "pictures would write over the finished ones, so nothing was started.")


def folder_facts(source, dest, batch=True, photo=""):
    """What the batch folders panel shows under each folder: how many pictures, and what is wrong if anything."""
    out = {"from_problem": False, "to_problem": False, "photo_text": "", "photo_problem": False}
    one = str(photo or "").strip()
    if one:
        try:
            resolve_photo(one)
            out["photo_text"] = "One photo is picked: only it is made, from the folder above."
        except ValueError as e:
            out.update(photo_problem=True, photo_text=str(e))
            one = ""
    elif str(source or "").strip() and os.path.isdir(source) and root_and_subs(source)[1] != SUBS:
        out["photo_text"] = "A sub-folder is picked as the copy from folder: only its pictures are made."
    src_ok = bool(str(source or "").strip()) and os.path.isdir(source)
    whole = line_up(source, True) if src_ok else []
    this = line_up(source, batch, one) if src_ok else []
    if not src_ok:
        out.update(from_problem=True, from_text="This folder does not exist. Press Set Copy From Folder.")
    elif not whole:
        out.update(from_problem=True, from_text="No pictures found. The batch looks in the sub-folders %s for .png "
                                                "pictures." % ", ".join(WOMEN + ("scenes", "menu")))
    else:
        out["from_text"] = "%d pictures in this folder and the folders inside it." % len(whole) + (
            " Only the picked photo is made." if one else "" if batch else " The short test uses %d of them." % len(this))
    if not str(dest or "").strip():
        out.update(to_problem=True, to_text="No folder picked. Press Set Copy To Folder.")
    elif src_ok and os.path.abspath(source) == os.path.abspath(dest):
        out.update(to_problem=True, to_text="This is the same folder as the copy from folder. Pick another one, "
                                            "or the finished pictures would be written over.")
    else:
        have = sum(len([f for f in fs if f.lower().endswith(".png")]) for _, _, fs in os.walk(dest)) \
            if os.path.isdir(dest) else 0
        todo = [r for r in this if not os.path.exists(os.path.join(dest, *r.split("/")))]
        out["to_text"] = ("This folder does not exist yet. It is made when the first picture is saved. "
                          if not os.path.isdir(dest) else "%d pictures in this folder. " % have) + (
            "%d still to make at the next Run." % len(todo) if this else "")
    return out


def start_run(source, dest, batch=True, words=None, photo="", words_only=False, write_over=False):
    """Called by the page when Run is pressed: starts a new Run (every picture may be tried again), checks that
    every woman in it has spring clothes written, and says how many jobs to queue."""
    check_folders(source, dest, photo)
    if words_only:
        # the words-only test writes only into a test folder inside logs. With a copy from photo picked it makes that one
        # photo (user, 2026-12-01: "I chose one photo! So I only wanted one test!"); with none picked it makes the whole
        # copy from folder with the same test settings (user, 2026-12-01: "I want all TEST SETTINGS" for the batch)
        if not is_test(dest):
            raise ValueError("WORDS-ONLY TEST is on, but the copy to folder is not inside the logs folder, so nothing was "
                             "started. Set the copy to folder to logs\\ddlc_nude_redo\\models\\words_only_test. It is %s." % dest)
    _set_tried([])
    todo = left(source, dest, batch, photo=photo, write_over=write_over)
    if words is not None:
        empty = sorted({woman_of(r) for r in todo} - {g for g, t in words.items() if str(t or "").strip()} - {""})
        if empty:
            raise ValueError("Write the new clothes first for: %s. Their text fields in the new fashion word box of STEP 12 "
                             "are empty, so "
                             "nothing was started." % ", ".join(g.capitalize() for g in empty))
    _log(f"RUN pressed: {len(todo)} pictures to make ({'one picked photo' if str(photo or '').strip() else 'the whole folder' if batch else 'the short test'}) from "
         f"{source} into {dest}")
    return todo


def _log(msg):
    os.makedirs(LOGDIR, exist_ok=True)
    line = time.strftime("%Y-%m-%d %H:%M:%S ") + msg
    with open(os.path.join(LOGDIR, "run.log"), "a", encoding="utf-8") as f:
        f.write(line + "\n")
    log.info("[Freedom spring] %s", msg)


# The sizes Qwen-Image 2.1's maker recommends (QwenLM/Qwen-Image-2.1 README, "Supported Aspect Ratios": "natively
# supports 2K resolution"), as width, height at the 2048 level. The user picked one per kind of picture (2026-11-27,
# Q196: "1 for characters, 6 for scenes, 7 for menu"): square for the character photos, 16:9 for the scenes, 9:16 for
# the tall menu pictures; a picture of any other shape takes the size nearest its own.
MAKER_SIZES = {"1:1": (2048, 2048), "4:3": (2400, 1792), "3:4": (1792, 2400), "3:2": (2528, 1696),
               "2:3": (1696, 2528), "16:9": (2752, 1536), "9:16": (1536, 2752)}
# the shape each kind of picture is painted at (user, 2026-11-30/12-01: character photos at the maker's square size,
# 2048 x 2048, the closest to the 960 x 960 photo; Q196: 16:9 scenes, 9:16 menu pictures). A square character photo
# fills the whole of 2048 x 2048: no white is added.
CHARACTER_SHAPE = "1:1"


def work_size(w, h, level=2048, shape=None):
    """The working size for a w x h picture and where the picture sits in it: (ww, hh, pad) with pad = (left, top,
    padded width, padded height) in the picture's own pixels. The maker's size of shape (a MAKER_SIZES key, for the
    character photos CHARACTER_SHAPE), or else of the nearest shape (MAKER_SIZES),
    scaled to level (the square side; 2048 = the maker's own sizes) at multiples of 32. A picture whose shape is not
    exactly that one is padded with white round it (nothing is stretched); FreedomSpringSave cuts the padding off
    again. TextEncodeQwenImage21 with resolution 0 keeps a picture at this size (comfy_extras/nodes_qwen.py), so the
    starting picture, the mask and the editor's own copy line up exactly."""
    sw, sh = MAKER_SIZES[shape] if shape else min(MAKER_SIZES.values(),
                                                    key=lambda s: abs(np.log((s[0] / s[1]) / (w / h))))
    ww = max(32, int(round(sw * level / 2048 / 32)) * 32)
    hh = max(32, int(round(sh * level / 2048 / 32)) * 32)
    if w * hh >= h * ww:                       # wider than the size: white above and below
        pw, ph = w, int(round(w * hh / ww))
    else:                                      # taller: white at the sides
        pw, ph = int(round(h * ww / hh)), h
    return ww, hh, ((pw - w) // 2, (ph - h) // 2, pw, ph)


_SEG = []


def _labels(rgb):
    """The clothing model's part number for every pixel of a PIL RGB picture (the same model and the same use as
    FreedomClothesMask: 2 hair, 4 top, 5 skirt, 6 trousers, 7 dress, 8 belt, 11 face, 12-13 legs, 14-15 arms,
    17 scarf)."""
    import torch
    if not _SEG:
        from transformers import AutoModelForSemanticSegmentation, SegformerImageProcessor
        _SEG.extend([SegformerImageProcessor.from_pretrained(SEG), AutoModelForSemanticSegmentation.from_pretrained(SEG).eval()])
    with torch.no_grad():
        lg = _SEG[1](**_SEG[0](images=rgb, return_tensors="pt")).logits
    return torch.nn.functional.interpolate(lg, size=rgb.size[::-1], mode="bilinear",
                                           align_corners=False).argmax(1)[0].numpy()


def _on_white(im):
    from PIL import Image
    im = im.convert("RGBA")
    return Image.alpha_composite(Image.new("RGBA", im.size, (255, 255, 255, 255)), im).convert("RGB")


def card_entry(dest, woman, words, body=False):
    """Her card's record (outfit_card) for this save folder and these words - card (its path), words and, for a body
    card, groin (groin_look of the photo it was cut from) - or None when she has none yet."""
    try:
        refs = json.load(open(OUTFITS, encoding="utf-8"))
    except Exception:
        refs = {}
    r = refs.get(os.path.abspath(dest) + "|" + woman + ("|body" if body else ""))
    return r if r and r.get("words") == words and os.path.exists(r.get("card", "")) else None


def outfit_card(dest, woman, words, photo=None, body=False):
    """Her outfit card: her spring clothes alone, cut out of the first clean spring photo of her and laid on white,
    with no face, hair, arms, hands or legs in it. Every later picture of her is shown the card as picture 2, so her
    outfit stays the same from picture to picture (words alone gave a knee-length skirt in one picture and a shorter
    one in the next). The card holds clothes only because a whole photo as picture 2 pulled her pose over as well:
    hands on hips appeared in a picture whose arms hang down (test of 2026-11-24). It is small (640 px), so a picture
    takes about 8 seconds longer, not twice as long. With photo given (a PIL picture), the card is made from it when
    she has none for these words. Returns the card's path, or None.

    With body (a fashion without clothes, BELOW_FACE) it is her body card instead: her bare body from her shoulders
    to her thighs - breasts, nipples, pubic hair and vulva - without her face, hair, arms or hands, so her body looks
    the same in every picture (user, 2026-11-27: the groin "was not consistent either", nor were her nipples). Its
    record also keeps how her groin looked (groin_look), which the save box holds every later picture to."""
    from PIL import Image
    r = card_entry(dest, woman, words, body)
    if r:
        return r["card"]
    if photo is None:
        return None
    try:
        refs = json.load(open(OUTFITS, encoding="utf-8"))
    except Exception:
        refs = {}
    key = os.path.abspath(dest) + "|" + woman + ("|body" if body else "")
    rgb = _on_white(photo)
    lab = _labels(rgb)
    pa = np.asarray(photo.convert("RGBA")).astype(np.float32)
    if body:
        chest = _chest(np.asarray(rgb))
        if chest is None:
            return None
        sm, down, across, L, half = chest
        yy, xx = np.mgrid[:lab.shape[0], :lab.shape[1]]
        t = ((xx - sm[0]) * down[0] + (yy - sm[1]) * down[1]) / L
        u = ((xx - sm[0]) * across[0] + (yy - sm[1]) * across[1]) / half
        # cut by the shape of her body, not by the clothing model's parts: on a bare body it calls her chest and belly
        # "face" and parts of her breasts "hair" and "arms" (the first two cards, 2026-11-27, showed only her thighs,
        # then lost her breasts). Her face lies above her shoulders (t > 0.05); her arms are left out along the pose
        # finder's shoulder - elbow - wrist lines; hair only at her sides, where it hangs past her body.
        arm = np.zeros(lab.shape, bool)
        q = max(_people(np.asarray(rgb)), key=lambda q: abs(q[2][0] - q[5][0]))
        for a0, a1 in ((2, 3), (3, 4), (5, 6), (6, 7)):
            p0, p1 = q[a0], q[a1]
            if min(p0[2], p1[2]) < 0.3:
                continue
            seg = p1[:2] - p0[:2]
            k = np.clip(((xx - p0[0]) * seg[0] + (yy - p0[1]) * seg[1]) / max(float(seg @ seg), 1.0), 0, 1)
            arm |= np.hypot(xx - (p0[0] + k * seg[0]), yy - (p0[1] + k * seg[1])) < 0.11 * L
        for wr in (q[4], q[7]):               # her hands: round her wrists, whichever way her fingers point
            if wr[2] >= 0.3:
                arm |= np.hypot(xx - wr[0], yy - wr[1]) < 0.35 * L
        m = ((pa[..., 3] > 128) & ~arm & ~((lab == 2) & (np.abs(u) > 0.8)) & (t > 0.05) & (t < 1.5)
             & (np.abs(u) < 1.6))
    else:
        m = np.isin(lab, (4, 5, 6, 7, 8, 17)) & (pa[..., 3] > 128)
    if m.sum() < 2000:
        return None                                   # hardly any of it in view: a later photo makes the card
    a = np.asarray(rgb).copy()
    a[~m] = 255
    ys, xs = np.nonzero(m)
    card = Image.fromarray(a).crop((max(xs.min() - 8, 0), max(ys.min() - 8, 0), xs.max() + 8, ys.max() + 8))
    f = CARD_SIDE / max(card.size)
    card = card.resize(tuple(max(32, round(v * f / 32) * 32) for v in card.size), Image.LANCZOS)
    os.makedirs(CARDS, exist_ok=True)
    path = os.path.join(CARDS, "%08x_%s%s.png" % (zlib.crc32(os.path.abspath(dest).encode("utf-8")), woman,
                                                 "_body" if body else ""))
    card.save(path)
    refs[key] = {"words": words, "card": path}
    if body:
        refs[key]["groin"] = groin_look(pa[..., :3], pa[..., 3])
    json.dump(refs, open(OUTFITS, "w", encoding="utf-8"), indent=1)
    _log(f"{'BODY' if body else 'OUTFIT'} CARD for {woman}: {path} (every later picture of her is shown it as picture 2)")
    return None


_HAND = []


def _hand_finder():
    """MediaPipe and its hand finder, made once."""
    if not _HAND:
        import mediapipe as mp
        from mediapipe.tasks import python as mpp
        from mediapipe.tasks.python import vision
        _HAND.extend([mp, vision.HandLandmarker.create_from_options(vision.HandLandmarkerOptions(
            base_options=mpp.BaseOptions(model_asset_path=HANDS), num_hands=6, min_hand_detection_confidence=0.5))])
    return _HAND


def extra_hand(new):
    """Says in words when the picture shows a hand too many, or "" when it does not. new is a PIL picture of a cut-out
    photo (one woman). MediaPipe's hand finder counts the hands in it: more than two is a fault (the editor now and
    then generates a second hand beside one of hers; first seen on Monika's waistband, 2026-11-24). Every hand in the
    picture is generated, so the count is all there is to go by.

    Raises an error when the hand finder cannot be used; the caller says so in the log."""
    mp, finder = _hand_finder()
    n = np.asarray(_on_white(new))
    found = finder.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(n))).hand_landmarks
    return "%d hands in the picture" % len(found) if len(found) > 2 else ""


POSE = os.path.join(REPO, "custom_nodes", "comfyui_controlnet_aux", "ckpts", "yzd-v", "DWPose")   # the pose finder
BARE = 0.04                # her belly is bare skin, not cloth, when each colour's share of red+green+blue is this
                           # close to her face's (a shaded face, behind her hands, is darker but has the same shares)
HAIR_DROP = 25             # a pixel this much darker than her belly skin, between her hips, is body hair
ROUGH = 3.0                # ... and this rough: how far its brightness is from the smoothed picture around it (0-255)
_POSE = []
_MAPPER = []


def _mapper():
    """The pose map node's own module, loaded once. The checks call its notice stage, so the job and the checks read
    one answer about what this picture shows (Fashion Nude Rulebook rules C0f-C0j) instead of guessing again."""
    if not _MAPPER:
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "freedom_pose_map_nodes", os.path.join(REPO, "custom_nodes", "freedom_pose_map", "nodes.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _MAPPER.append(mod)
    return _MAPPER[0]


def _people(white):
    """Every person's 18 body points (OpenPose order: 0 nose, 2 right shoulder, 5 left shoulder, 8 right hip, 11 left
    hip; x, y, confidence) in an RGB picture, by the pose finder (DWPose, made once); None when it finds nobody."""
    if not _POSE:
        src = os.path.join(REPO, "custom_nodes", "comfyui_controlnet_aux", "src")
        if src not in sys.path:
            sys.path.append(src)
        from custom_controlnet_aux.dwpose.wholebody import Wholebody
        _POSE.append(Wholebody(os.path.join(POSE, "yolox_l.onnx"), os.path.join(POSE, "dw-ll_ucoco_384.onnx")))
    return _POSE[0](white)


def _face_axis(p):
    """From one face's 106 points: its middle, its eyes' middle, its nose tip, the eye distance and the face height (all
    in pixels). Used to tell which way she is turned. Rows left at zero (a fallback face) are left out."""
    def rows(a, b):
        r = p[a:b]
        r = r[np.abs(r).sum(1) > 0]
        return r
    eyes = np.vstack([rows(33, 43), rows(87, 97)]).mean(0)
    return eyes, p[54], float(np.hypot(*(rows(33, 43).mean(0) - rows(87, 97).mean(0)))), _face_height(p, np.array([1.0, 0.0]))


def _shoes_back(alpha):
    """Both shoes with their pointed ends tapering at the bottom edge = the body is turned away (the mapper's rule)."""
    from scipy import ndimage
    rows = np.nonzero((alpha > 128).any(1))[0]
    if len(rows) < 10:
        return False
    top, bottom = int(rows.min()), int(rows.max())
    band = alpha[int(bottom - 0.05 * (bottom - top)):] > 128
    e = np.diff(np.concatenate([[0], band.any(0).astype(int), [0]]))
    starts, ends = np.nonzero(e == 1)[0], np.nonzero(e == -1)[0] - 1
    if len(starts) != 2:
        return False
    out = []
    for x0, x1 in zip(starts, ends):
        up = band[-max(1, int(0.25 * band.shape[0])):, x0:x1 + 1].any(1).sum()
        out.append(band[-1, x0:x1 + 1].sum() <= 0.6 * max(1, up))
    return all(out)


def _pose_class(rgb8, alpha, q=None):
    """Which way she is posed, the first thing every check needs (Fashion Nude Rulebook rule E10; user, 2026-12-07:
    "The check stage first needs to realize whether the pose is facing forward or something completely different").
    Returns (class, hidden side, confidence) with class one of "front", "three-quarter left", "three-quarter right",
    "side left", "side right", "back", "unclear". She is not turned by her name but by her face: the face finder's own
    points (or the pose finder's face points when it finds no face), the nose tip against her eyes' middle, and how much
    the eye distance shrinks against her face height. No face at all on a figure that shows the back of a head is
    "back". Numbers are Claude's; the bands follow the rulebook's own three-quarter language (E10)."""
    if alpha is None or not np.any(alpha > 128):
        return "unclear", None, 0.0
    try:                                                          # the mapper's own facing rule comes first (C0c)
        import sys
        _mp = os.path.join(REPO, "custom_nodes", "freedom_pose_map")
        if _mp not in sys.path:
            sys.path.insert(0, _mp)
        import nodes as _pm
        if _pm.crotch_point(alpha) is not None:
            _c = _pm.crotch_point(alpha)
            if _shoes_back(alpha):
                return "back", None, 0.8
    except Exception:                                             # noqa: BLE001
        pass
    pts = None
    faces = _faces(rgb8)
    if faces:
        f = max(faces, key=lambda z: (z.bbox[2] - z.bbox[0]) * (z.bbox[3] - z.bbox[1]))
        pts = np.asarray(f.landmark_2e_106, np.float64)
    else:
        pts = _face_points(rgb8)                                  # the pose finder's fallback face
    if pts is None:
        return "back", None, 0.6
    eyes, nose, eye_dist, face_h = _face_axis(pts)
    turned = float(nose[0] - eyes[0]) / max(eye_dist, 1.0)          # + = nose to the picture right
    shrink = eye_dist / max(face_h, 1.0)                            # a front face keeps this wide
    hidden = "picture left" if turned < 0 else "picture right"
    if shrink >= FRONT_FACE:                                        # eyes well apart: the face is nearly square to us
        return ("front" if abs(turned) < TURN_SLIGHT else "three-quarter " + hidden.split()[-1]), \
            (None if abs(turned) < TURN_SLIGHT else hidden), 0.8
    if shrink >= SIDE_FACE:
        return "three-quarter " + hidden.split()[-1], hidden, 0.7
    return "side " + hidden.split()[-1], hidden, 0.6


FRONT_FACE = 0.34          # eye distance over face height at or above this: her face is nearly square to the camera
TURN_SLIGHT = 0.10         # a nose this far from her eyes' middle (in eye distances) and she is turned
SIDE_FACE = 0.16           # ... and below this ratio she is all but side-on


def _hip_frame(q, shape, alpha=None):
    """One person's place round her hips, from the pose finder's points q (_people): (d, su, sv, down, seen) with d her
    hip width in pixels as it would be seen from the front, seen her hip width as it is seen, and for every pixel su
    (along her hip line, in seen hip widths: on a turned body everything across her is narrower alike) and sv (down
    her body, away from her head, in front hip widths), both 0 at the middle between her hips, and down, the way down
    her body as one step in x and y. On a three-quarter body her hips look narrower but her torso is as long; bent
    forward her torso looks shorter but her hips are as wide; so the front hip width is the larger of the two:
    her seen hip width, or HIP_PER_TORSO of her torso length (user, 2026-11-27: "make sure all checkers taken into
    account front facing and three-quarter angles"). None when her hips are not found or lie too close together."""
    rh, lh, nose = q[8], q[11], q[0]
    if min(rh[2], lh[2]) < 0.3 or np.hypot(rh[0] - lh[0], rh[1] - lh[1]) < 20:
        # the pose finder is not sure of her hips: her own outline gives them (the widest line low on her), as the
        # pixel map builds them (user, 2026-12-07: the checks must find their target)
        if alpha is None:
            return None
        from scipy import ndimage
        a = np.asarray(alpha) > 128
        rows = np.nonzero(a.any(1))[0]
        if len(rows) < 10:
            return None
        top, bottom = int(rows.min()), int(rows.max())
        y = int(top + (bottom - top) * 0.68)
        band = a[max(0, y - 3):y + 4].any(0)
        band = ndimage.binary_closing(band, np.ones(9))
        e = np.diff(np.concatenate([[0], band.astype(int), [0]]))
        s, t = np.nonzero(e == 1)[0], np.nonzero(e == -1)[0] - 1
        if not len(s):
            return None
        i = int(np.argmax(t - s))
        rh = np.array([t[i] - 0.22 * (t[i] - s[i]), y, 1.0], np.float32)
        lh = np.array([s[i] + 0.22 * (t[i] - s[i]), y, 1.0], np.float32)
        if not (nose[2] > 0.3):
            nose = np.array([(rh[0] + lh[0]) / 2.0, top, 1.0], np.float32)
    seen = float(np.hypot(rh[0] - lh[0], rh[1] - lh[1]))
    d = seen
    if min(q[2][2], q[5][2]) >= 0.3:
        torso = float(np.hypot((q[2][0] + q[5][0] - rh[0] - lh[0]) / 2, (q[2][1] + q[5][1] - rh[1] - lh[1]) / 2))
        d = max(seen, HIP_PER_TORSO * torso)
    if seen < 20:
        return None
    cx, cy = (rh[0] + lh[0]) / 2, (rh[1] + lh[1]) / 2
    ux, uy = (lh[0] - rh[0]) / d, (lh[1] - rh[1]) / d    # along her hip line
    vx, vy = -uy, ux                                     # down her body: away from her head
    if nose[2] > 0.3 and (nose[0] - cx) * vx + (nose[1] - cy) * vy > 0:
        vx, vy = -vx, -vy
    yy, xx = np.mgrid[:shape[0], :shape[1]]
    return d, ((xx - cx) * ux + (yy - cy) * uy) / seen, ((xx - cx) * vx + (yy - cy) * vy) / d, (vx, vy), seen


def body_hair(rgb, alpha, inside, bare=False):
    """Finds the body hair between the hips of every person in a picture. rgb (h, w, 3) and alpha (h, w) are floats
    0-255; inside (h, w) is True where the picture was repainted, and hair is only looked for there. Returns one
    entry per person who shows such hair, a dict with: head (her head hair colour), skin (her belly skin colour),
    drop (how much darker than her belly skin each pixel is), patch (the hair), thick (its dark middle), wisps (the
    patch with its smoother strands), zone (where hair may be), d (her hip width in pixels) and su, sv (every
    pixel's place along her hip line and down her body, in hip widths, 0 at the middle between her hips) and
    down (the direction down her body, as one step in x and y).

    The pose finder (DWPose, from the comfyui_controlnet_aux add-on) gives every person's hips and nose. Her head
    hair colour is the middle colour of the hair near her head (clothing model, part 2). The patch is the dark area
    between her hips and one hip width below them, and it only counts when the belly just above it is bare skin
    (the colour of her face) and the clothing model sees no skirt or trousers there, so dark cloth is never taken
    for hair. With bare (her whole body painted new, without clothes) that last test is left out: on a bare body the
    clothing model calls her pubic area trousers (Monika, 2026-11-27), and clothes_left looks for cloth.

    Raises an error when the pose finder cannot be used; the caller says so in the log."""
    from scipy import ndimage
    from PIL import Image
    solid = alpha >= 250
    white = np.where(solid[..., None], rgb, 255.0).clip(0, 255).astype(np.uint8)
    people = _people(white)
    if people is None:
        return []
    lab = _labels(Image.fromarray(white))
    lum = lambda c: c @ np.array([0.299, 0.587, 0.114], np.float32)
    yy, xx = np.mgrid[:rgb.shape[0], :rgb.shape[1]]
    found = []
    for p in people:
        nose = p[0]
        if min(p[8][2], p[11][2], nose[2]) < 0.5:
            ys = np.nonzero(solid.any(1))[0]                    # her head is not found: use the top of her outline
            if not len(ys):
                continue
            top = int(ys.min())
            xs = np.nonzero(solid[top:top + max(8, len(ys) // 20)].any(0))[0]
            if not len(xs):
                continue
            nose = np.array([xs.mean(), top + 4, 1.0], np.float32)
        frame = _hip_frame(p, rgb.shape, alpha)
        if frame is None or frame[0] < 30:
            continue
        d, su, sv, (vx, vy), _ = frame
        near_head = np.hypot(xx - nose[0], yy - nose[1]) < 1.6 * d
        hair, face = solid & near_head & (lab == 2), solid & near_head & (lab == 11)
        belly = solid & (np.abs(su) < 0.6) & (sv > -0.35) & (sv < -0.1)
        if hair.sum() < 200 or face.sum() < 200 or belly.sum() < 50:
            continue
        head, skin = np.median(rgb[hair], 0), np.median(rgb[belly], 0)
        fc = np.median(rgb[face], 0)
        if np.abs(skin / skin.sum() - fc / fc.sum()).max() > BARE or abs(lum(skin) - lum(fc)) > 60:
            continue                                         # cloth over her belly: there is no body hair to see
        drop = lum(skin) - lum(rgb)
        # hair is dark AND rough (strands); the shade on the inside of a thigh is dark but smooth, and so is the
        # rim of her thighs beside the gap between her legs, so neither is taken for hair
        zone = ndimage.binary_erosion(solid, iterations=4) & inside & (np.abs(su) < 0.45) & (sv > -0.05) & (sv < 1.0)
        if not zone.any() or (not bare and np.isin(lab[zone], (5, 6)).mean() > 0.2):
            continue                                         # a skirt or trousers there (clothing model)
        l = lum(rgb)
        rough = ndimage.gaussian_filter(np.abs(l - ndimage.gaussian_filter(l, 2)), 3) > ROUGH
        blobs, n = ndimage.label(ndimage.binary_opening(zone & (drop > HAIR_DROP) & rough, iterations=3))
        if not n:
            continue
        sizes = ndimage.sum(np.ones_like(drop), blobs, range(1, n + 1))
        patch = blobs == 1 + int(np.argmax(sizes))
        # smooth spots inside the patch belong to it too
        patch = ndimage.binary_fill_holes(ndimage.binary_closing(patch, iterations=5)) & zone & (drop > HAIR_DROP)
        if sizes.max() < 150 or drop[patch].mean() < 40:
            continue                                         # a soft shadow, not hair
        thick = patch & (drop > 2 * HAIR_DROP) if (patch & (drop > 2 * HAIR_DROP)).any() else patch
        # dark pixels that touch the patch within 15 px are its smoother wisps
        wisps = ndimage.binary_propagation(patch, mask=zone & (drop > HAIR_DROP) &
                                           ndimage.binary_dilation(patch, iterations=15))
        found.append(dict(head=head, skin=skin, drop=drop, patch=patch, thick=thick, wisps=wisps, zone=zone, d=d,
                          su=su, sv=sv, down=(vx, vy)))
    return found


def match_body_hair(rgb, alpha, inside, bare=False):
    """Gives the body hair between her hips (body_hair) the colour of the hair on her head, and returns the new rgb
    and how many pixels were recoloured. Only pixels where inside is True may change. It matters for a fashion
    without clothes: the editor paints that hair brown or red-brown whatever colour her head hair is, and words
    alone do not hold it to pink or purple hair (user, 2026-11-25: it must match her head hair for all four women).
    Each hair pixel keeps its own light and dark, so the strands stay; only the colour changes, and it fades out
    where hair thins into skin."""
    from scipy import ndimage
    out, total = rgb.copy(), 0
    for h in body_hair(rgb, alpha, inside, bare):
        drop, thick = h["drop"], h["thick"]
        near = ndimage.gaussian_filter(ndimage.binary_dilation(h["wisps"], iterations=3).astype(np.float32), 2) * h["zone"]
        # A pixel is part hair, part skin showing through. How dark it is beside her belly skin says how much of
        # it is hair (share: 1 in the thick of the patch, near 0 at its thin edge), and it is moved that much of
        # the way from the patch's old middle colour to her head hair's. So a strand keeps its own light and
        # dark, and the thin edge stays skin (painting every pixel in the hair colour gave the edge a red rim).
        share = ((drop / max(float(np.median(drop[thick])), 1.0)).clip(0, 1) * near.clip(0, 1))[..., None]
        out = (out + share * (h["head"] - np.median(rgb[thick], 0))).clip(0, 255)
        total += int((share[..., 0] > 0.5).sum())
    return out, total


TRIM = 0.53                # a trimmed patch is this tall, in hip widths (the middle of the 32 Monika pictures made
                           # with the word "trimmed", 2026-11-25: 0.47 to 0.556; the 57 made without it: 0.49 to 0.60)
TRIM_MOST = 0.556          # a patch taller than this is not trimmed (the tallest of the trimmed ones, bar one in ten)
TURNED = 0.09              # the middle of the patch lies this far, in hip widths, to one side of the middle between
                           # her hips: her body is turned, the patch is seen from the side and its height says nothing
                           # (Monika: 3 turned pictures measure 0.11 to 0.18, the 86 facing the camera 0 to 0.06)


def trim_needed(h):
    """How tall one person's patch is, in hip widths, when it should be trimmed; 0 when it should be left alone
    (short enough already, or her body is turned). h is one entry of body_hair."""
    w = h["wisps"]
    tall = float(np.ptp(h["sv"][w]))
    return tall if tall > TRIM_MOST and abs(float(h["su"][w].mean())) < TURNED else 0.0


def trim_body_hair(rgb, alpha, inside):
    """Trims the body hair between her hips (body_hair) where it stands taller than a trimmed patch does, and
    returns the new rgb and how many pixels changed. Only pixels where inside is True may change.

    Measured on Monika, a patch painted with the word "trimmed" in the instruction and one painted without it have
    the same width, the same darkness and the same loose strands at the sides. The one difference is the height: a
    trimmed patch ends lower at the top. So a patch taller than TRIM_MOST is made TRIM tall: the hair is pushed
    together toward its lower end, like a picture squeezed from the top, so every strand gets shorter and the top
    edge keeps its own uneven tips (cutting the top off in a line looked like a razor edge). Her skin is not moved:
    the picture is first split into her skin (taken from the bare skin around the patch, so the light and shade
    of her belly carry on) and the hair lying on it, and only the hair is squeezed. Where hair was and is no more,
    the skin gets the fine grain of the skin around it. A turned body is left alone (trim_needed)."""
    from scipy import ndimage
    out, total = rgb.copy(), 0
    for h in body_hair(rgb, alpha, inside):
        d, sv, w = h["d"], h["sv"], h["wisps"]
        tall = trim_needed(h)
        if not tall:
            continue
        low = float(sv[w].max())                             # its lower end stays where it is
        r = max(3, int(round(d * 0.05)))
        cover = ndimage.gaussian_filter((ndimage.binary_dilation(w, iterations=3 * r) & h["zone"])
                                        .astype(np.float32), r / 2.0)     # the patch with its faint strands
        ys, xs = np.nonzero(cover > 0.01)
        m = 6 * r
        sl = (slice(max(ys.min() - m, 0), ys.max() + m), slice(max(xs.min() - m, 0), xs.max() + m))
        # bare skin near the patch: solid, not hair, not darker than skin (the fold beside her thigh is left out)
        bare = (ndimage.binary_erosion(alpha >= 250, iterations=4) & ~ndimage.binary_dilation(w, iterations=4 * r) &
                (np.abs(h["drop"]) < HAIR_DROP))[sl].astype(np.float32)
        if bare.sum() < 200:
            continue
        # her skin under the hair: the bare skin around it, spread inward (exact numbers: far from bare skin
        # the weights get very small, and a floor on them painted that skin black)
        sig, b64 = d * 0.12, bare.astype(np.float64)
        den = np.maximum(ndimage.gaussian_filter(b64, sig), 1e-30)
        skin = np.dstack([ndimage.gaussian_filter(out[sl][..., c] * b64, sig) / den for c in range(3)])
        c = cover[sl]
        hair = (out[sl] - skin) * c[..., None]               # what lies on her skin
        # every pixel takes the hair from further up: tall / TRIM times as far above the lower end
        vx, vy = h["down"]
        move = np.minimum(sv[sl] - low, 0) * (tall / TRIM - 1) * d
        yy, xx = np.mgrid[:c.shape[0], :c.shape[1]].astype(np.float32)
        at = [yy + move * vy, xx + move * vx]
        new_hair = np.dstack([ndimage.map_coordinates(hair[..., k], at, order=1, mode="constant") for k in range(3)])
        gone = np.clip(c - ndimage.map_coordinates(c, at, order=1, mode="constant"), 0, 1)   # hair that is no more
        grain = (out[sl] - np.dstack([ndimage.gaussian_filter(out[sl][..., k], 1.5) for k in range(3)]))[bare > 0]
        rng = np.random.default_rng(int(d * 1000) + int(ys.min()))
        noise = ndimage.gaussian_filter(rng.standard_normal(c.shape), 0.7) * float(grain.std()) * 1.6
        new = out[sl] - hair + new_hair + (noise * gone)[..., None]
        new = np.where((inside & (alpha >= 250))[sl][..., None], new, out[sl]).clip(0, 255)
        total += int((np.abs(new - out[sl]).max(-1) > 2).sum())
        out[sl] = new
    return out, total


# ---- jaw indents in a cut-out photo: the check and the repair (user, 2026-11-25) ----------------------------------
# The line of her jaw should run from her cheek to her chin without dipping inward. In many of the lifelike photos
# it does dip: between cheek and chin the background shows where jaw should be, so her jaw looks dented (measured
# on the copy-from pictures: Sayori's and Monika's photos up to 10 pixels deep on a face about 115 pixels wide, Natsuki's
# less, Yuri's almost none). A new fashion copies her head from the copy from picture, dip and all.
# the face outline in the order its points lie along it, temple - chin - temple (insightface 2d106, points 0-32)
JAW_ORDER = [1, 9, 10, 11, 12, 13, 14, 15, 16, 2, 3, 4, 5, 6, 7, 8, 0, 24, 23, 22, 21, 20, 19, 18, 32, 31, 30, 29, 28,
             27, 26, 25, 17]
JAW_DEEP = 0.02            # an indent counts when it is this deep, as a share of her face width (2.3 px on 115)
JAW_EDGE = 0.05            # the face outline is taken this much wider, as a share of her face width, so the cheek
                           # and chin beside an indent are inside it
JAW_HAND = 0.25            # a gap this near a hand point, as a share of her face width, is left alone
JAW_TURN = 0.18            # her head is turned to the side when her nose lies this much nearer to one edge of her face
                           # than to the other (0 = looking straight at the camera). A turned face shows its jaw
                           # from the side and has no dip to fill: filling one left a ragged edge at her chin
                           # (Monika's photos measure 0 to 0.03, Natsuki's turned ones 0.22 to 0.34)
JAW_REACH = 3.0            # her skin is moved over a band this many times as wide as the indent is deep
JAW_SLIVER = 4             # new skin in an indent stays only where it is part of a piece this many pixels thick
JAW_RAGGED = 12            # a repair that adds more ragged outline pixels than this is not taken (clean: 8 or fewer)
JAW_RIM = 3                # her soft, darker edge is this many pixels wide: paint takes her skin colour from past it
_FACE = []


# How sure the face finder must be, and the size it searches the picture at (user, 2026-12-02: "set the check for
# head/face process's sensativity to see Natsuki's fair skin"). Claude's numbers (rule A9), from 11 of Natsuki's
# words-only test pictures, which Qwen drew as anime drawings: her face scored 0.29 - 0.63 searched at 1024 x 1024
# (0.18 - 0.71 at the maker's 640 x 640, where one face scored 0.04), the false finds beside her 0.10 or less; the
# maker's own line is 0.50 at 640 x 640.
FACE_SURE = 0.15
FACE_SEARCH = 1024


def _faces(rgb8):
    """Every face in an RGB picture, with its 106 points (insightface, made once)."""
    import cv2
    if not _FACE:
        from insightface.app import FaceAnalysis
        fa = FaceAnalysis(name="buffalo_l", root=os.path.join(REPO, "models", "insightface"),
                          allowed_modules=["detection", "landmark_2e_106"], providers=["CPUExecutionProvider"])
        fa.prepare(ctx_id=-1, det_thresh=FACE_SURE, det_size=(FACE_SEARCH, FACE_SEARCH))
        _FACE.append(fa)
    return _FACE[0].get(cv2.cvtColor(rgb8, cv2.COLOR_RGB2BGR))


def _hand_points(rgb8):
    """Every point of every hand in the picture, as an array of x, y (empty when there is no hand)."""
    mp, finder = _hand_finder()
    h, w = rgb8.shape[:2]
    found = finder.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb8))).hand_landmarks
    return np.array([(q.x * w, q.y * h) for hand in found for q in hand], np.float32).reshape(-1, 2)


def jaw_indents(rgba):
    """Finds the indents in the jaw line of every face in a cut-out photo. rgba is H x W x 4, 0-255. Returns a mask
    (True on the see-through pixels that should be jaw), the depth of the deepest indent in pixels (0 = none) and
    a mask of her face skin without her mouth (the only pixels the repair may move).

    How it is found: insightface's 106-point face finder gives her face outline. The solid skin inside that outline
    is her face as cut out (the clothing model says what is skin: with her hair counted in, the space between her
    jaw and a side lock was taken for an indent). A rubber band laid around it (its convex hull) is the jaw line
    without dips, and see-through pixels inside the rubber band are the indents.
    Only her jaw below the corners of her eyes is looked at, and only indents at least JAW_DEEP deep count: thinner
    slivers are the soft edge of the cut-out. A gap beside a hand is left alone, and so is a face turned to the
    side (JAW_TURN). A photo without see-through pixels (a scene) has none.

    Raises an error when the face finder cannot be used; the caller says so in the log."""
    import cv2
    from scipy import ndimage
    solid = rgba[..., 3] >= 128
    found, deepest, movable = np.zeros(solid.shape, bool), 0.0, np.zeros(solid.shape, bool)
    if solid.all():
        return found, deepest, movable
    white = np.where(solid[..., None], rgba[..., :3], 255).clip(0, 255).astype(np.uint8)
    faces = _faces(white)
    if not faces:
        return found, deepest, movable
    from PIL import Image
    skin = _labels(Image.fromarray(white)) == 11           # her face and neck skin (clothing model): not her hair
    hands = _hand_points(white) if faces else np.zeros((0, 2), np.float32)
    for f in faces:
        p = f.landmark_2e_106
        wide = float(np.hypot(*(p[1] - p[17])))
        if wide < 40:
            continue
        nose = p[72:87].mean(0)
        left, right = float(np.hypot(*(nose - p[1]))), float(np.hypot(*(nose - p[17])))
        if abs(left - right) / (left + right) > JAW_TURN:
            continue                                         # her head is turned to the side
        outline = np.zeros(solid.shape, np.uint8)
        cv2.fillPoly(outline, [p[JAW_ORDER].round().astype(np.int32)], 1)
        outline = cv2.dilate(outline, np.ones((3, 3), np.uint8), iterations=max(2, int(wide * JAW_EDGE)))
        # skin only: with her hair counted in, the rubber band reached to a side lock and the space between her
        # jaw and the lock was taken for an indent
        face = (solid & skin & (outline > 0)).astype(np.uint8)
        if face.sum() < 100:
            continue
        mouth = np.zeros(solid.shape, np.uint8)
        cv2.fillConvexPoly(mouth, cv2.convexHull(p[52:72].round().astype(np.int32)), 1)
        mouth = cv2.dilate(mouth, np.ones((3, 3), np.uint8), iterations=max(2, int(wide * 0.04)))
        # her lips by their colour as well: on a turned head the mouth points sit beside her real mouth, and a lip
        # left movable was dragged toward her chin (2026-11-25). Lips are redder than her skin.
        red = rgba[..., 0] - rgba[..., 1]
        lips = (face > 0) & (red > np.median(red[face > 0]) + 20) & (cv2.dilate(mouth, np.ones((3, 3), np.uint8),
                                                                          iterations=int(wide * 0.12)) > 0)
        lips = cv2.dilate(lips.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=max(2, int(wide * 0.03))) > 0
        movable |= (face > 0) & (mouth == 0) & ~lips
        band = np.zeros_like(face)
        cv2.fillConvexPoly(band, cv2.convexHull(cv2.findNonZero(face)), 1)
        gap = (band > 0) & ~solid & (outline > 0)
        gap[:int(min(p[1][1], p[17][1]))] = False            # above her eye corners it is hair, not jaw
        parts, k = ndimage.label(gap)
        depth = ndimage.distance_transform_edt(gap)
        for i in range(1, k + 1):
            d = float(depth[parts == i].max()) * 2           # the widest place of this indent
            ys, xs = np.nonzero(parts == i)
            if len(hands) and np.hypot(hands[:, 0, None] - xs.mean(), hands[:, 1, None] - ys.mean()).min() < JAW_HAND * wide:
                continue                                     # the space between her hand and her jaw
            if d >= JAW_DEEP * wide:
                found |= parts == i
                deepest = max(deepest, d)
    return found, deepest, movable


def fill_jaw(rgba):
    """Repairs the jaw indents of a cut-out photo (jaw_indents) and returns the new rgba (float, 0-255) and how many
    pixels were filled. Her own skin is moved outward into the indent, like dough pushed to the rim of a pan: the
    edge of her jaw goes out to where the jaw line should be, and the skin behind it is stretched a little over a
    band JAW_REACH times as wide as the indent is deep. Only her face skin moves: her hair, her clothes and her mouth
    stay where they are, so the light, the shade at her edge and the soft outline stay her own. Thin slivers of new
    skin are not kept, the move never cuts a hole into her, and a move that came out ragged, left the indent as deep
    or left see-through specks inside her is not taken.

    What the move cannot reach is painted (_paint_jaw): where the tip of a lock of hair or her collar sits at the
    top or bottom of the indent, her skin there cannot move as one piece (Sayori, 2026-11-26: 46 photos left with
    their indent). Painting out the hair over her cheek was tried for this and did not help: the move still could not
    fill the indent, and taking away the hair that hung past her jaw left holes in her side lock.
    First, small see-through specks enclosed by her face skin are painted with her skin (_fill_face_specks): the
    background remover sometimes leaves them in her cheek near her jaw (Sayori, 2026-11-26: fall aware and
    inquisitive, no-clothes weariness), and on a game background they show as the background's colour on her face.
    This is the one jaw check and repair of STEP 12: the new fashion set's save box, the box "Jaw check and repair"
    and workflow_tools/ddlc_picture_repair.py all call it, and jaw_words() says what it did.
    Returns the photo, the pixels filled in the indent, how deep the deepest indent was, how deep it is after, and the
    speck pixels painted. A photo without a see-through background (a scene) has no jaw edge and comes back as it
    was; an indent the repair could not make shallower is left as it was (0 pixels filled)."""
    from scipy import ndimage
    out = np.asarray(rgba, np.float32).copy()
    if out.shape[-1] != 4 or (out[..., 3] >= 254.5).all():
        return out, 0, 0.0, 0.0, 0
    out, specks = _fill_face_specks(out)
    gap, deep, movable = jaw_indents(out)
    if not deep:
        return out, 0, 0.0, 0.0, specks
    solid = out[..., 3] >= 128
    ys, xs = np.nonzero(gap)
    m = int(deep * (JAW_REACH + 1)) + 8
    sl = (slice(max(ys.min() - m, 0), ys.max() + m), slice(max(xs.min() - m, 0), xs.max() + m))
    g, old = gap[sl], solid[sl]
    new = old | g
    depth = ndimage.distance_transform_edt(new)                   # how far inside her new outline a pixel lies
    # how deep the indent is beside each pixel: across the indent at its nearest place, smoothed along her jaw
    across = np.where(g, depth + ndimage.distance_transform_edt(~old) - 1, 0)
    _, (iy, ix) = ndimage.distance_transform_edt(~g, return_indices=True)
    ridge = ndimage.maximum_filter(across, size=int(deep) | 1)    # the full depth, also at the indent's two rims
    local = ndimage.gaussian_filter(ridge[iy, ix].astype(np.float32), max(deep * 0.5, 1.5))
    far = ndimage.distance_transform_edt(~g)                      # no indent near: nothing moves
    local *= np.clip(1.5 - far / np.maximum(local * JAW_REACH, 1), 0, 1)
    reach = np.maximum(local * JAW_REACH, 1e-3)
    move = local * np.clip(1 - depth / reach, 0, 1) ** 2 * new    # 0 deep inside her, the full depth at her edge
    smooth = ndimage.gaussian_filter(depth.astype(np.float32), 2.0)
    gy, gx = np.gradient(smooth)
    norm = np.maximum(np.hypot(gy, gx), 1e-3)                     # the way into her face from each pixel
    yy, xx = np.mgrid[:g.shape[0], :g.shape[1]].astype(np.float32)
    at = [yy + move * gy / norm, xx + move * gx / norm]
    piece = out[sl]
    # under a see-through pixel lies any colour, so her solid colours are spread one step outward before the move
    _, (ny, nx) = ndimage.distance_transform_edt(piece[..., 3] < 250, return_indices=True)
    colours = piece[..., :3][ny, nx]
    moved = np.dstack([ndimage.map_coordinates(colours[..., k], at, order=1, mode="nearest") for k in range(3)] +
                      [ndimage.map_coordinates(piece[..., 3], at, order=1, mode="nearest")])
    # her hair, her clothes and her mouth stay where they are: only her face skin moves, into the indent
    # (closed over small holes: the pixels of her old edge are often not marked as skin, and left behind they
    # showed as a dotted line across her new jaw)
    free = ndimage.binary_closing(g | movable[sl], iterations=3) & new
    # a pixel may only take skin from a place that may move: never her lips, her hair or her clothes
    from_free = ndimage.map_coordinates(free.astype(np.float32), at, order=1, mode="nearest") > 0.99
    touched = (move > 0.05) & free & from_free
    # no slivers: where a lock of hair or a hand lies at her jaw the skin cannot move as one piece, and thin spikes
    # of skin were left standing in the indent (uniform photos of Sayori laughing, 2026-11-26). New skin stays only
    # where it is part of a piece at least JAW_SLIVER pixels thick; a thinner bit is left see-through as it was
    touched &= ~old | (moved[..., 3] >= 128)                      # and the move never cuts a hole into her
    now = np.where(touched, moved[..., 3], piece[..., 3]) >= 128
    thick = ndimage.binary_opening(now, structure=np.ones((3, 3), bool), iterations=JAW_SLIVER // 2) | old
    touched &= ndimage.binary_dilation(thick, iterations=2)
    done = np.where(touched[..., None], moved, piece)
    # a ragged result is not taken: where her hair lies across the indent the moved skin came out in stripes
    # (Sayori exuberant, panicked, inquisitive). Ragged = outline pixels that a 5 x 5 smoothing would flip; clean
    # repairs added at most 8 of them, the striped ones 15 to 21 (14 uniform photos, 2026-11-26)
    near = ndimage.binary_dilation(touched, iterations=4)
    ragged = [int(((ndimage.median_filter(a.astype(np.uint8), size=5) != a) & near).sum())
              for a in (old, done[..., 3] >= 128)]
    # what the move left is painted. The move is kept only when it made the indent shallower and left no new
    # see-through specks inside her; otherwise the indent is painted on the photo as it was (Sayori, 2026-11-26: a
    # move that did not help smeared her cheek, another left specks where a slit had been)
    painted = _paint_jaw(out)
    if ragged[1] - ragged[0] <= JAW_RAGGED:
        moved = out.copy()
        moved[sl] = done
        if jaw_indents(moved)[1] < deep and _specks(moved) <= _specks(out):
            painted = _paint_jaw(moved)
    after = jaw_indents(painted)[1] if np.abs(painted - out).max() > 0 else deep
    if after >= deep:                                             # not shallower: left as it was
        return out, 0, deep, deep, specks
    return painted, int(gap.sum()), deep, after, specks


def jaw_words(px, deep, after, specks=0):
    """What fill_jaw did, in words, for the logs."""
    if not deep:
        words = "no indent in her jaw line"
    elif not px:
        words = "an indent %.0f px deep that the repair could not make shallower (left as it was)" % deep
    else:
        words = "jaw indent %.0f px deep filled with her own skin: %d px (after: %.0f px deep)" % (deep, px, after)
    return words + ("; %d px of see-through specks in her face painted with her skin" % specks if specks else "")


FACE_SPECK_PX = 400        # a see-through spot this big or smaller can be a speck in her face (bigger: a real opening)
FACE_SPECK_SKIN = 0.7      # ... when at least this share of the pixels around it is her face skin (clothing model):
                           # a gap between her hand and her chin, or beside her hair, has less and is left alone
FACE_SPECK_FIRM = 240      # ... and those pixels are solid: their middle see-through value is at least this (0-255).
                           # In the half see-through edge of a real gap it is lower (Monika uniform humble, the gap
                           # between her neck and her hair: 149; real specks in Sayori's cheek: 250 and 251)
                           # The spot must also touch her face outline (the face finder's, taken JAW_EDGE wider): the
                           # clothing model calls bare chest skin "face" too, and gaps where a breast meets her arm
                           # were painted (no-clothes Monika hollow, Natsuki contempt and reserved, 2026-11-26)


def _fill_face_specks(rgba):
    """Paints small see-through specks enclosed by her face skin with her own skin colour, taken past her soft rim
    and gently blurred, and makes them solid with their half see-through rim. Returns the new rgba and the pixels
    painted. Specks elsewhere on her body are only counted and reported (see_through_dots): there a small opening can
    be a real gap, such as between an arm and her body."""
    from PIL import Image
    from scipy import ndimage
    out = np.asarray(rgba, np.float32).copy()
    solid = out[..., 3] >= 128
    parts, k = ndimage.label(~solid)
    if k < 2:                                                     # only the background itself
        return out, 0
    size = ndimage.sum(np.ones(solid.shape), parts, range(1, k + 1))
    small = [i + 1 for i in range(k) if size[i] <= FACE_SPECK_PX]
    if not small:
        return out, 0
    import cv2
    white = np.where(solid[..., None], out[..., :3], 255).clip(0, 255).astype(np.uint8)
    inside = np.zeros(solid.shape, np.uint8)                      # her face outline, slightly wider
    for f in _faces(white):
        p = f.landmark_2e_106
        one = np.zeros(solid.shape, np.uint8)
        cv2.fillPoly(one, [p[JAW_ORDER].round().astype(np.int32)], 1)
        inside |= cv2.dilate(one, np.ones((3, 3), np.uint8),
                             iterations=max(2, int(float(np.hypot(*(p[1] - p[17]))) * JAW_EDGE)))
    small = [i for i in small if (inside[parts == i] > 0).any()]
    if not small:
        return out, 0
    skin = solid & (_labels(Image.fromarray(white)) == 11)
    holes = np.zeros(solid.shape, bool)
    for i in small:
        m = parts == i
        # judged 3 to 5 pixels away: a real speck has a soft half see-through edge of its own
        ring = ndimage.binary_dilation(m, iterations=5) & ~ndimage.binary_dilation(m, iterations=2)
        if (ring & skin).sum() >= FACE_SPECK_SKIN * ring.sum() and np.median(out[..., 3][ring]) >= FACE_SPECK_FIRM:
            holes |= m
    if not holes.any():
        return out, 0
    inward = ndimage.distance_transform_edt(solid)
    _, (ny, nx) = ndimage.distance_transform_edt(~(solid & (inward > 2)), return_indices=True)
    src = out[..., :3][ny, nx]
    soft = np.dstack([ndimage.gaussian_filter(src[..., c], 1.5) for c in range(3)])
    zone = ndimage.binary_dilation(holes, iterations=2) & (out[..., 3] < 250)    # the speck and its half see-through rim
    out[..., :3] = np.where(zone[..., None], soft, out[..., :3])
    out[..., 3] = np.where(zone, 255, out[..., 3])
    return out, int(holes.sum())


def _specks(rgba):
    """How many see-through or half see-through pixels lie more than two pixels inside her outline."""
    from scipy import ndimage
    return int(((rgba[..., 3] < 250) & (ndimage.distance_transform_edt(rgba[..., 3] >= 128) > 2)).sum())


class FreedomJawRepair:
    """STEP 12's jaw check and repair for a cut-out photo, just before it is saved (user, 2026-11-26: "Add this indent
    check and this better nudge/painting repair to the 12node work flow for all templates"). It is the same check and
    repair as in the new fashion set's save box (fill_jaw): a dip in her jaw line is filled with her own skin, moved
    outward first and painted where moving cannot reach. A picture without a see-through background (a scene) has no
    jaw edge to check and passes through unchanged. What it did is written in ComfyUI's log, one line per picture."""

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"images": ("IMAGE", {"tooltip": "the cut-out photo, with its see-through background"})}}

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("images",)
    FUNCTION = "run"
    CATEGORY = "Freedom"

    def run(self, images):
        import torch
        out = []
        for i, im in enumerate(images):
            a = im.cpu().numpy().astype(np.float32) * 255
            if a.shape[-1] != 4 or (a[..., 3] >= 254.5).all():
                log.info("[Freedom jaw] picture %d: no see-through background, so no jaw edge to check", i + 1)
                out.append(im)
                continue
            try:
                fixed, px, deep, after, specks = fill_jaw(a)
            except Exception as e:                                        # noqa: BLE001
                log.warning("[Freedom jaw] picture %d: jaw line NOT checked (the face finder could not be used: %s)",
                            i + 1, e)
                out.append(im)
                continue
            log.info("[Freedom jaw] picture %d: %s", i + 1, jaw_words(px, deep, after, specks))
            if px or specks:
                im = torch.from_numpy(fixed.clip(0, 255).round().astype(np.float32) / 255).to(im.device)
            out.append(im)
        return (torch.stack(out),)


def _paint_jaw(rgba):
    """Paints the jaw indents still left in a cut-out photo with her own skin and returns the new rgba. Each painted
    pixel takes the colour her skin has JAW_RIM pixels inside her old edge, past the soft darker rim, gently blurred.
    Her old rim beside the indent, and the see-through bits of it that now lie inside her, are painted the same
    way: painted next to the rim as it was, a crease showed where her old edge had been (2026-11-25). Her new outer
    edge gets a soft one-pixel fall-off like her own. Her hair and her clothes are never painted over."""
    from PIL import Image
    from scipy import ndimage
    out = np.asarray(rgba, np.float32).copy()
    gap, deep, movable = jaw_indents(out)
    if not deep:
        return out
    solid = out[..., 3] >= 128
    inward = ndimage.distance_transform_edt(solid)
    skin = movable & (inward > JAW_RIM)                               # firm skin, past her soft rim
    _, (ny, nx) = ndimage.distance_transform_edt(~skin, return_indices=True)
    src = out[..., :3][ny, nx]
    white = np.where(solid[..., None], out[..., :3], 255).clip(0, 255).astype(np.uint8)
    keep = np.isin(_labels(Image.fromarray(white)), (2, 4, 5, 6, 7, 8, 17))   # her hair and her clothes
    zone = ndimage.binary_dilation(gap, iterations=JAW_RIM + 2)
    whole = solid | gap
    inner = ndimage.distance_transform_edt(whole) > 1.5                # not on her new outer edge
    rim = zone & solid & ~skin & ~keep & (inward <= JAW_RIM + 1)       # her old edge beside the indent
    seam = zone & inner & (out[..., 3] < 250) & ~keep                  # see-through bits of it, now inside her
    paint = gap | rim | seam
    soft = np.dstack([ndimage.gaussian_filter(src[..., k], 1.5) for k in range(3)])
    out[..., :3] = np.where(paint[..., None], soft, out[..., :3])
    edge = ndimage.gaussian_filter(whole.astype(np.float32), 0.8) * 255
    out[..., 3] = np.where(paint & inner, 255, np.where(paint, np.maximum(edge, out[..., 3]), out[..., 3]))
    return out


def blank_patch(old, new, inside):
    """The size in pixels (as on a 1280 x 720 scene) of the biggest blank white patch in a scene that was not white in
    the copy-from scene: the editor's white background where the room should be (one scene of 35, 2026-11-24). old
    and new are H x W x 3 arrays, inside is the area looked at (the whole scene). White cloth does not count: it has
    folds and shade, and a white skirt and top measured at most 4."""
    from scipy import ndimage
    blank = inside & (new.min(-1) >= 250) & (old.min(-1) < 235)
    parts, k = ndimage.label(blank)
    if not k:
        return 0
    return int(np.bincount(parts.ravel())[1:].max() * (1280 * 720) / (old.shape[0] * old.shape[1]))


def loose_specks(alpha, inside):
    """Takes out loose specks: small solid pieces that hang in the air beside her, left where the editor painted
    over something thin (a hanging ribbon of her bow, 2026-11-24). A piece is a speck when it is not joined to her,
    lies mostly in the clothes area and is smaller than SPECK_PX (on a 960 x 960 photo). Returns the new outline
    and how many pixels were taken out."""
    from scipy import ndimage
    parts, k = ndimage.label(alpha >= 128)
    if k < 2:
        return alpha, 0
    sizes = np.bincount(parts.ravel())
    sizes[0] = 0
    lim = SPECK_PX * alpha.shape[0] * alpha.shape[1] / (960 * 960)
    within = np.bincount(parts.ravel(), weights=inside.ravel().astype(np.float64), minlength=len(sizes))
    drop = [i for i in range(1, len(sizes)) if i != int(sizes.argmax()) and sizes[i] < lim and within[i] > 0.5 * sizes[i]]
    if not drop:
        return alpha, 0
    gone = np.isin(parts, drop)
    # the soft edge of a speck goes with it
    gone = ndimage.binary_dilation(gone, iterations=3) & (parts == 0) & (alpha > 0) & inside | gone
    out = alpha.copy()
    out[gone] = 0
    return out, int(np.isin(parts, drop).sum())


def _counts():
    try:
        return json.load(open(REFUSALS, encoding="utf-8"))
    except Exception:
        return {}


def _refused(dest, rel, reset=False):
    """Counts one more refused try of this picture (or forgets the count once it is saved). Returns the count."""
    c, key = _counts(), os.path.abspath(dest) + "|" + rel
    n = 0 if reset else c.get(key, 0) + 1
    if reset:
        c.pop(key, None)
    else:
        c[key] = n
    os.makedirs(LOGDIR, exist_ok=True)
    json.dump(c, open(REFUSALS, "w", encoding="utf-8"), indent=1)
    return n


def _look(rel, why):
    """One line in needs_a_look.txt, once per picture and reason: what a person should look at with their own eyes."""
    line = f"{rel}: {why}"
    old = open(LOOK, encoding="utf-8").read().splitlines() if os.path.exists(LOOK) else []
    if not any(x.endswith(line) for x in old):
        os.makedirs(LOGDIR, exist_ok=True)
        with open(LOOK, "a", encoding="utf-8") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M ") + line + "\n")


def fleck_mask(rgb, alpha, inside):
    """Where the repaint left pure-white flecks on her (True on those pixels): small solid patches (3 to 150 px) of
    the editor's white background, inside the repainted area, with almost no white around them (under a fifth of the
    3 px ring around the patch). White clothes do not count: a bright spot on a white top has white cloth beside it
    (first scan, 2026-11-24: the folds of a white t-shirt at her neckline were counted until this limit was added)."""
    from scipy import ndimage
    lab, n = ndimage.label(inside & (alpha >= 200) & (rgb.min(-1) >= 248))
    found = np.zeros(lab.shape, bool)
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        m = lab[sl] == i
        if not _a(3) <= m.sum() <= _a(150):
            continue
        y0, x0 = max(sl[0].start - _p(4), 0), max(sl[1].start - _p(4), 0)
        box = (slice(y0, sl[0].stop + _p(4)), slice(x0, sl[1].stop + _p(4)))
        mm = lab[box] == i
        ring = ndimage.binary_dilation(mm, iterations=_p(3)) & ~mm & (alpha[box] >= 200)
        if ring.sum() >= _a(6) and (rgb[box][ring].min(-1) >= 235).mean() < 0.2:
            found[sl] |= m
    return found


def white_flecks(rgb, alpha, inside):
    """How many pixels of white flecks the repaint left on her (fleck_mask)."""
    return int(fleck_mask(rgb, alpha, inside).sum())


def fill_flecks(rgb, alpha, inside):
    """Paints the white flecks on her (fleck_mask) over with the colours right around each one, and returns the new
    rgb and how many pixels were painted. A fleck is at most 150 pixels of white on cloth, hair or skin that is not
    white, so the colours beside it are what belongs there; painting it over takes a moment, where making the
    picture again takes minutes. The fleck's rim is painted too (one pixel): it is half white."""
    import cv2
    from scipy import ndimage
    fleck = fleck_mask(rgb, alpha, inside)
    if not fleck.any():
        return rgb, 0
    paint = ndimage.binary_dilation(fleck) & (alpha >= 200)
    # see-through pixels are painted too and then thrown away: under them lies any colour, and the paint must come
    # from her solid pixels only
    new = cv2.inpaint(rgb.clip(0, 255).astype(np.uint8), (paint | (alpha < 200)).astype(np.uint8) * 255, 3,
                      cv2.INPAINT_TELEA).astype(np.float32)
    return np.where(paint[..., None], new, rgb), int(fleck.sum())


def see_through_dots(alpha):
    """How many pixels of small see-through dots lie inside her solid body on a cut-out photo (the room behind her
    would show through them in the game). Counted: not-solid pixels deeper than 6 px inside her filled shape, in
    patches of at most 60 px."""
    from scipy import ndimage
    filled = ndimage.binary_fill_holes(ndimage.binary_closing(alpha >= 250, iterations=3))
    dots = (ndimage.distance_transform_edt(filled) > 6) & (alpha < 230)
    lab, n = ndimage.label(dots)
    return int(sum(x for x in (ndimage.sum(dots, lab, range(1, n + 1)) if n else []) if x <= 60))


def rim_colour(rgb, alpha, inside):
    """The colour of her edge pixels inside a repainted area, on a cut-out photo. rgb (h, w, 3) and alpha (h, w) are
    floats 0-255; inside (h, w) is True where the outline is the repaint's own. Returns the new rgb.

    Half see-through edge pixels were painted over the editor's white background. Taking that white back out by
    arithmetic alone leaves a dark stepped fringe on light cloth: the background finder's see-through value is a
    little lower than the paint's real cover, so too much white comes out (seen on Monika's cream sweater,
    logs/ddlc_monika_arms_test, 2026-11-24). So a pixel less than 3 px inside her solid edge takes the colour of the
    nearest pixel 3 px inside her. Two cases keep the arithmetic, or a thin lock of hair turns the colour of the
    cloth beside it: a part of her thinner than that has no such pixel within 6 px, and an edge pixel whose own
    colour is much stronger or weaker than that neighbour's belongs to something else (brown hair beside cream
    cloth)."""
    from scipy import ndimage
    soft = inside & (alpha > 12) & (alpha < 250)
    own = rgb.copy()
    al = alpha[soft, None] / 255.0
    own[soft] = (rgb[soft] - (1 - al) * 255.0) / al
    depth = ndimage.distance_transform_edt(alpha >= 250)
    far, near = ndimage.distance_transform_edt(depth < 3, return_indices=True)
    # the colour from just inside her, smoothed along her edge: copying each edge pixel from its single nearest pixel
    # inside drew stair steps where the edge runs on a slant (the gap between her thighs, 2026-11-27)
    inner = (depth >= 3).astype(np.float32)
    wt = ndimage.gaussian_filter(inner, 2.0)
    smooth = np.dstack([ndimage.gaussian_filter(rgb[..., c] * inner, 2.0) for c in range(3)]) / np.maximum(wt, 1e-6)[..., None]
    src = np.where((wt > 0.05)[..., None], smooth, rgb[near[0], near[1]])
    strength = lambda c: c.max(-1) - c.min(-1)                          # how coloured a pixel is (grey = 0)
    same_thing = np.abs(strength(own.clip(0, 255)) - strength(src)) <= 40
    rim = inside & (depth < 3) & (far <= 6) & same_thing
    return np.where(rim[..., None], src, own)


def _grain_tool():
    p = os.path.join(DDLC, "tools", "measure_photo_grain.py")
    spec = importlib.util.spec_from_file_location("freedom_spring_mpg", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# ---- the note "Picture faults" (user, 2026-11-25: "your scripts need to mirror") -----------------------------------
# What the save box (FreedomSpringSave.run) does to a generated picture, written out once, here. REPAIRS are the
# repairs in the order the save box makes them: a repair's place in the list is its number (the playbook's repairs E1
# to E11, section 6). CHECKS are the faults a try is refused for (the playbook's checks 1 to 11, in the same order).
# fault_note() turns the two lists into the words of the workflow's note "Picture faults" (box 13b of v05), and
# workflow_tools/set_v05_fault_note.py writes those words into the saved workflow (Fashion Nude Rulebook rules A7 and
# E7). Change the save box, the playbook's section 6 and these lists together, then run that script.
REPAIRS = [
    "**The white padding round every picture** (round a scene or menu picture; a square character photo gets none) "
    "is cut off again, so she is back at her own size.",
    "**Her outline:** on a cut-out photo her outline is the generated image's own, found by the background finder "
    "and brought back to her size the same way as the image, so it lies exactly on her body. A scene stays solid all "
    "over.",
    "**Loose specks beside her** are taken out, and **a white or dark fringe at her edge** takes the colour just "
    "inside it.",
    "**The hair between her hips** is given her head hair's colour.",
    "**Her skin:** her body is matched to her face, both gently moved toward her own skin tone, so face and body are "
    "one skin.",
    "**Small odd coloured bits** (green or purple bobbles beside her hair) are painted over.",
    "**Her nipples** are given her own colour and size when they are too pale, too small or too big. The size is "
    "judged by height, so a turned body is judged fairly.",
    "**Natsuki's eyes** are moved 3.5% of her face height lower than Qwen generated them (her eye option B).",
    "**Bags under her eyes** are softened.",
    "**Natsuki's left side hair** is trimmed back when it stands out past her cheekbone like a wig.",
    "**A dip in her jaw line** and **small see-through spots in her face** are filled with her own face skin "
    "(cut-out character photos), and **white flecks** of the editor's background on her are painted over.",
]
CHECKS = [
    "**A seam:** her chest is another colour than her face.",
    "**Her eyebrows** (all four women): her eyebrow's colour is not in the same range (light, mid or dark) as in her "
    "copy-from picture (judged where the eyebrow finder sees the eyebrow in both pictures).",
    "**Hair in the wrong place:** body hair off her pubic area, or below her waist when she is seen from behind.",
    "**A nipple is missing** on a bare breast that shows. A breast the pose turns away is not a missing one; its "
    "nipple is on the curve or out of view.",
    "**Her groin**, where her mound shows, has no pubic hair, lies to one side, or is not as on her body card (her "
    "first clean picture). A pose that hides her mound (from behind, or cropped below her hips) says \"not in view\" "
    "and passes.",
    "**Her pubic hair** not trimmed, or not one even colour of her hair colour (no repair for it yet, against rule "
    "E17 of the Fashion Nude Rulebook); not judged where her mound is not in view.",
    "**Clothes left** on her body.",
    "**White flecks** still there after painting (40 pixels or more), or **more than two hands** in the picture.",
    "**In a scene:** a blank white patch where the room should be.",
    "**Grain:** the picture is grainier than her limit.",
    "**Natsuki's own check:** her side hair still stands out like a wig after the trim; an eyebrow out of its place, "
    "no red clip of two crossed bars on her fringe, or no pigtail with its red ribbon (these three need a face the "
    "face finder can see).",
]


def _shown(path):
    """A path in this repo the way Windows shows it, marked as code for a note. The backslash is made here, so the
    words below never hold one that a copy or an edit can lose."""
    return "`" + path.replace("/", chr(92)) + "`"


def fault_note():
    """The words of the workflow's note "Picture faults" (box 13b of v05), built from REPAIRS and CHECKS."""
    repairs = "\n".join("E%d. %s" % (number, words) for number, words in enumerate(REPAIRS, 1))
    checks = "\n".join("- " + words for words in CHECKS)
    return ("**Group 13 - picture faults: what is repaired, and what is made again**\n\n"
            "This group checks every picture before it saves it. A repair changes only the small place "
            "that is wrong and takes a moment. Making a picture again takes about 12 minutes or more at the maker's "
            "sizes (2048 x 2048 for a character photo, the maker's square size). So a fault should be repaired "
            "whenever a repair can really take it away, and a picture made again only when it cannot. The full "
            "recipe, with every number, is in " + _shown("codex/Claudes_Fashion_Nude_Playbook.md") + ".\n\n"
            "**C. Image generation:** Qwen generates the whole picture in its 25 passes.\n\n"
            "**D. Image processing:** no step of its own; shrinking and cutting out are E1 and E2 below.\n\n"
            "**E. Image checks and repairs.** First the image is made ready (E1, E2; nothing is judged), then "
            "repaired in the image itself, in this order; nothing is generated again:\n" + repairs + "\n\n"
            "**Checked, and generated again with a new starting number (up to 3 tries) when one of these is "
            "found:**\n" + checks + "\n\n"
            "Every check reads the picture's own scan first (the pose map's notice stage). An item the pose hides, "
            "or the scan cannot read, is said as \"not in view\" or \"not read\" on its own line and passes; only a "
            "part the scan sees can be a fault. So a turned-away breast or a hidden mound is never failed for being "
            "absent. A part picture 1 shows, which the new picture drops, is a fault too (a lost part).\n\n"
            'Not yet repaired first, against the rule "try repairs first before regeneration": a groin unlike her '
            "body card, pubic hair not trimmed or not one even colour, and a missing nipple. Her hands are generated "
            "new at the size they have in the copy from photo; no check tests hand pose and quality yet (rule E14 of "
            "the Fashion Nude Rulebook). The repair that has Qwen generate one small place again is built and is to "
            "be used for these.\n\n"
            "**Saved, and listed for you to look at** in " + _shown("logs/ddlc_spring/needs_a_look.txt") + ":\n"
            "- **A picture that was refused on all 3 tries.** It is saved with its fault, so the set is complete."
            "\n\n**Where to read what happened.** " + _shown("logs/ddlc_spring/run.log") + " has one line for every "
            "picture: what was repaired, what was measured, or why a try was refused. A refused try is kept in "
            + _shown("logs/ddlc_spring/refused/") + ".\n\n"
            "**Pictures that are already saved** are repaired without making them again by "
            + _shown("workflow_tools/ddlc_picture_repair.py") + " (`colour` and `trim` for the hair between her "
            "hips, `jaw` for the jaw dips). It keeps a copy of each picture as it was.\n\n"
            "**The other jobs.** One look try and the hair job make one cut-out photo; its jaw is checked and "
            'repaired by the box "Jaw check and repair" just before it is saved. One scene try makes a whole scene '
            "with the room behind her.")


# ---- her body made new (user, 2026-11-26: "This requires a complete do over of all images") -------------------------
# No stencil (Fashion Nude Rulebook rule C1; user, 2026-12-02 and 2026-12-03, Q253 = 2 and Q254 = 3: "Lets remove the
# stencil everything, the group 12 templates, the copy to/from test, this 10 test"): in every job Qwen generates the
# whole picture on an empty canvas, and nothing of the copy-from picture is kept or laid back on. What she keeps from
# her copy-from picture (her face, hair, pose, the room) she keeps because the editor sees it as picture 1 and the
# words ask for it. The batch box's "repaint" choice says what the job makes new: "her clothes" (a clothes set: outfit
# card, clothes checks) or her body (BELOW_FACE and ALL_OF_HER, two names that run the same: body card, body repairs
# and checks). History of the stencil: logs/ddlc_nude_redo/models/words_only_test/words_only_test_history.md (in the
# words-only batch of 2026-12-01/02 her old outline, used as a stencil, cut her off at its edge in 211 of 223
# pictures).
BELOW_FACE = "everything below her face"
ALL_OF_HER = "all of her"
HER_MARGIN = 8             # in a scene, her repairs and checks work this many px past where the background finder
                           # says she is (Claude's number: the skin match fades out over 3 px at the area's edge,
                           # match_skin, so the edge must lie clear of her)
# Each woman's skin, so her head and body are one tone and the four women differ a little (user: "Each woman must
# have a slightly different skin tone than the other three women"). Her face in the copy-from pictures measures (middle of
# 10 photos each, cheeks only): Monika 212 170 155, Natsuki 210 154 146, Sayori 206 159 146, Yuri 227 193 181 - so
# Natsuki and Sayori were nearly the same. The targets keep each one near her own: Monika light and warm, Sayori
# warm and rosy, Natsuki fair and light (pinker targets, 222 168 164 and 219 168 156, made her body pink beside her pale face),
# Yuri the palest.
SKIN_TONE = {"monika": (214, 172, 150), "sayori": (213, 162, 138), "natsuki": (224, 178, 165), "yuri": (230, 198, 188)}
SKIN_PARTS = (11, 12, 13, 14, 15)          # clothing model: face (with neck), legs, arms
CLOTH_PARTS = (4, 5, 6, 7, 8, 17)          # clothing model: top, skirt, trousers, dress, belt, scarf
NIP_RED = 0.018            # a nipple is this much pinker (red's share of red + green + blue) than the skin round it
NIP_RED_LOOSE = 0.008      # ... or this much for a pale one, looked for where her other nipple says it should be
NIP_TALL = (0.09, 0.45)    # a nipple's height down her body, in her face heights (eyes to chin). Height, because a
                           # turned body or head narrows a nipple and a face but leaves their height (user, 2026-11-27:
                           # "The checker needs to account for body angles, the body being at 3/4 angle"); it was an
                           # area in face widths squared, which a turned head made too big (524 px over a 493 limit)
NIP_SIZE_OK = 0.3          # a nipple this much taller or shorter than hers (a share) is painted to her size
NIP_COLOUR_OK = 0.06       # a nipple whose colour share of the skin round it is this far from hers is painted
# Each woman's nipple: tall, its height down her body in face heights (the middle of the nipples of the Qwen 2.1 test,
# run 2, 2026-11-27, which fix_nipples had painted to her size; logs/ddlc_nude_redo/models/nipple_angle_measure.py),
# colour as a share of the smoothed skin colour round it, and its usual place (u across, t down her body), measured on
# the clear nipples of the do-over test (2026-11-26)
NIPPLE = {"monika": dict(tall=0.33, ratio=(0.93, 0.82, 0.78), u=0.78, t=0.29),
          "natsuki": dict(tall=0.30, ratio=(0.95, 0.86, 0.85), u=0.66, t=0.29),
          "sayori": dict(tall=0.29, ratio=(0.95, 0.87, 0.83), u=0.60, t=0.28),
          "yuri": dict(tall=0.24, ratio=(0.87, 0.78, 0.74), u=0.92, t=0.21)}
TONE_NUDGE = 0.008          # match_skin moves her skin's colour toward SKIN_TONE by at most this much of each
                           # colour's share (about 2.5 %): enough to part Natsuki and Sayori, too little to change a face
SKIN_REACH = 0.4           # match_skin smooths her skin's colour over this many face widths: wide enough that her
                           # nipples and the shade of a fold keep their own colour, narrow enough to follow a tan line
SEAM = 0.015               # her body's colour this far from her face's (skin_step) is a seam: the first try of the
                           # new body (Monika, yellow body, 2026-11-26) measured 0.07; after the tone match good
                           # tries measure 0.002. The old set's neck seams were lines where her kept neck met the
                           # painted chest; they cannot form any more, nothing of her old neck is kept
EYE_BAG = 22.0             # the skin under her eyes this much darker than her cheek below it (0-255) is a bag. Every
                           # face is a little darker there (46 copy-from pictures: 14.5 to 45, middle 25); the clean ones
                           # measure under 20 and the user's examples of bags 25 and more
EYE_BAG_LIFT = 0.8         # a bag is lifted this share of the way to her cheek's brightness
STRAY_HAIR_PX = 120        # a patch of body hair this big where no hair belongs (seen from behind, or off her pubic
                           # area) is a fault
SIDE_HAIR = "her hair beside her face"   # the also_repaint word FreedomClothesMask knows for that
SIDE_HAIR_OUT = 0.15       # her hair standing out past her cheekbone by this share of her face width, between her
                           # eyes and her chin, is a fault for the women of SIDE_HAIR_CHECK (it looks like a wig)
EYE_NUDGE = {"natsuki": (1.0, 0.035)}   # user, 2026-11-26: "For natsuki, version b is best" (her eyes 3.5 % of her
                           # face height lower, brows kept; logs/ddlc_nude_redo/natsuki_eyes/options.html)
ODD_SAT = 0.35             # paint_odd_bits: a bit this strongly coloured ((brightest - darkest colour) / brightest)
ODD_HUE = 40.0             # ... this far round the colour wheel (degrees) from her hair's and her skin's colour
ODD_GROW = 8               # ... with what joins it within this many px and is neither her hair nor her skin
ODD_PX = 400               # ... and no bigger than this (a bigger patch is not a bit; clothes_left looks at those)
SIDE_HAIR_KEEP = 0.08       # trim_side_hair leaves her hair this far past her cheekbone (a share of her face width)
SIDE_HAIR_CHECK = ("natsuki",)   # the user named Natsuki's bob; Sayori's fuller cut stands out 0.14 to 0.25 in the
                           # copy-from pictures and looked natural at 0.21 in the test (2026-11-26)
# The eyebrow check, all four women (eyebrow_check; Fashion Nude Rulebook rule E18). Claude's numbers (rule A9).
BROW_RANGES = (("dark", 0.0, 35.0), ("mid", 35.0, 55.0), ("light", 55.0, 75.0))   # an eyebrow's lightness (Lab L,
                           # 0 black - 100 white) puts it in one range; lighter than 75 is in none
BROW_DARKER = 8.0          # eyebrow_colours: a pixel at least this much darker (Lab L) than her skin round her eye is
                           # dark enough to be eyebrow, eyelash or eye
BROW_LOOK = 0.45           # ... looked for up to this far above her eye (face widths), between her eye and her fringe
BROW_EYE = 0.06            # ... a dark piece reaching within this far of her eye's middle (face widths) is her eye and
                           # eyelashes, not her eyebrow
BROW_WIDE = 0.08           # ... the eyebrow is the widest piece left, at least this wide (face widths) ...
BROW_THIN = 0.5            # ... and at most this tall for its width (a thin line)
# Natsuki's own check (Fashion Nude Rulebook rule E16): her wig check (side_hair_out, SIDE_HAIR_*) and natsuki_head,
# her eyebrows' place, hair clip and pigtail. Claude's numbers (rule A9), set from her 78 front-facing copy-from
# pictures (her measured head: Fashion Nude Rulebook rule C11; lengths in face widths).
NAT_HEAD = dict(
    brow_up=(0.0, 0.30),       # each brow's middle sits this far above her eye line (copy-from pictures 0.02 - 0.23)
    near=0.45,                 # the red clip sits on her fringe within this far of her eyes' middle (fall 0.08); a red
                               # piece further out is her ribbon (fall 0.81)
    join=0.2,                  # red pieces on the same side within this far of the biggest are one piece (a thin bar
                               # broken by a lock of hair over it)
    clip_least=0.008,          # the clip: at least this area (face widths squared; fall middle 0.021) ...
    clip_fill_most=0.5,        # ... and two thin crossed bars, filling at most this share of its box (fall 0.09 - 0.46)
    ribbon_least=0.006,        # her ribbon: at least this area (fall middle 0.018)
    pig_reach_least=0.30,      # a pigtail: her hair, above her chin, reaches at least this far past her face outline on
                               # one side (front-facing copy-from pictures 0.36 - 0.59; some copy-from pictures show two small pigtails)
    turn_most=0.15)            # her ribbon and her pigtail's reach are judged on a face turned at most this much (nose
                               # off the eyes' middle, in eye spacings; the copy-from pictures measured were 0.12 or less); a
                               # more turned head hides them (two copy-from pictures turned 0.19 show no ribbon)
CLOTHES_LEFT_PX = 400      # this many pixels of clothes left on her new body (clothes_left) is a fault
SEAM_NOT_SKIN = 0.06       # skin_step leaves out pixels this far from her face skin's colour share (a ribbon, not a seam)
HIP_PER_TORSO = 0.43       # her hip width seen from the front, as a share of her torso length (shoulders to hips), and
SHOULDER_PER_TORSO = 0.63  # ... her shoulder width; FACE_W_PER_H her face width (temples) as a share of her face
FACE_W_PER_H = 1.31        # height (eyes to chin). Front-facing values of the copy-from pictures (75th of 80 for the body,
                           # the middle of 34 heads facing front; logs/ddlc_nude_redo/models/angle_ratios.py,
                           # 2026-11-27): a turned body or head looks narrower but no shorter, so each check measures
                           # in the larger of the width seen and the width these give
SPOT_HEAL = 8              # repaint_spot heals the new place in over this many px past its edge
SPOT_SETTINGS = dict(steps=25, cfg=2.5, sampler_name="euler", scheduler="simple")   # the same as box 13t's painting
SIDE_TURN = 1.0            # side_hair_out: a head turned this much (nose off the middle, in half face widths) shows
                           # this many face widths of the side of her head; a judgment, to be checked on more pictures
RIBBON = ("sayori",)       # who keeps her school uniform's thin red ribbon round her neck (user, 2026-11-27: "Sayori
                           # should at least have her ribbon from her uniform version"): clothes_left leaves it alone
RIBBON_REACH = 0.35        # ... cloth this close to the bottom of her neck (in shoulder widths) is her ribbon
CLOTHES_NOT_SKIN = 0.035   # ... counted only where the colour is this far from her skin's (each colour's share of
                           # red + green + blue; brightness left out, so shade on skin does not count): the clothing
                           # model calls some bare hip skin clothes
HAIR_GAP = 12              # hair across a gap of this many px (an arm, a hand) still belongs to the hair of her head
ON_SKIN = 0.6              # a patch of hair lies on her body when this share of a thin ring round it is her body
GROIN_DEV = 0.015          # groin_look: a pixel between her hips whose colour share is this far from her belly skin's,
GROIN_DARK = 45            # ... or this much darker (0-255), is her pubic hair or her vulva, not plain skin
GROIN_AREA_OK = 0.3        # her groin's coloured patch this much bigger or smaller (a share) than on her body card,
GROIN_TOP_OK = 0.08        # ... its top this far higher or lower (hip widths),
GROIN_COLOUR_OK = 0.025    # ... its colour share this far off, or
GROIN_LIGHT_OK = 30        # ... this much lighter or darker (0-255) is not her groin as in her other pictures
GROIN_STRANDS = 1.0        # her mound (0.30 to 0.40 hip widths above her crotch, at her middle) has pubic hair when its
                           # fine texture - how far each pixel's brightness is from its smoothed surroundings, the look
                           # of strands - averages this much (0-255): Monika's trimmed patches 1.07 to 2.04, Natsuki's
                           # bare mound 0.59 to 0.86, bare belly skin 0.24 to 0.37 (2026-11-27). Pink hair on pink
                           # skin has no colour or darkness to find it by, so strands are what tell it.
GROIN_STRANDS_OWN = {"natsuki": 1.2}   # ... higher for Natsuki: with the smooth skin words her mound showed only a
                           # faint pink haze at 1.06 and passed (2026-11-27); Monika's clear trimmed patches go as low as
                           # 1.07, so the limit for everyone stays. A judgment from few pictures, to be checked on more
GROIN_SIDE = 0.15          # its middle this far to one side of the middle between her hips (hip widths), on a body
                           # facing the camera, is pubic hair in the wrong place (Yuri, 2026-11-27: in the crease)
PUBIC_AREA_MOST = 0.24     # pubic_fault: a trimmed patch (with her vulva) covers at most this much (hip widths squared): Monika's
                           # 0.18 to 0.22; Yuri's 0.27 to 0.29, which the user said needs a trim
PUBIC_EVEN_MOST = 12.0     # ... and its colour is one even colour when pubic_colour is at most this (see the playbook)
PUBIC_HAIR_PART = 0.6       # pubic_colour: the top 60% of her groin's patch is her pubic hair (the rest her vulva)
PUBIC_EVEN_AT = 0.9         # ... how far in colour (Lab a, b) the 90th of 100 hair pixels is from the middle one


def groin_look(rgb, alpha, keep=False):
    """How her groin looks, measured so two pictures of her can be compared (user, 2026-11-27: "add a check for the
    groin area. It was not consistent either"). The pose finder gives her hips; her crotch is the top of the gap
    between her thighs (when one shows). Her groin's coloured patch is what lies between her hips and her crotch and
    is not plain skin: its colour share is GROIN_DEV from her belly skin's, or it is GROIN_DARK darker - her pubic hair
    and her vulva together. Returns a dict with d (hip width, px), area (hip widths squared), top (its top, hip widths
    down from her hips), reach (how far it reaches up from her crotch), strands (the fine texture on her mound,
    GROIN_STRANDS) - both None when no gap shows between her thighs -
    mid (its middle, hip widths to one side), colour (its colour share), light (its middle brightness) and span (how far
    it runs down her body, top to bottom, hip widths), or None when her hips or her belly are not found. With keep, the
    dict also holds patch (the patch, a bool mask), sv and su (pubic_colour uses them)."""
    from scipy import ndimage
    solid = alpha >= 250
    white = np.where(solid[..., None], rgb, 255.0).clip(0, 255).astype(np.uint8)
    people = _people(white)
    if people is None:
        return None
    frame = next((f for f in (_hip_frame(q, alpha.shape, alpha) for q in people) if f is not None), None)
    if frame is None:
        return None
    d, su, sv, _, seen = frame
    gap = (alpha < 128) & (np.abs(su) < 0.3) & (sv > 0) & (sv < 2.0)
    parts, _ = ndimage.label(gap)
    ends = set(np.unique(parts[-1])) - {0}                     # the gap that runs down to the picture's bottom
    g = np.isin(parts, list(ends)) if ends else np.zeros_like(gap)
    crotch = float(sv[g].min()) if g.any() else 1.0          # no gap: her thighs meet, the zone ends 1 hip width down
    belly = solid & (np.abs(su) < 0.4) & (sv > -0.4) & (sv < -0.15)
    if belly.sum() < _a(50):
        return None
    lum = rgb @ np.array([0.299, 0.587, 0.114], np.float32)
    skin = np.median(rgb[belly], 0)
    share = rgb / np.maximum(rgb.sum(-1, keepdims=True), 1.0)
    dev = ndimage.gaussian_filter(np.abs(share - skin / skin.sum()).max(-1), _s(1.5))
    dark = float(skin @ np.array([0.299, 0.587, 0.114], np.float32)) - ndimage.gaussian_filter(lum, _s(1.0))
    zone = ndimage.binary_erosion(solid, iterations=_p(3)) & (np.abs(su) < 0.45) & (sv > -0.1) & (sv < crotch + 0.05)
    parts, n = ndimage.label(ndimage.binary_opening(zone & ((dev > GROIN_DEV) | (dark > GROIN_DARK)), iterations=_p(2)))
    if not n:
        return dict(d=d, area=0.0, top=crotch, reach=0.0 if g.any() else None, strands=None, mid=0.0,
                    colour=(skin / skin.sum()).tolist(), light=float(lum[belly].mean()))
    patch = parts == 1 + int(np.argmax(ndimage.sum(np.ones_like(lum), parts, range(1, n + 1))))
    c = np.median(rgb[patch], 0)
    top = float(sv[patch].min())
    mound = solid & (np.abs(su) < 0.12) & (sv > crotch - 0.40) & (sv < crotch - 0.30)
    fine = np.abs(ndimage.gaussian_filter(lum, _s(0.7)) - ndimage.gaussian_filter(lum, _s(2.0)))
    out = dict(d=d, area=float(patch.sum()) / (d * seen), top=top, reach=crotch - top if g.any() else None,
               strands=float(fine[mound].mean()) if g.any() and mound.sum() > _a(20) else None,
               mid=float(su[patch].mean()), span=float(sv[patch].max()) - top,
               colour=(c / c.sum()).tolist(), light=float(np.median(lum[patch])))
    if keep:
        out.update(patch=patch, sv=sv, su=su, crotch=crotch, gap=bool(g.any()), skin=skin)
    return out


def groin_unlike(look, ref, woman=None):
    """Why her groin (groin_look) is not as on her body card (ref, the same measures), in words; "" when it is."""
    if look is None:
        return ""
    if look["area"] == 0:
        return "no pubic hair or vulva found between her hips"
    least = GROIN_STRANDS_OWN.get(woman, GROIN_STRANDS)
    if look.get("strands") is not None and look["strands"] < least:
        return ("no pubic hair on her mound: its strand texture is %.2g (pubic hair: %.2g or more)"
                % (look["strands"], least))
    if abs(look["mid"]) > GROIN_SIDE:
        return "her pubic hair lies to one side (%.2g hip widths from the middle, more than %.2g)" % (look["mid"], GROIN_SIDE)
    if ref is None:
        return ""
    why = []
    if ref["area"] and abs(look["area"] / ref["area"] - 1) > GROIN_AREA_OK:
        why.append("%.0f%% of the size on her body card" % (100 * look["area"] / ref["area"]))
    if abs(look["top"] - ref["top"]) > GROIN_TOP_OK:
        why.append("its top %.2g hip widths %s" % (abs(look["top"] - ref["top"]), "lower" if look["top"] > ref["top"] else "higher"))
    if np.abs(np.asarray(look["colour"]) - np.asarray(ref["colour"])).max() > GROIN_COLOUR_OK:
        why.append("another colour")
    if abs(look["light"] - ref["light"]) > GROIN_LIGHT_OK:
        why.append("%.0f %s" % (abs(look["light"] - ref["light"]), "lighter" if look["light"] > ref["light"] else "darker"))
    return ("her groin is not as on her body card: " + ", ".join(why)) if why else ""


def _people_boxed(white):
    """_people, and when its person finder sees nobody (her drawings) her outline's box is handed to it instead."""
    people = _people(white)
    if people is not None and len(people):
        return people
    a = white.min(2) < 245
    ys, xs = np.nonzero(a)
    if not len(ys):
        return people
    import custom_controlnet_aux.dwpose.wholebody as wb
    box = np.array([[xs.min(), ys.min(), xs.max(), ys.max()]], np.float32)
    own = wb.inference_onnx_yolox
    wb.inference_onnx_yolox = lambda *a_, **k: box
    try:
        return _people(white)
    finally:
        wb.inference_onnx_yolox = own


def _face_points(rgb8, smallest=40):
    """The 106 points of the biggest face in an RGB picture, or None when there is no face at least smallest px wide.
    When the face finder sees no face at all (her drawn faces), the pose finder's 68 face points are put into the same
    shape, so every check that needs her face still has one (user, 2026-12-07; rule E10)."""
    try:
        found = [f.landmark_2e_106 for f in _faces(rgb8)]
    except Exception:                                             # noqa: BLE001
        found = []
    found = [p for p in found if float(np.hypot(*(p[1] - p[17]))) >= smallest]
    if found:
        return max(found, key=lambda p: float(np.hypot(*(p[1] - p[17]))))
    try:
        people = _people_boxed(rgb8)
    except Exception:                                             # noqa: BLE001
        return None
    if people is None or not len(people):
        return None
    q = max(people, key=lambda z: z[24:92, 2].sum())
    if q[24:92, 2].sum() < 6:
        return None
    p = np.zeros((106, 2), np.float64)
    p[1:18] = q[0:17, :2]                                         # the jaw, temple to temple
    p[0] = q[8, :2]                                               # her chin
    p[33:37], p[87:91] = q[42:46, :2], q[36:40, :2]               # eyes
    p[54] = q[30, :2]                                             # nose tip
    p[43:48], p[97:102] = q[17:22, :2], q[22:27, :2]              # eyebrows
    if float(np.hypot(*(p[1] - p[17]))) < smallest:
        return None
    lo, hi = p[1:18][:, 1].min(), p[1:18][:, 1].max()
    ey = p[33:97, 1].mean()
    if not (lo - 0.2 * (hi - lo) <= ey <= hi):                    # its face points landed off her face
        return _face_from_skin(rgb8, smallest)
    return p


def _face_from_skin(rgb8, smallest=40):
    """A face built from her drawn skin when no finder can place one: the biggest skin-coloured patch in the top half,
    its eyes, brows, nose and chin set out on it in the usual shares (Claude's; rule E10)."""
    from PIL import Image
    from scipy import ndimage
    solid = rgb8.min(2) < 245
    lab = _labels(Image.fromarray(rgb8))
    skin = solid & (lab == 11)
    skin[int(rgb8.shape[0] * 0.6):] = False
    blobs, n = ndimage.label(skin)
    if not n:
        return None
    size = ndimage.sum(np.ones_like(blobs), blobs, range(1, n + 1))
    tops = ndimage.minimum(np.mgrid[0:blobs.shape[0], 0:blobs.shape[1]][0], blobs, range(1, n + 1))
    keep = [i for i in range(1, n + 1) if size[i - 1] >= 200]
    if not keep:
        return None
    body = blobs == max(keep, key=lambda i: size[i - 1])      # the biggest patch: her head with her neck
    ys, xs = np.nonzero(body)
    if len(xs) < 200:
        return None
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    w, h = float(x1 - x0), float(y1 - y0)
    if w < smallest:
        return None
    p = np.zeros((106, 2), np.float64)
    p[1], p[17] = (x0 + 0.08 * w, y0 + 0.72 * h), (x1 - 0.08 * w, y0 + 0.72 * h)
    p[0] = (x0 + 0.5 * w, y0 + 0.98 * h)
    p[2:17] = np.vstack([np.linspace(p[1], p[0], 9)[1:], np.linspace(p[0], p[17], 9)[1:-1]])
    for a_, share in ((33, 0.34), (87, 0.66)):
        p[a_:a_ + 4] = (x0 + share * w, y0 + 0.55 * h)
    for a_, share in ((43, 0.34), (97, 0.66)):
        p[a_:a_ + 5] = (x0 + share * w, y0 + 0.42 * h)
    p[54] = (x0 + 0.5 * w, y0 + 0.62 * h)
    return p


def _face_shape(shape, p):
    """Her face outline (points 1 to 17 round her chin), filled."""
    import cv2
    m = np.zeros(shape, np.uint8)
    cv2.fillPoly(m, [p[JAW_ORDER].round().astype(np.int32)], 1)
    return m > 0


def kept_head(shape, p, sides=False):
    """Her head as an area, for the seam check, which compares her chest below it with her face (skin_step): her face
    outline (points 1 to 17 round her chin) and everything above the straight line through its two ends (her temples,
    at the height of her eyes), carried on across the whole picture. With sides, the top of her head counts only over
    her face, a little wider than it."""
    h, w = shape
    (x1, y1), (x2, y2) = p[1], p[17]
    yy, xx = np.mgrid[:h, :w]
    line = y1 + (y2 - y1) * (xx - x1) / (x2 - x1 if abs(x2 - x1) > 1e-3 else 1e-3)
    above = yy < line
    if sides:
        fw = float(np.hypot(x2 - x1, y2 - y1))
        above &= np.abs(xx - (x1 + x2) / 2) < 0.6 * fw
    return _face_shape(shape, p) | above


def _cheeks(p, shape):
    """Her cheeks and chin: the face outline without her eyes, brows, nose and mouth."""
    import cv2
    m, parts = np.zeros(shape, np.uint8), np.zeros(shape, np.uint8)
    cv2.fillPoly(m, [p[JAW_ORDER].round().astype(np.int32)], 1)
    for idx in (range(33, 52), range(87, 106), range(52, 72), range(72, 87)):
        cv2.fillConvexPoly(parts, cv2.convexHull(p[list(idx)].round().astype(np.int32)), 1)
    w = float(np.hypot(*(p[1] - p[17])))
    parts = cv2.dilate(parts, np.ones((3, 3), np.uint8), iterations=max(2, int(w * 0.06)))
    return (m > 0) & (parts == 0)


def _base_skin(rgb, face):
    """Her face's own skin colour without blush or lips: the middle colour of the less red half of her face skin."""
    c = rgb[face]
    red = c[:, 0] / np.maximum(c.sum(1), 1.0)
    return np.median(c[red <= np.median(red)], 0)


def match_skin(rgb, alpha, inside, woman):
    """Gives her new body the skin colour of her face, so her head and body are one skin, and moves both a little
    toward her own tone (SKIN_TONE), so the four women differ a little. rgb is (h, w, 3) floats 0-255, inside True
    where the picture was repainted. Returns the new rgb and a note in words. Her hair and the background keep their
    colour. Only colour is set, never brightness.

    Her face's colour is her base skin (_base_skin: blush and lips left out). Her face itself changes by one small
    gain (at most TONE_NUDGE of each colour's share), so her blush and makeup stay as they are. Her new body is
    matched part by part: its colour is smoothed over SKIN_REACH of her face width and each place gets the gain that
    makes that smoothed colour her face's at its own brightness, so light and shade stay and small things such as her
    nipples keep their own colour. Her body is all of her that is not hair: on a bare body the clothing model calls
    her hips trousers.

    Tried and dropped (2026-11-26): one gain for the whole body (a tan line where her jeans had been); matching to her
    cheeks (blush: Natsuki's body came out pink) or to her chin (shade: Monika's body came out orange); setting her
    face to her tone (Natsuki's made-up face turned grey-green)."""
    from PIL import Image
    from scipy import ndimage
    solid = alpha >= 250
    white = np.where(solid[..., None], rgb, 255.0).clip(0, 255).astype(np.uint8)
    p = _face_points(white)
    if p is None:
        return rgb, "skin tone not matched (no face found)"
    lab = _labels(Image.fromarray(white))
    skin = solid & np.isin(lab, SKIN_PARTS)
    face = skin & _cheeks(p, solid.shape)
    if face.sum() < 200:
        return rgb, "skin tone not matched (too little of her face is bare)"
    w = float(np.hypot(*(p[1] - p[17])))
    base = _base_skin(rgb, face)
    have = base / base.sum()
    t = np.array(SKIN_TONE.get(woman, base), np.float32)
    tone = have + np.clip(t / t.sum() - have, -TONE_NUDGE, TONE_NUDGE)
    tone = tone / tone.sum()                                       # her colour: each colour's share
    bare = solid & (lab != 2) & (lab != 0) | skin                  # all of her but her hair
    body = bare & inside
    gf = tone / have                                               # her face: one small gain
    out = rgb * (1 + (gf - 1) * (ndimage.gaussian_filter((bare & ~inside).astype(np.float32), 1.5)
                                 * (1 - ndimage.gaussian_filter(inside.astype(np.float32), 3)))[..., None])
    worst = 0.0
    if body.sum() >= 200:
        sig = SKIN_REACH * w
        wt = ndimage.gaussian_filter(body.astype(np.float32), sig)
        low = np.dstack([ndimage.gaussian_filter(rgb[..., c] * body, sig) for c in range(3)]) /             np.maximum(wt, 1e-6)[..., None]
        gain = (tone[None, None, :] * low.sum(-1, keepdims=True) / np.maximum(low, 1.0)).clip(0.6, 1.6)
        gain = np.where((wt > 0.05)[..., None], gain, gf[None, None, :])
        share = low / np.maximum(low.sum(-1, keepdims=True), 1.0)
        if (body & (wt > 0.3)).any():
            worst = float(np.abs(share - tone)[body & (wt > 0.3)].max())
        soft = (ndimage.gaussian_filter(bare.astype(np.float32), 1.5) *
                ndimage.gaussian_filter(inside.astype(np.float32), 3))[..., None]
        out = out * (1 + (gain - 1) * soft)
    return out.clip(0, 255), "skin: her body (up to %.3f off) to her face's, both x%s toward her tone" % (
        worst, "/".join("%.3f" % v for v in gf))


def _chest(white):
    """Where her chest is, from the pose finder: the middle of her shoulders, the way down her body, the way across it,
    her torso length and half her shoulder width. None when her shoulders are not found."""
    people = _people_boxed(white)
    if people is None:
        return None
    q = max(people, key=lambda q: abs(q[2][0] - q[5][0]))
    rs, ls, rh, lh = q[2], q[5], q[8], q[11]
    if min(rs[2], ls[2]) < 0.3:
        # the pose finder is not sure of her shoulders (a three-quarter or side body): they are built from her face
        # (user, 2026-12-07: a check must see its target; rule E10), 1.15 face widths out and 0.5 face heights down
        p = _face_points(white)
        if p is None:
            return None
        eyes = np.vstack([p[33:43], p[87:97]]).mean(0)
        fw = float(np.hypot(*(p[1] - p[17])))
        chin = p[0]
        dy = float(chin[1] - eyes[1])
        sy = chin[1] + 0.5 * max(dy, 1.0)
        rs = np.array([eyes[0] + 1.15 * max(fw, 1.0), sy, 1.0], np.float32)
        ls = np.array([eyes[0] - 1.15 * max(fw, 1.0), sy, 1.0], np.float32)
    sm = (rs[:2] + ls[:2]) / 2
    half = float(np.hypot(*(rs[:2] - ls[:2]))) / 2
    hm = (rh[:2] + lh[:2]) / 2 if min(rh[2], lh[2]) >= 0.3 else sm + np.array([0.0, 4.4 * half])
    L = float(np.hypot(*(hm - sm)))
    half = max(half, 0.05 * white.shape[1], 5.0)
    L = max(L, 3.0 * half)
    if L < 10:
        return None
    down = (hm - sm) / np.hypot(*(hm - sm))
    return sm, down, np.array([down[1], -down[0]]), L, half


def find_nipples(rgb, alpha, red_min=NIP_RED, longest=4.8):
    """Her nipples: small, round spots on her chest that are pinker and a little darker than the skin round them.
    Returns (chest, face height, list of dicts) with x, y, side ("L" or "R" of the picture's middle of her body), u and
    t (its place: across her body in half shoulder widths, down it in torso lengths), area, tall and wide (its height
    down her body and its width across it, in face heights: on a turned body it is narrower, not shorter), and ratio
    (its colour divided by the smoothed skin colour round it). Face height (eyes to chin) is the yardstick because a
    turned head keeps it; its width does not. Shade under a breast is darker too but long, not round; a knuckle
    or a fold is left out by size and place. A lower red_min finds a fainter spot (for a pale nipple); a higher
    longest lets through a longer spot (a nipple seen from the side, on the edge of a turned breast)."""
    from PIL import Image
    from scipy import ndimage
    solid = alpha >= 250
    white = np.where(solid[..., None], rgb, 255.0).clip(0, 255).astype(np.uint8)
    p, chest = _face_points(white), _chest(white)
    if p is None or chest is None:
        return chest, 0.0, []
    sm, down, across, L, half = chest
    w = _face_height(p, down)
    yy, xx = np.mgrid[:solid.shape[0], :solid.shape[1]]
    t = ((xx - sm[0]) * down[0] + (yy - sm[1]) * down[1]) / L
    u = ((xx - sm[0]) * across[0] + (yy - sm[1]) * across[1]) / half
    lab = _labels(Image.fromarray(white))
    bare = solid & (lab != 2) & (lab != 0)
    zone = bare & (t > 0.1) & (t < 0.6) & (np.abs(u) < 1.3)   # 1.3: on a turned body a nipple lies at her side
    red = rgb[..., 0] / np.maximum(rgb.sum(-1), 1.0)
    lum = rgb.mean(-1)
    sig = 0.2 * w
    wt = np.maximum(ndimage.gaussian_filter(bare.astype(np.float32), sig), 1e-6)
    low = np.dstack([ndimage.gaussian_filter(rgb[..., c] * bare, sig) for c in range(3)]) / wt[..., None]
    lr = low[..., 0] / np.maximum(low.sum(-1), 1.0)
    cand = zone & (red - lr > red_min) & (lum < low.mean(-1) - 2)
    cand = ndimage.binary_opening(cand, iterations=_p(1))
    lb, n = ndimage.label(cand)
    found = []
    for i in range(1, n + 1):
        m = lb == i
        area = float(m.sum())
        ys, xs = np.nonzero(m)
        if len(xs) < _a(5):
            continue
        tall = 4 * float(((xs - xs.mean()) * down[0] + (ys - ys.mean()) * down[1]).std()) / w
        wide = 4 * float(((xs - xs.mean()) * across[0] + (ys - ys.mean()) * across[1]).std()) / w
        if not NIP_TALL[0] <= tall <= NIP_TALL[1]:
            continue
        ev = np.linalg.eigvalsh(np.cov(np.vstack([xs, ys])))
        if ev[1] > longest * max(ev[0], 1e-6):
            continue                                       # long, not round: shade under a breast
        cy, cx = int(round(ys.mean())), int(round(xs.mean()))
        found.append(dict(x=float(xs.mean()), y=float(ys.mean()), u=float(u[cy, cx]), t=float(t[cy, cx]), area=area,
                          tall=tall, wide=wide,
                          side="L" if u[cy, cx] < 0 else "R",
                          ratio=np.median(rgb[m] / np.maximum(low[m], 1.0), 0)))
    best = []
    for side in "LR":
        c = sorted((f for f in found if f["side"] == side), key=lambda f: -f["area"] * (1.2 - f["ratio"][1]))
        if c:
            best.append(c[0])
    return chest, w, best


def _face_width(p, down=(0.0, 1.0)):
    """Her face width as it would be seen from the front: the larger of the width between her temples (points 1 and
    17) as seen, which a turned head narrows, and FACE_W_PER_H of her face height (_face_height), which turning keeps.
    The yardstick of every check that measures in face widths (user, 2026-11-27: front facing and three-quarter)."""
    return max(float(np.hypot(*(p[1] - p[17]))), FACE_W_PER_H * _face_height(p, down))


def _face_height(p, down):
    """Her face height: from the middle of her eyes to her chin, measured down her body (the 106 face points; point 0
    is her chin). A turned head keeps it, while the width of her face shrinks."""
    eyes = np.vstack([p[33:43], p[87:97]]).mean(0)
    return max(float(abs((p[0] - eyes) @ np.asarray(down, np.float64))), 1.0)


def fix_nipples(rgb, alpha, woman):
    """Makes her nipples the same in every picture (user, 2026-11-26: "Missing breast nipples. Need a nipple
    consistency check ... consistent in size and color across their image set even at angles. Perhaps painting and
    nudging attempts first"). Each woman has her own nipple (NIPPLE: its height in her face heights, its colour as a
    share of the skin colour round it, and where it sits on her chest). A nipple that is too pale or too short or too
    tall is painted to hers: inside a soft oval of her height, as narrow as the nipple found (a turned body shows it
    narrower), each pixel is moved to her colour, keeping its own fine shading. A missing one is looked for faintly at the mirror place of the other (or at her usual place). When even
    a faint one is not there and that place is bare breast (not her hair, hand or arm), it is reported as missing, and
    the picture is made again: painting a new one there was tried and put it on the edge of Monika's breast and on
    Yuri's arm (a turned body does not show where it should be). Returns the new rgb, the number of nipples painted,
    a note in words, and the sides found missing."""
    from PIL import Image
    from scipy import ndimage
    ref = NIPPLE.get(woman)
    if ref is None:
        return rgb, 0, "", []
    chest, w, nips = find_nipples(rgb, alpha)
    if chest is None or not w:
        return rgb, 0, "nipples not checked (her shoulders or face were not found)", []
    pose, hidden, _ = _pose_class(np.asarray(rgb, np.uint8), alpha)
    turning = pose.startswith(("three-quarter", "side"))
    back = pose == "back"
    sm, down, across, L, half = chest
    # fainter and fainter: at the faintest one, a pale spot runs into the skin round it and grows too big to count
    # and longer: on a turned body a nipple on the edge of her breast is seen from the side (Sayori, 2026-11-27: 9 times
    # as long as wide), and only her usual place, not shade anywhere under a breast, is searched for one
    faint = [f for red_min in (0.014, 0.011, NIP_RED_LOOSE) for f in find_nipples(rgb, alpha, red_min, 10.0)[2]]
    solid = alpha >= 250
    white = np.where(solid[..., None], rgb, 255.0).clip(0, 255).astype(np.uint8)
    lab = _labels(Image.fromarray(white))
    bare = solid & (lab != 2) & (lab != 0)
    try:
        hands = _hand_points(white)
    except Exception:                                                # noqa: BLE001
        hands = np.zeros((0, 2), np.float32)
    r = ref["tall"] * w / 2                                          # her nipple's half height, px
    out, done, notes, missing = rgb.copy(), 0, [], []
    have = {n["side"]: n for n in nips}
    for side in "LR":
        n = have.get(side)
        if n is None:
            other = have.get("R" if side == "L" else "L")
            u, t = (-other["u"], other["t"]) if other else ((-1 if side == "L" else 1) * ref["u"], ref["t"])
            x = sm[0] + across[0] * u * half + down[0] * t * L
            y = sm[1] + across[1] * u * half + down[1] * t * L
            # on a turned body her nipple is not at the mirror place of the other (Sayori, 2026-11-27: 50 px off)
            near = sorted((f for f in faint if f["side"] == side and np.hypot(f["x"] - x, f["y"] - y) < max(3 * r, 0.6 * half)),
                          key=lambda f: np.hypot(f["x"] - x, f["y"] - y))
            if near:
                n = near[0]
            else:
                yi, xi = int(round(y)), int(round(x))
                ok = 0 <= yi < bare.shape[0] and 0 <= xi < bare.shape[1] and                     bare[max(yi - int(r), 0):yi + int(r) + 1, max(xi - int(r), 0):xi + int(r) + 1].all() and                     not np.isin(lab[max(yi - int(r), 0):yi + int(r) + 1, max(xi - int(r), 0):xi + int(r) + 1],
                                (14, 15)).any()
                if ok and not (len(hands) and np.hypot(hands[:, 0] - x, hands[:, 1] - y).min() < 0.45 * w):
                    side_name = "left" if side == "L" else "right"
                    if back:
                        notes.append("the %s nipple may not show from behind" % side_name)
                    elif turning and hidden and ("picture " + side_name) == hidden:
                        notes.append("the %s nipple sits on the turned-away breast and may not show" % side_name)
                    else:
                        missing.append(side_name)
                continue                       # not painted: where it should be cannot be told on a turned body
        cur, want = np.asarray(n["ratio"], np.float32), np.asarray(ref["ratio"], np.float32)
        size_ok = abs(n["tall"] / ref["tall"] - 1) < NIP_SIZE_OK
        if size_ok and np.abs(cur - want).max() < NIP_COLOUR_OK:
            continue
        yy, xx = np.mgrid[:alpha.shape[0], :alpha.shape[1]]
        narrow = float(np.clip(n["wide"] / max(n["tall"], 1e-6), 0.4, 1.0))
        dv = ((xx - n["x"]) * down[0] + (yy - n["y"]) * down[1]) / r
        du = ((xx - n["x"]) * across[0] + (yy - n["y"]) * across[1]) / (r * narrow)
        d = np.hypot(du, dv)
        disc = (np.clip(1.3 - d, 0, 1) ** 1.5 * bare)[..., None]       # soft edge from 0.3 past her size
        # inside the disc the nipple's own spot (darker middle) is kept as shading: only the colour moves
        gain = want / np.maximum(cur, 0.3)
        out = out * (1 + (gain[None, None, :] - 1) * disc)
        done += 1
        notes.append("%s nipple %s" % ("left" if side == "L" else "right",
                                       "made her size" if not size_ok else "given her colour"))
    return out.clip(0, 255), done, "; ".join(notes), missing


def heal(rgb, guide, band):
    """Blends a band of the picture seamlessly, the way Photoshop's healing brush does (user, 2026-11-26: "Photoshop
    has this blend or band-aid tool that takes a seam and blends it smoothly between the two parts"): inside the band
    the picture takes the fine detail (the gradients) of guide, and its colours are fitted to the picture all round the
    band, so there is no edge on either side. This is Poisson image editing (Perez, Gangnet and Blake, 2003), done by
    OpenCV's seamlessClone; Georgiev's paper on the healing brush describes the same idea. rgb and guide are (h, w, 3)
    floats 0-255 of the same size, band a bool mask. Returns the new rgb."""
    import cv2
    band = band.copy()
    band[:2] = band[-2:] = False                   # seamlessClone needs the band off the picture's edge
    band[:, :2] = band[:, -2:] = False
    if band.sum() < 10:
        return rgb
    ys, xs = np.nonzero(band)
    # the band's box is placed at this middle point: with this rounding a picture healed into itself does not move
    at = (int((xs.min() + xs.max() + 1) // 2), int((ys.min() + ys.max() + 1) // 2))
    src = cv2.cvtColor(np.clip(guide, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR)
    dst = cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR)
    out = cv2.seamlessClone(src, dst, (band * 255).astype(np.uint8), at, cv2.NORMAL_CLONE)
    return cv2.cvtColor(out, cv2.COLOR_BGR2RGB).astype(np.float32)


# ---- the kept-hands repair: her copy-from picture's hand put back on her new body (user, 2026-11-28) ----------------------
# Rule C4 (Q204 = 1): Qwen generates her hands as part of her full body, 1.10 times their old size. Rule E14: hand pose
# and quality are tested, and a failed hand is repaired or regenerated by a set process; the user: "The kept hands
# option is a repair". Her hands in the copy-from pictures are the bigger ones made after Sayori's "baby hands" (Q179, Q180).
# kept_hands finds each fall-photo hand, cut where her shown hand begins; join_hands puts it on her new body with a
# short strip of forearm beside the wrist (the overlap) given exactly the wrist's width, blended from her old wrist skin
# into her new arm and healed (Q197's words: "Let the arm wrist and hand wrist slightly overlap, keeping exact same
# width and then blend"). Built and tested as the default on 2026-11-28 (logs/ddlc_nude_redo/models/kept_hands_sheet.jpg:
# a thin light ring still shows at the join). No hand check calls it yet.
HAND_SURE = 0.5            # a hand counts when the pose finder is this sure of its wrist and middle knuckle
HAND_GROW = 0.22           # the hand's points lie down the middle of her fingers: grown this share of her palm length
HAND_OVERLAP = 0.35        # the overlap strip reaches this share of her palm length up her forearm from the wrist
HAND_SKIN = 40             # in the overlap, a fall pixel this close (0-255, each colour) to her wrist skin is her skin
HAND_REACH = 1.1           # her hand is the skin within this share of her palm length round the finder's points (a
                           # thumb tip or a fingertip the points miss)
HAND_HUE = 0.045           # ... skin: a pixel whose colour share (r and g of r+g+b) is this close to her face skin's
HAND_SHOWN = 0.6           # a hand counts only when this share of the middle of it is skin: Sayori's hand on her hip
                           # is inside her hoodie sleeve in the copy-from picture, and was pasted on as blue cloth (2026-11-28)


def kept_hands(white, solid):
    """Her hands as the copy-from picture has them, cut at the wrist: a list of dicts, one per hand the pose finder is sure
    of - hand (bool mask, her hand from the wrist line out), overlap (bool mask, the strip of forearm next to the wrist,
    exactly as wide as her wrist), along (per pixel: how far up her forearm from the wrist, as a share of the overlap's
    length; 0 at the wrist) and width (her wrist width, px). white is her RGB on white, solid her see-through mask
    inverted. Empty when no hand is found."""
    import cv2
    from scipy import ndimage
    ppl = _people(white)
    p = _face_points(white)
    if ppl is None or not len(ppl) or p is None:
        return []
    from scipy import ndimage as _nd
    face = _nd.binary_erosion(_face_shape(solid.shape, p), iterations=4) & solid
    if face.sum() < 50:
        return []
    wf = white.astype(np.float32)
    share = wf[..., :2] / np.maximum(wf.sum(-1, keepdims=True), 1)
    skin_share = np.median(share[face], 0)
    skinlike = solid & (np.abs(share - skin_share).max(-1) <= HAND_HUE) & (wf.sum(-1) > 150) & ~face
    q = max(ppl, key=lambda q: abs(q[2][0] - q[5][0]) + abs(q[8][1] - q[2][1]))
    h, w = solid.shape
    yy, xx = np.mgrid[:h, :w].astype(np.float32)
    out = []
    for pts in (q[92:113], q[113:134]):
        if min(pts[0][2], pts[9][2]) < HAND_SURE:
            continue
        wrist, knuckle = pts[0][:2], pts[9][:2]
        palm = float(np.hypot(*(knuckle - wrist)))
        if palm < 6:
            continue
        u = (knuckle - wrist) / palm                         # towards her fingers
        v = np.array([-u[1], u[0]], np.float32)              # across her wrist
        sure = pts[pts[:, 2] >= 0.3][:, :2]
        hull = np.zeros((h, w), np.uint8)
        cv2.fillConvexPoly(hull, cv2.convexHull(sure.round().astype(np.int32)), 1)
        core = ndimage.binary_dilation(hull > 0, iterations=max(2, int(round(HAND_GROW * palm))))
        if (core & skinlike).sum() < HAND_SHOWN * (core & solid).sum():
            continue                                           # her hand is hidden (in a sleeve, a pocket)
        near = ndimage.binary_dilation(hull > 0, iterations=max(3, int(round(HAND_REACH * palm))))
        a_ = (xx - wrist[0]) * u[0] + (yy - wrist[1]) * u[1]   # along her arm, + towards her fingers
        c_ = (xx - wrist[0]) * v[0] + (yy - wrist[1]) * v[1]   # across her wrist
        # only her skin, joined to the finder's points, with its rim trimmed by a pixel: the grown points alone took
        # Yuri's cardigan cuff and the dark fringe round her fingers (2026-11-28)
        hand = ndimage.binary_closing(near & skinlike & (a_ >= 0), iterations=2) & solid & (a_ >= 0)
        lab, _ = ndimage.label(hand)
        ks = np.unique(lab[core & hand])
        if not len(ks):
            continue
        hand = ndimage.binary_erosion(np.isin(lab, ks[ks > 0]), iterations=1)
        # where her shown hand begins: her wrist may be inside a cuff (Natsuki's denim jacket: 8 px of skin on the
        # finder's wrist line), so the join is moved out to the first place her hand is half as wide as it gets
        steps = np.arange(0, max(int(0.6 * palm), 2))
        widths = np.array([(hand & (a_ >= t) & (a_ < t + 1)).sum() for t in steps], np.float32)
        if widths.max() < 3:
            continue
        a0 = float(steps[np.argmax(widths >= 0.5 * widths.max())])
        hand &= a_ >= a0
        a_ = a_ - a0                                           # 0 now at the join
        line = hand & (a_ < 2)                                 # her wrist line (the join)
        if line.sum() < 3:
            continue
        lo, hi = float(c_[line].min()), float(c_[line].max())
        length = HAND_OVERLAP * palm
        overlap = (a_ < 0) & (a_ >= -length) & (c_ >= lo) & (c_ <= hi)
        # the far end of the strip, wider than her wrist: how wide her new arm is where the strip ends
        far = (a_ <= -0.85 * length) & (a_ >= -length) & (c_ >= lo - 0.5 * palm) & (c_ <= hi + 0.5 * palm)
        out.append(dict(hand=hand, overlap=overlap, along=np.clip(-a_ / length, 0, 1), width=hi - lo + 1,
                        wrist=line, far=far, far_rows=max(0.15 * length, 1.0)))
    return out


def join_hands(rgb, alpha, fall_rgb, fall_alpha, hands):
    """Puts her copy-from picture's hands (kept_hands) on her new body: the hand is the copy-from picture's; in the overlap strip her
    outline is exactly her wrist's width and her colour goes from her old wrist skin (at the wrist) to her new arm (at
    the far end); then the wrist, the strip and a little past it are healed. Returns rgb, alpha and a note."""
    from scipy import ndimage
    notes = []
    for hd in hands:
        hand, ov, t = hd["hand"], hd["overlap"], hd["along"]
        arm = float((hd["far"] & (alpha >= 128)).sum()) / hd["far_rows"]   # her new arm's width there, px
        # her hand in her new skin's tone (one skin from face to fingertips): the copy-from picture's colours scaled by her
        # new arm's skin over her old wrist skin (Natsuki's kept hand was browner than her new arm, 2026-11-28)
        new_skin = rgb[hd["far"] & (alpha >= 250)]
        gain = np.ones(3, np.float32)
        if len(new_skin) >= 10:
            gain = np.clip(np.median(new_skin, 0) / np.maximum(np.median(fall_rgb[hd["wrist"]], 0), 1), 0.7, 1.4)
        fall_rgb = fall_rgb.copy()
        fall_rgb[hand | ov] = (fall_rgb[hand | ov] * gain).clip(0, 255)
        rgb[hand] = fall_rgb[hand]
        alpha[hand] = fall_alpha[hand]
        skin = fall_rgb[hd["wrist"]].mean(0)
        own = ov & (np.abs(fall_rgb - skin).max(-1) <= HAND_SKIN) & (fall_alpha >= 128)
        wt = np.where(own, 1 - t, 0.0)[..., None]
        guide = rgb.copy()
        guide[ov] = (fall_rgb * wt + rgb * (1 - wt))[ov]
        alpha[ov] = 255.0                                      # her forearm here: exactly her wrist's width
        zone = ndimage.binary_dilation(ov | hd["wrist"], iterations=4) & (alpha >= 128)
        rgb = heal(rgb, guide, zone)
        notes.append("hand kept: wrist %d px wide, her new arm %d px where the overlap ends, colour x%.2g/%.2g/%.2g"
                     % (hd["width"], arm, *gain))
    return rgb, alpha, "; ".join(notes)


FACE_LIKE_MODEL = "w600k_r50.onnx"   # insightface's face recogniser (buffalo_l), already in models/insightface


def face_likeness(a_rgb8, b_rgb8):
    """How alike the biggest face in two RGB pictures is: the cosine of insightface's face fingerprints (1 = the same
    picture; the same person usually 0.5 and up). None when a face is missing in either."""
    import cv2
    from insightface.model_zoo import get_model
    from insightface.utils import face_align
    if len(_FACE) < 2:
        _faces(a_rgb8[:8, :8])                              # makes the finder first
        rec = get_model(os.path.join(REPO, "models", "insightface", "models", "buffalo_l", FACE_LIKE_MODEL),
                        providers=["CPUExecutionProvider"])
        rec.prepare(ctx_id=-1)
        _FACE.append(rec)
    out = []
    for rgb8 in (a_rgb8, b_rgb8):
        found = _FACE[0].det_model.detect(cv2.cvtColor(rgb8, cv2.COLOR_RGB2BGR), max_num=0, metric="default")
        boxes, kps = found
        if boxes is None or len(boxes) == 0 or kps is None:
            return None
        i = int(np.argmax((boxes[:, 2] - boxes[:, 0]) * (boxes[:, 3] - boxes[:, 1])))
        crop = face_align.norm_crop(cv2.cvtColor(rgb8, cv2.COLOR_RGB2BGR), kps[i])
        e = _FACE[1].get_feat(crop).ravel()
        out.append(e / np.linalg.norm(e))
    return float(out[0] @ out[1])


def skin_step(rgb, alpha):
    """How different in colour her body is from her face: the largest difference of one colour's share of
    red + green + blue between her face (its skin without eyes, brows, nose and mouth) and her upper chest (from a
    third of a face width under her chin, past the natural shade there, down to one and a quarter). 0 = the same
    colour. Only the colour is compared, not the brightness (the first no-clothes set had a yellow-white body under a
    pink face, 2026-11-26). 0 with no face."""
    from PIL import Image
    solid = alpha >= 250
    white = np.where(solid[..., None], rgb, 255.0).clip(0, 255).astype(np.uint8)
    p = _face_points(white)
    if p is None:
        return 0.0
    lab = _labels(Image.fromarray(white))
    skin = solid & np.isin(lab, SKIN_PARTS)
    bare = solid & (lab != 2) & (lab != 0) | skin
    w = _face_width(p)
    yy, xx = np.mgrid[:solid.shape[0], :solid.shape[1]]
    face = skin & _cheeks(p, solid.shape)
    chest = bare & ~kept_head(solid.shape, p) & (yy > p[0][1] + w / 3) & (yy < p[0][1] + 1.25 * w) &         (np.abs(xx - p[0][0]) < 0.8 * w)
    if face.sum() < _a(100) or chest.sum() < _a(100):
        return 0.0
    share = lambda c: c / max(float(c.sum()), 1.0)
    base = share(_base_skin(rgb, face))
    # what is plainly not skin is left out (Sayori's red uniform ribbon hangs on her upper chest, 2026-11-27: it moved
    # the middle colour 0.018 with no seam to be seen); a seam is a slight change of colour, far less than this
    own = np.abs(rgb / np.maximum(rgb.sum(-1, keepdims=True), 1.0) - base).max(-1) < SEAM_NOT_SKIN
    if (chest & own).sum() >= _a(100):
        chest &= own
    return float(np.abs(base - share(np.median(rgb[chest], 0))).max())


def _eye_bands(p, shape):
    """For each eye: the band under her lower lid (where a bag shows) and her cheek just below it."""
    yy, xx = np.mgrid[:shape[0], :shape[1]]
    out = []
    for idx in (range(33, 43), range(87, 97)):
        e = p[list(idx)]
        x0, x1, lid = e[:, 0].min(), e[:, 0].max(), e[:, 1].max()
        ew = max(x1 - x0, 4.0)
        cx = (x0 + x1) / 2
        across = np.abs(xx - cx) < 0.6 * ew
        band = across & (yy > lid + 0.06 * ew) & (yy < lid + 0.42 * ew)
        cheek = across & (yy > lid + 0.6 * ew) & (yy < lid + 0.9 * ew)
        out.append((band, cheek, cx, lid, ew))
    return out


def eye_bags(rgba):
    """How dark the skin under her eyes is beside her cheek below it (0-255, the darker eye), or 0 with no face.
    User, 2026-11-26: "create a check for bags under eyes - some photo eyes are beautiful, then most photos have
    bags under eyes"."""
    a = np.asarray(rgba, np.float32)
    white = np.where(a[..., 3:] >= 128, a[..., :3], 255).clip(0, 255).astype(np.uint8)
    p = _face_points(white)
    if p is None:
        return 0.0
    l = a[..., :3] @ np.array([0.299, 0.587, 0.114], np.float32)
    return max(float(np.median(l[c]) - np.median(l[b])) for b, c, *_ in _eye_bands(p, l.shape) if b.any() and c.any())


def nudge_eyes(rgba, grow, down):
    """Nudges her eyes with a smooth warp, like Photoshop's liquify: grow makes them bigger (1 = as they are), down
    moves them lower by that share of her face height (brows to chin); her brows stay. Guided by the face finder's
    eye points. Returns the new rgba."""
    import cv2
    a = np.asarray(rgba, np.float32)
    white = np.where(a[..., 3:] >= 128, a[..., :3], 255).clip(0, 255).astype(np.uint8)
    p = _face_points(white)
    if p is None:
        return a
    h, w = a.shape[:2]
    yy, xx = np.mgrid[:h, :w].astype(np.float32)
    sx, sy = xx.copy(), yy.copy()
    face_h = float(p[0][1] - p[43:52, 1].min())
    for idx in (range(33, 43), range(87, 97)):
        e = p[list(idx)]
        c = e.mean(0)
        r = np.hypot(xx - c[0], yy - c[1])
        wgt = np.clip(1 - (r / float(np.ptp(e[:, 0]))) ** 2, 0, 1) ** 2
        k = 1 + (grow - 1) * wgt
        sx = c[0] + (sx - c[0]) / k
        sy = c[1] + (sy - c[1]) / k - down * face_h * wgt
    return cv2.remap(a, sx, sy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


def soften_eye_bags(rgba):
    """Lifts the skin under her eyes toward her cheek where it is darker (EYE_BAG_LIFT of the way) and softens the
    fold line there, so a bag goes and her lower lid and lashes stay. Returns the new rgba and how dark the worse bag
    was before (0 = nothing changed)."""
    from scipy import ndimage
    a = np.asarray(rgba, np.float32).copy()
    before = eye_bags(a)
    if before < EYE_BAG:
        return a, 0.0
    white = np.where(a[..., 3:] >= 128, a[..., :3], 255).clip(0, 255).astype(np.uint8)
    p = _face_points(white)
    rgb = a[..., :3]
    l = rgb @ np.array([0.299, 0.587, 0.114], np.float32)
    yy, xx = np.mgrid[:l.shape[0], :l.shape[1]]
    for band, cheek, cx, lid, ew in _eye_bands(p, l.shape):
        if not band.any() or not cheek.any():
            continue
        ck = np.median(rgb[cheek], 0)
        # a soft oval under the lid: full in its middle, nothing at the lid itself (her lashes stay)
        oval = np.exp(-(((xx - cx) / (0.6 * ew)) ** 2 + ((yy - (lid + 0.28 * ew)) / (0.22 * ew)) ** 2) ** 2)
        oval *= (yy > lid + 0.04 * ew)
        smooth = np.dstack([ndimage.gaussian_filter(rgb[..., c], max(1.0, ew * 0.05)) for c in range(3)])
        detail = rgb - smooth
        lifted = smooth + (ck - smooth) * EYE_BAG_LIFT * (l < np.median(l[cheek]))[..., None] + detail * 0.5
        rgb = rgb + (lifted - rgb) * oval[..., None]
    a[..., :3] = rgb.clip(0, 255)
    return a, before


def stray_hair(rgb, alpha, inside):
    """Body hair where none belongs: pixels the clothing model calls hair, darker than her skin, in a patch not joined
    to the hair of her head and lying on her body (most of a thin ring round it is her, not hair and not background:
    the end of a ponytail that hangs behind her arm looks cut off from her hair too, but has the background round it;
    her body is not taken from the clothing model's skin parts, which call her buttocks background), that lie outside her
    pubic area - or anywhere from her waist down when she is seen from behind (her right shoulder and right hip on the right of the
    picture). Returns the pixel count and a note in words.
    User, 2026-11-26: "make sure there's a check to insure that pubic hairs are not placed in the wrong area"
    (Yuri's title picture had a tuft between her buttocks)."""
    from PIL import Image
    from scipy import ndimage
    solid = alpha >= 250
    white = np.where(solid[..., None], rgb, 255.0).clip(0, 255).astype(np.uint8)
    p = _face_points(white)
    lab = _labels(Image.fromarray(white))
    hair = solid & (lab == 2)
    parts, n = ndimage.label(hair)
    if not n:
        return 0, ""
    head = np.zeros(hair.shape, bool)
    if p is not None:
        w = _face_width(p)
        yy, xx = np.mgrid[:hair.shape[0], :hair.shape[1]]
        near = np.hypot(xx - p[:, 0].mean(), yy - p[:, 1].mean()) < 1.2 * w
        head = np.isin(parts, np.unique(parts[near & hair]))
        # a lock that passes behind her arm or hand is still her head hair: hair across a gap of up to HAIR_GAP px
        joined = ndimage.binary_propagation(head, mask=ndimage.binary_dilation(hair, iterations=_p(HAIR_GAP)))
        head = hair & joined
    l = rgb @ np.array([0.299, 0.587, 0.114], np.float32)
    skin = solid & np.isin(lab, SKIN_PARTS)
    sk = float(np.median(l[skin])) if skin.sum() > 100 else 200.0
    loose = hair & ~head & inside & (l < sk - HAIR_DROP)
    lp, ln = ndimage.label(loose)
    for i in range(1, ln + 1):
        m = lp == i
        ring = ndimage.binary_dilation(m, iterations=_p(6)) & ~ndimage.binary_dilation(m, iterations=_p(2))
        if (ring & solid & ~hair).sum() < ON_SKIN * ring.sum():
            loose &= ~m                                      # not lying on her body: a lock of her head hair
    if loose.sum() < _a(STRAY_HAIR_PX):
        return 0, ""
    allowed, view = np.zeros(hair.shape, bool), "no body found"
    people = _people(white)
    for q in (people if people is not None else []):
        rs, ls, rh, lh = q[2], q[5], q[8], q[11]
        if min(rh[2], lh[2]) < 0.3:
            continue
        back = (rh[0] > lh[0]) and (rs[2] < 0.3 or ls[2] < 0.3 or rs[0] > ls[0])
        view = "seen from behind" if back else "seen from the front"
        frame = _hip_frame(q, hair.shape, alpha)
        if frame is None:
            continue
        d, su, sv, _, _ = frame
        if not back:
            allowed |= (np.abs(su) < 0.5) & (sv > -0.15) & (sv < 1.0)
        allowed |= sv < -0.3             # above her waist: her long head hair lies there, and no body hair belongs
    bad = int((loose & ~allowed).sum())
    return (bad, "%d px of body hair where none belongs (%s)" % (bad, view)) if bad >= _a(STRAY_HAIR_PX) else (0, "")


def clothes_left(rgb, alpha, inside, ribbon=False):
    """Pixels of clothes left on her new body: the clothing model calls them clothes (top, skirt, trousers, dress,
    belt, scarf) and their colour is not her skin's (CLOTHES_NOT_SKIN from the middle colour of her bare skin).
    The colour test matters: on a bare body the model calls some hip skin clothes, and her pubic hair, which has her
    head hair's colour, so pixels of that colour do not count either. A cloth of her skin's own colour (a cream
    sweater) or of her hair's is not caught by it. Bits of odd colour inside her hair are not counted: that test also
    counted Monika's white hair ribbon (2026-11-26). With ribbon (a woman in RIBBON), her uniform's ribbon at her throat
    is not counted: cloth within RIBBON_REACH shoulder widths of the bottom of her neck."""
    from PIL import Image
    solid = alpha >= 250
    white = np.where(solid[..., None], rgb, 255.0).clip(0, 255).astype(np.uint8)
    lab = _labels(Image.fromarray(white))
    skin = solid & np.isin(lab, SKIN_PARTS)
    if skin.sum() < 100:
        return 0
    share = rgb / np.maximum(rgb.sum(-1, keepdims=True), 1.0)
    far = np.abs(share - np.median(share[skin], 0)).max(-1) > CLOTHES_NOT_SKIN
    hair = solid & (lab == 2)
    if hair.sum() > 100:                 # her pubic hair has her head hair's colour, and the model calls it clothes
        # the model also labels part of her hair "clothes" on a big hairstyle (Yuri's left hair mass, 2026-12-09): any
        # colour near her hair's own is left out, whatever the label
        hp = np.median(share[hair], 0)
        far &= ~(np.abs(share - hp).max(-1) < CLOTHES_NOT_SKIN * 2.5)
    from scipy import ndimage
    # only on her body below her neck, and not between her legs: Monika's white hair bow and the shade of her vulva
    # were counted as cloth (ashamed, 2026-11-27); groin_look looks after her groin
    people = _people(white)
    for q in (people if people is not None else []):
        if q[1][2] >= 0.3:
            far &= np.arange(far.shape[0])[:, None] > q[1][1]
            if ribbon:
                yy, xx = np.mgrid[:far.shape[0], :far.shape[1]]
                frame0 = _hip_frame(q, far.shape, alpha)
                torso = frame0[0] / HIP_PER_TORSO if frame0 is not None else 0.0
                sw = max(float(np.hypot(*(q[2][:2] - q[5][:2]))), SHOULDER_PER_TORSO * torso)
                far &= np.hypot(xx - q[1][0], yy - q[1][1]) > RIBBON_REACH * sw
        frame = _hip_frame(q, far.shape, alpha)
        if frame is not None:
            far &= ~((np.abs(frame[1]) < 0.3) & (frame[2] > 0.05) & (frame[2] < 1.2))
    # thin lines are left out: a hair ribbon hanging over her hair (Monika's) and the soft rim of her pubic hair are
    # a few pixels wide, cloth left on her is a patch
    return int(ndimage.binary_opening(solid & inside & np.isin(lab, (4, 5, 6, 7, 8, 17)) & far, iterations=_p(2)).sum())


def trim_side_hair(rgba, keep=SIDE_HAIR_KEEP):
    """Trims her hair on the left of the picture back to a little past her left cheekbone (keep: a share of her face
    width), between her eyes and her chin, the repair tried before a picture is made again for side hair that looks like
    a wig. The new edge is soft and a little uneven, like hair ends, not a straight cut. Returns the new rgba and the
    pixels taken away."""
    from PIL import Image
    from scipy import ndimage
    a = np.asarray(rgba, np.float32).copy()
    solid = a[..., 3] >= 128
    white = np.where(solid[..., None], a[..., :3], 255).clip(0, 255).astype(np.uint8)
    p = _face_points(white)
    if p is None:
        return a, 0
    outline, nose = p[JAW_ORDER], p[72:87].mean(0)
    eye_y, nose_y = float(p[33:43, 1].mean()), float(p[72:87, 1].max())
    cheek = outline[(outline[:, 1] >= eye_y) & (outline[:, 1] <= nose_y) & (outline[:, 0] < nose[0])]
    if not len(cheek):
        return a, 0
    w = _face_width(p)
    h, wd = solid.shape
    rng = np.random.default_rng(int(w * 100))
    # an uneven line: hair ends are not all the same length
    jag = ndimage.gaussian_filter1d(rng.standard_normal(h), 2.0) * 0.02 * w
    edge = float(cheek[:, 0].min()) - keep * w + jag
    rows = (np.arange(h) >= eye_y) & (np.arange(h) <= float(p[0][1]))
    hair = solid & (_labels(Image.fromarray(white)) == 2)
    cut = hair & rows[:, None] & (np.arange(wd)[None, :] < edge[:, None])
    if cut.sum() < 30:
        return a, 0
    a[..., 3] *= 1 - ndimage.gaussian_filter(cut.astype(np.float32), 1.2).clip(0, 1)
    return a, int(cut.sum())


def paint_odd_bits(rgb, alpha, inside):
    """Paints over small bright bits of colour that are neither her hair's nor her skin's, on her new body and hair:
    the editor kept adding little green and purple bobbles beside Natsuki's and Sayori's hair (once a peach), even
    with "earrings, jewelry, fruit" in the don't-want words (2026-11-26). A bit is strongly coloured (ODD_SAT), of
    another hue than her hair and her skin (ODD_HUE; judged by hue, the dark strands of her own hair are left alone),
    and smaller than ODD_PX; it is filled from the hair and skin
    around it (OpenCV inpaint), or, on the edge of her outline, taken away (made see-through), with the pale part of
    the bobble joined to it (ODD_GROW). Pale and white things on their own are left alone (Monika's white hair ribbon).
    Returns the new rgb, the new alpha and the pixels taken away or painted."""
    import cv2
    from PIL import Image
    from scipy import ndimage
    solid = alpha >= 128
    white = np.where(solid[..., None], rgb, 255.0).clip(0, 255).astype(np.uint8)
    lab = _labels(Image.fromarray(white))
    hair, skin = solid & (lab == 2), solid & np.isin(lab, SKIN_PARTS)
    if hair.sum() < 100 or skin.sum() < 100:
        return rgb, alpha, 0
    hsv = cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
    hue = hsv[..., 0] * 2.0                                         # degrees round the colour wheel
    def apart(h0):                                                  # how far round the wheel from h0
        d = np.abs(hue - h0) % 360
        return np.minimum(d, 360 - d)
    mid = lambda m: float(np.degrees(np.arctan2(np.sin(np.radians(hue[m])).mean(), np.cos(np.radians(hue[m])).mean())) % 360)
    # by hue, not by shade: the dark strands of her own hair and her pubic hair have her hair's hue
    far = (apart(mid(hair)) > ODD_HUE) & (apart(mid(skin)) > ODD_HUE)
    odd = solid & inside & far & (hsv[..., 1] / 255.0 > ODD_SAT) & (hsv[..., 2] / 255.0 > 0.25)
    parts, n = ndimage.label(odd)
    bits = np.zeros_like(odd)
    for i in range(1, n + 1):
        m = parts == i
        if 4 <= m.sum() <= ODD_PX:
            bits |= m
    if not bits.any():
        return rgb, alpha, 0
    # the whole bobble: what joins the coloured bit and is neither her hair nor her skin (its pale part)
    near = ndimage.binary_dilation(bits, iterations=ODD_GROW) & solid & ~hair & ~skin
    whole = ndimage.binary_propagation(bits, mask=bits | near)
    zone = ndimage.binary_dilation(whole, iterations=3) & solid
    out, a = rgb.copy(), alpha.copy()
    parts, n = ndimage.label(zone)
    edge = ndimage.binary_dilation(~solid, iterations=3)
    bgr = cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR)
    filled = cv2.cvtColor(cv2.inpaint(bgr, zone.astype(np.uint8) * 255, 5, cv2.INPAINT_TELEA),
                          cv2.COLOR_BGR2RGB).astype(np.float32)
    for i in range(1, n + 1):
        m = parts == i
        if (m & edge).any():
            a = np.where(m, 0.0, a)          # on the edge of her outline: the bobble is taken away
        else:
            out[m] = filled[m]               # inside her: painted over with the hair or skin round it
    return out, a, int(whole.sum())


def natsuki_head(rgb, alpha):
    """Part of Natsuki's own check (Fashion Nude Rulebook rule E16; her measured head: rule C11; numbers NAT_HEAD,
    playbook section 6, check 11): her eyebrows in their place, her hair clip and her pigtail are there and are hers.
    rgb is H x W x 3, alpha H x W (0-255). Face points: insightface's 106 (43-51 and 97-105 her eyebrows, 0-32 her
    face outline) and its 5 (eyes, nose tip). Her hair: the clothing model's hair part. Returns (a note in words, the
    fault in words or "")."""
    from PIL import Image
    from scipy import ndimage
    solid = alpha >= 128
    white = np.where(solid[..., None], rgb, 255.0).clip(0, 255).astype(np.uint8)
    faces = [f for f in _faces(white) if float(np.hypot(*(f.landmark_2e_106[1] - f.landmark_2e_106[17]))) >= 40]
    if not faces:
        return "not checked (no face found)", ""
    f = max(faces, key=lambda f: float(np.hypot(*(f.landmark_2e_106[1] - f.landmark_2e_106[17]))))
    p, k = f.landmark_2e_106, f.kps
    fw = _face_width(p)
    h, w = alpha.shape
    yy, xx = np.mgrid[:h, :w]
    eyes_y, mid_x = (k[0][1] + k[1][1]) / 2, (k[0][0] + k[1][0]) / 2
    turn = (k[2][0] - mid_x) / max(float(np.hypot(*(k[1] - k[0]))), 1.0)
    chin_y = p[0][1]
    lab = _labels(Image.fromarray(white))
    hair = (lab == 2) & solid
    R, G, B = (white[..., i].astype(int) for i in range(3))
    mx, mn = np.maximum(np.maximum(R, G), B), np.minimum(np.minimum(R, G), B)
    red = (R == mx) & (R > 90) & ((mx - mn) > 0.5 * mx) & solid
    acc = red & ndimage.binary_dilation(hair, iterations=max(3, int(round(0.06 * fw)))) & (yy < eyes_y)
    c = NAT_HEAD
    notes, faults = [], []
    # her eyebrows' place (picture left: points 43-51; picture right: 97-105); their colour is the eyebrow check's
    for side, idx in (("picture-left", slice(43, 52)), ("picture-right", slice(97, 106))):
        up = (eyes_y - p[idx][:, 1].mean()) / fw
        notes.append("%s brow %.2g above her eyes" % (side, up))
        if not c["brow_up"][0] <= up <= c["brow_up"][1]:
            faults.append("her %s eyebrow sits %.2g face widths above her eyes (%.2g to %.2g)" % ((side, up) + c["brow_up"]))
    # the red pieces near her hair above her eyes: the clip (on her fringe, near her eyes' middle) and the ribbon
    # (further out, at the top of her pigtail); pieces close to the biggest on that side count as one
    parts, n = ndimage.label(acc)
    pieces = [(parts == i) for i in range(1, n + 1)]
    cents = [ndimage.center_of_mass(q) for q in pieces]

    def group(sel):
        idx = [i for i in range(n) if sel(abs(cents[i][1] - mid_x) / fw)]
        if not idx:
            return None
        big = max(idx, key=lambda i: pieces[i].sum())
        return np.any([pieces[i] for i in idx if np.hypot(cents[i][0] - cents[big][0],
                                                          cents[i][1] - cents[big][1]) / fw <= c["join"]], 0)
    clip, ribbon = group(lambda d: d <= c["near"]), group(lambda d: d > c["near"])
    if clip is None or clip.sum() / fw ** 2 < c["clip_least"]:
        faults.append("no red hair clip on her fringe")
        notes.append("clip: none")
    else:
        ys, xs = np.nonzero(clip)
        fill = clip.sum() / float((xs.max() - xs.min() + 1) * (ys.max() - ys.min() + 1))
        notes.append("clip %.3f face widths squared, filling %.0f%% of its box" % (clip.sum() / fw ** 2, fill * 100))
        if fill > c["clip_fill_most"]:
            faults.append("her hair clip is a solid red patch (%.0f%% of its box), not two crossed bars (at most %.0f%%)"
                          % (fill * 100, c["clip_fill_most"] * 100))
    # her ribbon and her pigtail: her hair above her chin reaching out past her face outline, on the side it reaches
    # furthest
    if abs(turn) <= c["turn_most"]:
        if ribbon is None or ribbon.sum() / fw ** 2 < c["ribbon_least"]:
            faults.append("no red ribbon on her pigtail")
            notes.append("ribbon: none")
        else:
            notes.append("ribbon %.3f face widths squared" % (ribbon.sum() / fw ** 2))
        fl, fr = p[0:33, 0].min(), p[0:33, 0].max()
        cols = np.nonzero((hair & (yy < chin_y)).any(0))[0]
        reach = max((fl - cols.min()) / fw, (cols.max() - fr) / fw) if len(cols) else 0.0
        notes.append("pigtail reaches %.2g past her face" % reach)
        if reach < c["pig_reach_least"]:
            faults.append("no pigtail: her hair reaches %.2g face widths past her face (at least %.2g)"
                          % (reach, c["pig_reach_least"]))
    else:
        notes.append("ribbon and pigtail not judged (head turned %.2g)" % turn)
    return "; ".join(notes), "; ".join(faults)


def eyebrow_colours(rgb, alpha):
    """Each eyebrow's colour, for the eyebrow check (Fashion Nude Rulebook rule E18; numbers BROW_*, playbook section
    6, check 2). rgb is H x W x 3, alpha H x W (0-255). Per eye (insightface's 5 points), above it and near the face
    finder's eyebrow points (106 points: 43-51 and 97-105), the pixels at least BROW_DARKER darker (Lab L) than her skin
    round her eyes are taken, outside her hair (the clothing model's hair part). Pieces reaching within BROW_EYE of the
    eye's middle are her eye and eyelashes; the widest thin piece left is her eyebrow, its colour the middle of its
    darker half. Returns {"picture-left": (L, (R, G, B)) or None, "picture-right": ...}, or None when no face is
    found."""
    from PIL import Image
    from scipy import ndimage
    import cv2
    solid = alpha >= 128
    white = np.where(solid[..., None], rgb, 255.0).clip(0, 255).astype(np.uint8)
    faces = [f for f in _faces(white) if float(np.hypot(*(f.landmark_2e_106[1] - f.landmark_2e_106[17]))) >= 40]
    if faces:
        f = max(faces, key=lambda f: float(np.hypot(*(f.landmark_2e_106[1] - f.landmark_2e_106[17]))))
        p, k = np.asarray(f.landmark_2e_106, np.float64), f.kps
    else:
        p = _face_points(white)                                  # the pose finder's fallback face
        k = None
    if p is None:
        return None
    fw = _face_width(p)
    h, w = alpha.shape
    lab = _labels(Image.fromarray(white))
    hair, skin = (lab == 2) & solid, (lab == 11) & solid
    L = cv2.cvtColor(white, cv2.COLOR_RGB2LAB)[..., 0].astype(np.float32) * (100.0 / 255.0)
    out = {}
    for side, idx in (("picture-left", slice(43, 52)), ("picture-right", slice(97, 106))):
        P = p[idx]
        P = P[np.abs(P).sum(1) > 0]                              # a fallback face fills only part of the slice
        if not len(P):
            out[side] = None
            continue
        ex, ey = (min((k[0], k[1]), key=lambda e: abs(e[0] - P[:, 0].mean())) if k is not None
                  else (float(P[:, 0].mean()), float(P[:, 1].mean() + 0.05 * fw)))
        x0 = int(max(0, min(P[:, 0].min(), ex - 0.2 * fw) - 0.05 * fw))
        x1 = int(min(w, max(P[:, 0].max(), ex + 0.2 * fw) + 0.05 * fw))
        y0, y1 = int(max(0, ey - BROW_LOOK * fw)), int(min(h, ey + 0.02 * fw))
        if x1 - x0 < 4 or y1 - y0 < 4:
            out[side] = None
            continue
        box = (slice(y0, y1), slice(x0, x1))
        sk = skin[box]
        if sk.sum() < 20:
            out[side] = None
            continue
        dark = (L[box] <= np.median(L[box][sk]) - BROW_DARKER) & solid[box]   # her brows are hair-coloured too
        parts, n = ndimage.label(dark)
        best, best_w = None, 0.0
        for i in range(1, n + 1):
            q = parts == i
            ys, xs = np.nonzero(q)
            if np.hypot(xs + x0 - ex, ys + y0 - ey).min() <= BROW_EYE * fw:
                continue                                  # her eye and eyelashes
            pw_, ph_ = (xs.max() - xs.min() + 1) / fw, (ys.max() - ys.min() + 1) / fw
            if pw_ >= BROW_WIDE and ph_ <= BROW_THIN * pw_ and pw_ > best_w:
                best, best_w = q, pw_
        if best is None:
            # no separate brow piece: the darkest fifth of the strip is read instead, so the check still has its target
            lb = L[box][solid[box]]
            if len(lb) < 20:
                out[side] = None
                continue
            edge = np.quantile(lb, 0.2)
            sel = solid[box] & (L[box] <= edge)
            col = np.median(white[box][sel].astype(np.float64), 0)
            out[side] = (float(np.median(L[box][sel])), tuple(int(round(v)) for v in col))
            continue
        lb = L[box][best]
        core = lb <= np.median(lb)
        col = np.median(white[box][best][core].astype(np.float64), 0)
        out[side] = (float(np.median(lb[core])), tuple(int(round(v)) for v in col))
    return out


def brow_range(light):
    """The name of the BROW_RANGES range an eyebrow's lightness (Lab L) falls in, or "none"."""
    for name, lo, hi in BROW_RANGES:
        if lo <= light < hi:
            return name
    return "none"


def eyebrow_check(old_rgb, old_alpha, rgb, alpha):
    """The eyebrow check, all four women (Fashion Nude Rulebook rule E18): each eyebrow's colour range in the
    copy-to picture (rgb, alpha) must be the one it has in the copy-from picture (old_rgb, old_alpha, the same
    size). An eyebrow the finder does not see in one of the two pictures is not judged. Returns (a note in words, the
    fault in words or "")."""
    before, after = eyebrow_colours(old_rgb, old_alpha), eyebrow_colours(rgb, alpha)
    if before is None or after is None:
        return "not judged (no face found in the %s picture)" % ("copy-from" if before is None else "copy-to"), ""
    notes, faults = [], []
    for side in ("picture-left", "picture-right"):
        b, a = before[side], after[side]
        if b is None or a is None:
            notes.append("%s brow not judged (not seen in the %s picture)" % (side, "copy-from" if b is None else "copy-to"))
            continue
        rb, ra = brow_range(b[0]), brow_range(a[0])
        notes.append("%s brow: copy-from %d,%d,%d (L %.0f, %s), copy-to %d,%d,%d (L %.0f, %s)"
                     % ((side,) + b[1] + (b[0], rb) + a[1] + (a[0], ra)))
        if ra != rb:
            faults.append("her %s eyebrow is %s (L %.0f) in the copy-to picture and %s (L %.0f) in the copy-from picture"
                          % (side, ra, a[0], rb, b[0]))
    return "; ".join(notes), "; ".join(faults)


def side_hair_out(rgba):
    """How far her hair stands out past her left cheekbone (on the left of the picture), between her eyes and her
    chin, as a share of her face width: the widest row. The cheekbone's edge is the face outline's leftmost point
    between her eyes and the bottom of her nose. 0 with no face."""
    from PIL import Image
    a = np.asarray(rgba, np.float32)
    solid = a[..., 3] >= 128
    white = np.where(solid[..., None], a[..., :3], 255).clip(0, 255).astype(np.uint8)
    p = _face_points(white)
    if p is None:
        return 0.0
    outline, nose = p[JAW_ORDER], p[72:87].mean(0)
    eye_y, nose_y = float(p[33:43, 1].mean()), float(p[72:87, 1].max())
    cheek = outline[(outline[:, 1] >= eye_y) & (outline[:, 1] <= nose_y) & (outline[:, 0] < nose[0])]
    if not len(cheek):
        return 0.0
    edge_x = float(cheek[:, 0].min())
    hair = solid & (_labels(Image.fromarray(white)) == 2)
    band = hair[int(eye_y):int(p[0][1]) + 1, :int(edge_x)]
    if not band.any():
        return 0.0
    out = max(edge_x - np.nonzero(r)[0].min() for r in band if r.any())
    fw = _face_width(p)
    # her head turned to the right of the picture shows the side of her head on the left, with its hair: that much
    # is not a wig (how far her nose is off the middle between her temples, as a share of half her face width)
    turn = max(0.0, float(p[72:87].mean(0)[0] - (p[1][0] + p[17][0]) / 2) / (fw / 2))
    return max(0.0, float(out) / fw - SIDE_TURN * turn)


class FreedomStep12Job:
    """What one press of Run makes in Group 12 while box 2a is on picture_conversion. Each Group 12 path's mode gate
    compares its own job with this box, so only the chosen path runs. The copy-from-to recipe has its own choice in
    box 2a (Group 13, user 2026-12-05)."""
    JOBS = ["one look try", "one scene try"]

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"run_makes": (cls.JOBS, {"default": cls.JOBS[0]})}}

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("job",)
    FUNCTION = "run"
    CATEGORY = "Freedom"

    def run(self, run_makes):
        return (run_makes,)


class FreedomSpringSource:
    """Takes the next copy-from picture not yet in the copy-to folder and gets it ready for the editor, which generates
    the whole picture from it and the words (no stencil: Fashion Nude Rulebook rule C1)."""

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {
                    "go": ("*", {"tooltip": "from Group 13's mode gate: nothing here runs unless box 2a is on "
                                            "copy_from_to_illustrations"}),
                    "source_folder": ("STRING", {"default": FALL}),
                    "dest_folder": ("STRING", {"default": SPRING}),
                    "batch_whole_folder": ("BOOLEAN", {
                        "default": True, "label_on": "every picture in the copy from folder",
                        "label_off": "short test: 15 pictures",
                        "tooltip": "checked: one press of Run queues every picture of the copy from folder that is not "
                                   "yet in the copy to folder, each saved under the same name. Unchecked: a "
                                   "short test (3 photos of each woman, 2 scenes, 1 title picture)."}),
                    "working_size": ("INT", {"default": 2048, "min": 512, "max": 2048, "step": 32, "tooltip":
                        "How big each picture is painted. 2048 = the sizes Qwen-Image 2.1's maker recommends: "
                        "2048 x 2048 for the character photos (the maker's square size), 2752 x 1536 for the "
                        "scenes, 1536 x 2752 for the tall menu pictures (a picture not exactly that shape is padded "
                        "with white, and the white is cut off again). Smaller is faster and less like what the model "
                        "was made for."}),
                    "same_outfit_in_every_picture": ("BOOLEAN", {
                        "default": True, "label_on": "show her outfit card as picture 2",
                        "label_off": "paint every picture from the words alone",
                        "tooltip": "checked: her clothes are cut out of the first new photo saved of each woman "
                                   "(her outfit card), and every later picture of her is shown the card as picture "
                                   "2, so her outfit stays the same. With 'everything below her face' it is her body "
                                   "card instead (her bare body: breasts, nipples, pubic hair), and her groin is held "
                                   "to it. Unchecked: every picture is painted from the words alone, and length and "
                                   "details vary a little."}),
                    "monika_spring": ("STRING", {"forceInput": True}),
                    "sayori_spring": ("STRING", {"forceInput": True}),
                    "natsuki_spring": ("STRING", {"forceInput": True}),
                    "yuri_spring": ("STRING", {"forceInput": True}),
                    "spring_ending": ("STRING", {"forceInput": True})},
                "optional": {
                    "repaint": (["her clothes", BELOW_FACE, ALL_OF_HER], {
                        "default": "her clothes",
                        "tooltip": "What the job makes new. Qwen generates the whole picture either way. her clothes: "
                                   "a clothes set (new clothes on her: outfit card, clothes checks). everything "
                                   "below her face and all of her: her body is new (a set without clothes: "
                                   "body card, body repairs and checks); these two run the same."}),
                    "copy_from_photo": ("STRING", {"default": "", "tooltip":
                        "Optional: one picked photo. When it is set, only this photo is made (not the folder). It must "
                        "lie in a folder named monika, natsuki, sayori, yuri, scenes or menu."}),
                    "words_only_test": ("BOOLEAN", {
                        "default": False, "label_on": "WORDS-ONLY TEST: Qwen alone, checks only report",
                        "label_off": "normal run",
                        "tooltip": "A one-off test (logs/ddlc_nude_redo/models/words_only_test): Qwen generates the whole "
                                   "picture from the words alone, with no stencil; no repair is made, every check "
                                   "(1 to 10) only measures and writes its numbers, a picture is never refused or made "
                                   "again, and the whole picture is saved at the size Qwen paints it. It only runs when "
                                   "the copy to folder is inside the logs folder."}),
                    # her size sentence and her card sentence come from their own word boxes in Group 13
                    "size_cut_out": ("STRING", {"forceInput": True, "tooltip": "the size sentence for a cut-out photo"}),
                    "size_kept": ("STRING", {"forceInput": True, "tooltip": "the size sentence for a scene or menu picture"}),
                    "card_body": ("STRING", {"forceInput": True, "tooltip": "the sentence about her body card (picture 2)"}),
                    "card_outfit": ("STRING", {"forceInput": True, "tooltip": "the sentence about her outfit card (picture 2)"}),
                    "write_over": ("BOOLEAN", {
                        "default": False, "label_on": "write over the picked photo's picture",
                        "label_off": "keep a picture already made",
                        "tooltip": "Only with a copy from photo picked: on, that photo is made again and its new picture "
                                   "is saved over the one already in the copy to folder. A whole-folder run keeps every "
                                   "picture already there."})}}

    RETURN_TYPES = ("IMAGE", "MASK", "STRING", "FREEDOM_SPRING", "IMAGE", "BOOLEAN", "STRING")
    RETURN_NAMES = ("picture_1", "keep", "prompt", "spring_item", "picture_2", "cut_out", "also_repaint")
    FUNCTION = "run"
    CATEGORY = "Freedom"

    @classmethod
    def VALIDATE_INPUTS(cls, input_types=None, **kw):
        return True

    @classmethod
    def IS_CHANGED(cls, **kw):
        return float("nan")        # every queued job takes the NEXT picture, so it must never be served from cache

    def run(self, go, source_folder, dest_folder, batch_whole_folder, working_size, same_outfit_in_every_picture,
            monika_spring, sayori_spring, natsuki_spring, yuri_spring, spring_ending, repaint="her clothes",
            copy_from_photo="", words_only_test=False, write_over=False, size_cut_out=None, size_kept=None,
            card_body=None, card_outfit=None):
        import torch
        from PIL import Image
        check_folders(source_folder, dest_folder, copy_from_photo)
        if words_only_test:
            if not is_test(dest_folder):
                raise ValueError("STEP 12 words-only test: the copy to folder must be a test folder inside the logs "
                                 "folder (Fashion Nude Rulebook rule B6), for example "
                                 "logs\\ddlc_nude_redo\\models\\words_only_test. It is %s." % dest_folder)
            repaint = ALL_OF_HER                      # the test makes her body new, from the words alone
        source_folder = real_source(source_folder, copy_from_photo)       # the folder the pictures are read from
        todo = left(source_folder, dest_folder, batch_whole_folder, photo=copy_from_photo, write_over=write_over)
        if not todo and not write_over and left(source_folder, dest_folder, batch_whole_folder, tried=False,
                                                photo=copy_from_photo):
            # every picture still missing was already tried since Run was last counted (the phone page, or jobs
            # queued by hand, never start a new Run): start a new round
            _set_tried([])
            todo = left(source_folder, dest_folder, batch_whole_folder, photo=copy_from_photo)
        if not todo:
            from comfy_execution.graph_utils import ExecutionBlocker
            _log("nothing left to make: every picture of this choice is already in %s (this job did nothing)"
                 % dest_folder)
            return (ExecutionBlocker(None),) * 7
        rel = todo[0]
        _set_tried(_tried() | {rel})
        if rel.startswith("menu/") and rel.endswith(("_ghost.png", "_break.png")):
            from comfy_execution.graph_utils import ExecutionBlocker
            try:
                what = (build_ghost(rel, source_folder, dest_folder) if rel.endswith("_ghost.png")
                        else build_break(rel, dest_folder))
                _log(f"BUILT {rel} without the editor: {what} -> {os.path.join(dest_folder, *rel.split('/'))}")
            except ValueError as e:
                _log(f"NOT MADE {rel}: {e}; the next Run tries it again")
            return (ExecutionBlocker(None),) * 7
        woman = woman_of(rel)
        words = {"monika": monika_spring, "sayori": sayori_spring, "natsuki": natsuki_spring,
                 "yuri": yuri_spring}.get(woman, "").strip()
        if not words:
            raise ValueError("Group 13 copy-from-to: %s's clothes field is empty (box 13f). Write her new clothes there "
                             "first (needed for %s)." % (woman.capitalize() or "This woman's", rel))
        ending = spring_ending.strip()
        prompt = ending.replace("{clothes}", words) if "{clothes}" in ending else words + ". " + ending
        im = Image.open(os.path.join(source_folder, *rel.split("/"))).convert("RGBA")
        w, h = im.size
        shape = CHARACTER_SHAPE if rel.split("/")[0] in WOMEN else None
        ww, hh, pad = work_size(w, h, working_size, shape)
        white = Image.new("RGBA", pad[2:], (255, 255, 255, 255))
        white.alpha_composite(im, pad[:2])
        rgb = white.convert("RGB").resize((ww, hh), Image.LANCZOS)
        pic = torch.from_numpy(np.asarray(rgb).astype(np.float32) / 255.0)[None]
        below = repaint in (BELOW_FACE, ALL_OF_HER)
        if words_only_test:
            same_outfit_in_every_picture = False      # no body card: every picture is painted from the words alone
        item = {"words_only": bool(words_only_test), "rel": rel, "woman": woman, "source": source_folder, "dest": dest_folder, "words": words,
                "left": len(todo), "same_outfit": bool(same_outfit_in_every_picture) and not below,
                "same_body": bool(same_outfit_in_every_picture) and below, "below_face": below,
                "pad": list(pad),
                "level": int(working_size), "shape": shape}
        pic2 = None                     # the editor's word box leaves out a picture that is None (nodes_qwen.py)
        ref = outfit_card(dest_folder, woman, words, body=below) if item["same_outfit"] or item["same_body"] else None
        if below:
            # how big her new body is: in a cut-out photo her own size, in a scene or title picture the same place as
            # before (the cut-out words in a scene shrank Natsuki's body and painted the wall where her jacket had
            # been, 2026-11-26)
            cut = (np.asarray(im)[..., 3] < 255).any()
            sentence = size_cut_out if cut else size_kept
            if sentence is None:
                raise ValueError("Group 13: the size sentence box is not wired to the batch box (its %s field)"
                                 % ("cut-out photo" if cut else "scene or menu picture"))
            prompt += " " + sentence.strip()
        if ref:
            pic2 = torch.from_numpy(np.asarray(Image.open(ref).convert("RGB")).astype(np.float32) / 255.0)[None]
            sentence = card_body if below else card_outfit
            if sentence is None:
                raise ValueError("Group 13: the card sentence box is not wired to the batch box (its %s field)"
                                 % ("body card" if below else "outfit card"))
            prompt += " " + sentence.strip()
        _log(f"START {rel} ({woman}; {len(todo)} left including this one); working size {ww} x {hh}"
             + (f" (padded with white to {pad[2]} x {pad[3]})" if tuple(pad[2:]) != (w, h) else "")
             + "; the whole picture is generated"
             + (("; body card " if below else "; outfit card ") + os.path.basename(ref) if ref else ""))
        # "keep", "cut_out" and "also_repaint" fed the stencil box; they stay so that saved workflows keep their wires
        return (pic, torch.zeros((1, hh, ww), dtype=torch.float32), prompt, item, pic2,
                bool((np.asarray(im)[..., 3] < 255).any()), "")


BG_FINDER = "birefnet.safetensors"     # the background finder (BiRefNet, models/background_removal)
_BG = {}


SPOT_AVOID = ("seam, line, blotch, smudge, clothes, oily skin, shiny skin, grainy, noisy")


def pubic_colour(rgb, alpha, look=None):
    """How even the colour of her pubic hair is (Fashion Nude Rulebook rule E9: "one even colour of her own hair
    colour"): over the upper part of her groin's patch (its top PUBIC_HAIR_PART, her hair, above her vulva), how far
    each pixel's colour (CIE Lab a and b, its hue and strength without its lightness) is from the patch's middle colour;
    the PUBIC_EVEN_AT share of pixels lie closer than the number returned. None when no patch is found."""
    look = look if look is not None and "patch" in look else groin_look(rgb, alpha, keep=True)
    if look is None or "patch" not in look or not look["patch"].any():
        return None
    patch, sv = look["patch"], look["sv"]
    hair = patch & (sv < look["top"] + PUBIC_HAIR_PART * max(look["span"], 1e-3))
    if hair.sum() < _a(30):
        return None
    import cv2
    lab = cv2.cvtColor(rgb[hair].clip(0, 255).astype(np.uint8)[None], cv2.COLOR_RGB2LAB)[0].astype(np.float32)
    ab = lab[:, 1:] - np.median(lab[:, 1:], 0)          # colour only (a, b), not light: a dark hair is no less even
    return float(np.quantile(np.hypot(ab[:, 0], ab[:, 1]), PUBIC_EVEN_AT))


def pubic_fault(look, colour=None):
    """Why her pubic hair is not as Fashion Nude Rulebook rule E9 asks (trimmed, one even colour of her own hair
    colour), in words; "" when it is. look is groin_look's, colour pubic_colour's. Where the patch sits is not checked
    (the user, 2026-11-29, Q217 = 1: "completely remove the command to lower or raise the hair patch")."""
    if look is None or not look.get("area"):
        return ""
    if look["area"] > PUBIC_AREA_MOST:
        return "her pubic hair is not trimmed: it covers %.3f hip widths squared (at most %.3f)" % (look["area"], PUBIC_AREA_MOST)
    if colour is not None and colour > PUBIC_EVEN_MOST:
        return "her pubic hair is not one even colour (%.1f, at most %.1f)" % (colour, PUBIC_EVEN_MOST)
    return ""


def repaint_spot(rgb, alpha, spot, words, model, clip, vae, seed, level, shape=None):
    """Repaints only spot (a bool mask) of the finished picture with the same painter and settings as the picture
    itself, at the same working size (work_size): the repair tried before a picture is made again (user, 2026-11-25
    and 2026-11-26: "Try repairs first before regeneration"). Qwen sees the whole finished picture as picture 1 and
    paints new only inside spot, so the new part blends with the rest the way the first painting did (blending skin in
    by OpenCV left brown smudges, 2026-11-27). On a cut-out photo the spot's outline is taken from the background
    finder, so a place that now shows the background becomes see-through. No check calls it at present: the pubic
    repair that used it (2026-11-29) lowered the patch and painted her vulva away, and lowering was taken out (Q217 = 1).
    Returns the new rgb and alpha."""
    import nodes
    import torch
    from PIL import Image
    from scipy import ndimage
    from comfy_extras.nodes_qwen import TextEncodeQwenImage21
    h, w = spot.shape
    ww, hh, (left, top, pw, ph) = work_size(w, h, level, shape)
    canvas = np.full((ph, pw, 3), 255.0, np.float32)
    a = alpha[..., None] / 255.0
    canvas[top:top + h, left:left + w] = rgb * a + 255.0 * (1 - a)
    pic = Image.fromarray(canvas.clip(0, 255).round().astype(np.uint8)).resize((ww, hh), Image.LANCZOS)
    pic = torch.from_numpy(np.asarray(pic).astype(np.float32) / 255.0)[None]
    sm = np.zeros((ph, pw), np.uint8)
    sm[top:top + h, left:left + w] = spot.astype(np.uint8) * 255
    sm = torch.from_numpy((np.asarray(Image.fromarray(sm).resize((ww, hh), Image.NEAREST)) > 127).astype(np.float32))
    pos, neg, _ = TextEncodeQwenImage21.execute(clip, words, SPOT_AVOID, vae, 0, {"image_1": pic}).result
    lat = nodes.SetLatentNoiseMask().set_mask(nodes.VAEEncode().encode(vae, pic)[0], sm[None])[0]
    out = nodes.common_ksampler(model, int(seed) & 0xFFFFFFFF, SPOT_SETTINGS["steps"], SPOT_SETTINGS["cfg"],
                                SPOT_SETTINGS["sampler_name"], SPOT_SETTINGS["scheduler"], pos, neg, lat, denoise=1.0)[0]
    done = nodes.VAEDecode().decode(vae, out)[0]
    back = lambda arr, mode: np.asarray(Image.fromarray(arr).resize((pw, ph), mode))[top:top + h, left:left + w]
    new = back((done[0].cpu().numpy()[..., :3] * 255).clip(0, 255).round().astype(np.uint8), Image.LANCZOS)
    soft = ndimage.gaussian_filter(spot.astype(np.float32), 2.0)
    if (alpha < 255).any():
        na = back((_outline_of(done)[0].cpu().numpy() * 255).clip(0, 255).astype(np.uint8), Image.BILINEAR)
        alpha = alpha * (1 - soft) + na.astype(np.float32) * soft
    # healed in, not laid over: the new place keeps its own detail and takes its colours from the skin all round it
    # (Poisson blending, heal), so it shows no lighter box (a plain 2 px blend did, Natsuki explain__angry, 2026-11-27)
    zone = ndimage.binary_dilation(spot, iterations=SPOT_HEAL) & (alpha >= 128)
    # the guide is the painter's own picture all through the zone: a guide that already held the old picture beside
    # the new place kept the step between them, and the healing copied it (the lighter box stayed, 2026-11-27)
    rgb = heal(rgb, new.astype(np.float32), zone)
    return rgb, alpha


def _outline_of(picture):
    """The background finder's mask of a picture (white = her), by ComfyUI's own background removal code, exactly
    as its boxes Load Background Removal Model and Remove Background do it. The finder is loaded once."""
    if BG_FINDER not in _BG:
        import folder_paths
        from comfy.bg_removal_model import load
        bg = load(folder_paths.get_full_path_or_raise("background_removal", BG_FINDER))
        if bg is None:
            raise RuntimeError("the background finder file %s is not a valid background removal model" % BG_FINDER)
        _BG[BG_FINDER] = bg
    return _BG[BG_FINDER].encode_image(picture)


TEST_ROOT = os.path.join(REPO, "logs")    # a save folder under logs is a test (Fashion Nude Rulebook rule B6)
DETAIL_KEEP = 40.0         # painted_size: where the repairs moved a pixel this far (0-255) from the painting, the
                           # painting's fine detail is not put back there (the repair changed what is there)


def is_test(dest):
    """True when dest is a test folder (under logs), which keeps the size the painter painted at (Q214 = 1)."""
    d, root = os.path.normcase(os.path.abspath(dest)), os.path.normcase(TEST_ROOT)
    return d == root or d.startswith(root + os.sep)


def painted_size(final, painted, painted_big, inside):
    """The finished picture (final, RGBA, the copy-from picture's size, every repair done) at the size the painter painted
    it (painted_big's size), for a test (Fashion Nude Rulebook rule B6, Q214 = 1: "Test pictures are saved at the
    size Qwen paints them"). Every check and repair runs at the copy-from picture's size, where their numbers were measured;
    then the finished picture is enlarged and the painter's own fine detail - what painted_big has that painted (the
    same painting shrunk) lost - is put back inside the area given (the whole picture), wherever the repairs left the painting as it was
    (they change colours a little; where one changed what is there, a jaw filled or a groin repainted, the enlarged
    repair shows without the old detail)."""
    from PIL import Image
    from scipy import ndimage
    W, H = painted_big.size
    f = np.asarray(final).astype(np.float32)
    up = np.asarray(final.resize((W, H), Image.LANCZOS)).astype(np.float32)
    p = np.asarray(painted.convert("RGB")).astype(np.float32)
    detail = (np.asarray(painted_big.convert("RGB")).astype(np.float32)
              - np.asarray(painted.convert("RGB").resize((W, H), Image.LANCZOS)).astype(np.float32))
    same = (1 - np.clip(np.abs(f[..., :3] - p).max(-1) / DETAIL_KEEP, 0, 1)) * inside * (f[..., 3] >= 128)
    same = ndimage.gaussian_filter(same.astype(np.float32), 1.0)
    wgt = np.asarray(Image.fromarray((same * 255).clip(0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR))
    up[..., :3] = up[..., :3] + detail * (wgt.astype(np.float32) / 255.0)[..., None]
    return Image.fromarray(up.clip(0, 255).round().astype(np.uint8), "RGBA")


def _picture_of(vae, painted):
    """The sampler's result as a picture, by ComfyUI's own VAE Decode."""
    import nodes
    return nodes.VAEDecode().decode(vae, painted)[0]


class FreedomSpringSave:
    """Brings the generated picture back to her copy-from picture's size, repairs and checks it, and saves it in the
    copy-to folder under the same name. Every pixel is the generated picture's (no stencil: Fashion Nude Rulebook rule
    C1); on a cut-out photo her see-through outline is the generated picture's own, by the background finder.

    It takes the sampler's result as it comes and does the two steps a person never touches itself (user,
    2026-11-25: such boxes belong inside the node): it turns the result into a picture (ComfyUI's own VAE Decode)
    and, for a cut-out photo, has the background finder say where she is in it (_outline_of)."""

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"painted": ("LATENT", {"tooltip": "the sampler's result: the generated picture, "
                                                                "still as the editor's canvas"}),
                             "vae": ("VAE", {"tooltip": "the editor's VAE, to turn the result into a picture"}),
                             "spring_item": ("FREEDOM_SPRING",),
                             "feather": ("INT", {"default": 3, "min": 0, "max": 32,
                                                 "tooltip": "The whole generated picture is saved whatever this is set "
                                                            "to; the setting stays so that saved workflows open."}),
                             "grain_check": ("BOOLEAN", {"default": True,
                                                         "tooltip": "refuse a picture over her grain limit "
                                                                    "(REPO_ddlc tools/measure_photo_grain.py)"})},
                "optional": {"clothes_mask": ("MASK", {"tooltip": "The wire from the stencil box in saved workflows; "
                                                                  "the whole generated picture is saved."}),
                             "repair_model": ("MODEL", {"tooltip": "the painter (Qwen with its add-on), for repairing "
                                                                   "a small place before a picture is made again"}),
                             "repair_clip": ("CLIP", {"tooltip": "the painter's word reader, for the same repairs"})}}

    RETURN_TYPES = ()
    FUNCTION = "run"
    OUTPUT_NODE = True
    CATEGORY = "Freedom"

    @staticmethod
    def _words_only(it, repainted, fall):
        """The words-only test (history: logs/ddlc_nude_redo/models/words_only_test/words_only_test_history.md). Qwen
        painted all of her from the words alone. No repair is made: not E1 (back to her size: nothing is shrunk; only the
        white padding round the picture, if any, is cut off), not E2 (her outline: the her / not-her map for the checks is
        the background finder's mask of Qwen's own picture), not E3 to E11. Every check, 1 to 10, measures Qwen's picture at the size Qwen painted it and
        writes its number and what the normal run would have done; nothing is refused, nothing is made again, no body card
        is made. Claude's pixel lengths and counts in the checks are scaled by how much wider the picture is than a
        960 x 960 photo (_PX, Claude's choice, rule A9). The whole picture is saved in the test folder, and beside it
        its her / not-her map and a text file of the check numbers."""
        global _PX
        from PIL import Image
        rel, woman = it["rel"], it["woman"]
        w, h = fall.size
        new = Image.fromarray((repainted[0].cpu().numpy()[..., :3] * 255).clip(0, 255).round().astype(np.uint8))
        left, top, pw, ph = it.get("pad") or (0, 0, w, h)
        sc = new.size[0] / float(pw)
        box = tuple(int(round(v * sc)) for v in (left, top, left + w, top + h))
        pic = new.crop(box)                     # white padding off (a square photo has none); not shrunk
        her = Image.fromarray((_outline_of(repainted)[0].cpu().numpy() * 255).clip(0, 255).astype(np.uint8))
        if her.size != new.size:
            her = her.resize(new.size, Image.BILINEAR)
        her = her.crop(box)
        rgb = np.asarray(pic).astype(np.float32)
        alpha = np.asarray(her).astype(np.float32)
        inner = alpha >= 128
        cut_out = bool((np.asarray(fall)[..., 3] < 255).any())
        scale = pic.size[0] / float(w)
        rows = []

        def chk(num, name, fn):
            try:
                rows.append((num, name) + tuple(fn()))
            except Exception as e:                                        # noqa: BLE001
                rows.append((num, name, "NOT DONE (%s)" % e, ""))

        old_img = fall.resize(pic.size, Image.LANCZOS)
        old_rgb = np.asarray(old_img.convert("RGB")).astype(np.float32)
        info = {}
        _PX = scale

        def state(name):
            """What this picture's own scan says about one item: seen, not seen or not read (rules C0f-C0j). One answer
            for every check; only a seen item can fail."""
            if "notice" not in info:
                try:
                    info["pose"], info["notice"] = _mapper().notice_for(rgb.astype(np.uint8), alpha)
                except Exception:                                      # noqa: BLE001  no scan: everything "not read"
                    info["notice"], info["pose"] = {}, {}
            return (info["notice"].get(name) or {}).get("state", "not read")

        def not_shown(name, plain=""):
            """The line for a part the picture cannot show, and its reason in plain words. The check line already
            names the part, so this is only the state and the reason."""
            why = ((info["notice"].get(name) or {}).get("why") or "").strip()
            if state(name) == "not seen":
                return "not in view%s" % (" (%s)" % why if why else "")
            return "not read%s" % (" (%s)" % why if why else "")

        try:
            def c1():
                v = skin_step(rgb, alpha)
                return "face to neck colour step %.3f (limit %.3f)" % (v, SEAM), ("seam" if v > SEAM else "")

            def c2():
                old_a = np.asarray(old_img.convert("RGBA"))[..., 3].astype(np.float32)
                return eyebrow_check(old_rgb, old_a, rgb, alpha)

            def c3():
                bad, note = stray_hair(rgb, alpha, inner)
                return (note or "no body hair where none belongs"), ("hair in the wrong place" if bad else "")

            def c4():
                face = (info.get("pose") or {}).get("facing")
                far = "R" if (info.get("pose") or {}).get("nose_side") == "picture left" else \
                    ("L" if (info.get("pose") or {}).get("nose_side") == "picture right" else None)
                _, _, note, missing = fix_nipples(rgb, alpha, woman)      # its repaired picture is thrown away
                spare = {"L", "R"} if face == "back" else (
                    {far} if far and state("far breast") in ("not seen", "not read") else set())
                if spare & set(missing):                      # a hidden breast's nipple is not a missing one (rule C15)
                    missing = [m for m in missing if m not in spare]
                    note = (note + "; " if note else "") + (
                        "both nipples may not show from behind" if face == "back" else
                        "the far nipple may not show on the turned-away breast")
                return ("nipples: " + (note or "as hers") + ("; MISSING: " + " and ".join(missing) if missing else "")), \
                    ("nipple missing" if missing else "")

            def c5():
                if state("mound") != "seen":
                    return not_shown("mound", "groin"), ""
                look = groin_look(rgb, alpha, keep=True) if cut_out else None
                info["look"] = look
                if look is None:
                    if not cut_out:
                        return "not measured (not a cut-out photo)", ""
                    white5 = np.where((alpha >= 250)[..., None], rgb, 255.0).clip(0, 255).astype(np.uint8)
                    pl5 = _people_boxed(white5)
                    q5 = max(pl5, key=lambda z: z[:18, 2].sum()) if pl5 is not None and len(pl5) else \
                        np.zeros((18, 3), np.float32)
                    if _hip_frame(q5, alpha.shape, alpha) is not None:
                        return "looked on her mound: no pubic hair patch (never her hips unseen)", ""
                    return "not measured (her hips were not found)", ""
                why = groin_unlike(look, None, woman)
                if look.get("reach") is not None and look["reach"] > 1.0:      # E8: no higher than one hip width
                    why = (why + "; " if why else "") + (
                        "her pubic hair reaches %.2g hip widths above her crotch (at most 1.00)" % look["reach"])
                return ("groin %.3f hip widths squared, top %.2g, strands on her mound %s, middle %.2g (no body card in this test)"
                        % (look["area"], look["top"], "%.2g" % look["strands"] if look.get("strands") is not None else "(no gap)",
                           look["mid"])), why

            def c6():
                if state("mound") != "seen":
                    return not_shown("mound", "pubic hair") + ", not measured", ""
                look = info.get("look")
                col = pubic_colour(rgb, alpha, look) if look else None
                why = pubic_fault(look, col)
                return ("pubic hair colour spread %s (limit %.1f)" % ("%.1f" % col if col is not None else "(none found)",
                                                                       PUBIC_EVEN_MOST)), why

            def c7():
                n = clothes_left(rgb, alpha, inner, woman in RIBBON)
                return "%d px of clothes left (limit %d at this size)" % (n, _a(CLOTHES_LEFT_PX)), \
                    ("clothes left" if n > _a(CLOTHES_LEFT_PX) else "")

            def c8():
                n = white_flecks(rgb, alpha, inner)
                txt = "%d px of white flecks (limit %d at this size)" % (n, _a(FLECK_PX))
                why = "white flecks" if n >= _a(FLECK_PX) else ""
                try:
                    hand = extra_hand(pic.convert("RGBA"))
                    txt += "; hands: " + (hand or "no hand too many")
                    why = why or ("extra hand" if hand else "")
                except Exception as e:                                    # noqa: BLE001
                    txt += "; hands NOT checked (%s)" % e
                return txt, why

            def c9():
                n = blank_patch(old_rgb, rgb, inner)
                return ("blank white patch of %d px on a 1280 x 720 scale (limit %d; written for scenes, run here as asked)"
                        % (n, BLANK_PX)), ("blank patch" if n >= BLANK_PX else "")

            def c10():
                mpg = _grain_tool()
                os.makedirs(LOGDIR, exist_ok=True)
                tmp = os.path.join(LOGDIR, "_grain_check.png")
                pic.save(tmp)
                g, lim = mpg.grain(tmp), mpg.limits().get(woman)
                return ("grain %.2g (her limit %s, measured on 960 x 960 photos and NOT scaled: a number at this size is not "
                        "proven against it)"
                        % (g, "%.2g" % lim if lim is not None else "none")), ("grain" if lim is not None and g > lim else "")

            def c11():
                if woman != "natsuki":
                    return "%s has no checks of her own yet" % woman.capitalize(), ""
                notes, faults = [], []
                if woman in SIDE_HAIR_CHECK:
                    v = side_hair_out(np.dstack([rgb, alpha]))
                    notes.append("wig: her side hair stands out %.0f%% of her face width past her cheekbone (limit %.0f%%)"
                                 % (v * 100, SIDE_HAIR_OUT * 100))
                    if v > SIDE_HAIR_OUT:
                        faults.append("wig")
                else:
                    notes.append("wig: not run")
                head_note, head_why = natsuki_head(rgb, alpha)
                notes.append("eyebrows' place, clip and pigtail: " + head_note)
                if head_why:
                    faults.append(head_why)
                return "; ".join(notes), "; ".join(faults)

            for num, name, fn in ((1, "seam", c1), (2, "eyebrows", c2), (3, "hair in the wrong place", c3),
                                  (4, "nipple missing", c4), (5, "groin", c5), (6, "pubic hair", c6),
                                  (7, "clothes left", c7), (8, "white flecks / extra hand", c8),
                                  (9, "blank patch", c9), (10, "grain", c10),
                                  (11, "her own check", c11)):
                chk(num, name, fn)
        finally:
            _PX = 1.0
        dest = os.path.join(it["dest"], *rel.split("/"))
        _save_png(pic, dest)
        _save_png(her, dest[:-4] + ".her_map.png")
        lines = ["WORDS-ONLY TEST " + rel + " (" + woman + "), saved %d x %d, her %.2g times as wide as in the copy-from picture "
                 "(pixel lengths and counts in the checks scaled by that and by its square); no repair was made, nothing is "
                 "refused or made again" % (pic.size[0], pic.size[1], scale)]
        notes = info.get("notice") or {}
        lines.append("TO SCAN of this picture: facing %s; not in view: %s; not read: %s; %d items seen"
                     % ((info.get("pose") or {}).get("facing") or "unclear",
                        " | ".join("%s (%s)" % (k, v.get("why") or "hidden") for k, v in notes.items()
                                   if v.get("state") == "not seen") or "none",
                        " | ".join("%s (%s)" % (k, v.get("why") or "unread") for k, v in notes.items()
                                   if v.get("state") == "not read") or "none",
                        sum(1 for v in notes.values() if v.get("state") == "seen")))
        for num, name, txt, why in rows:
            lines.append("%d. %s: %s%s" % (num, name, txt, ("  -> a normal run would REFUSE this (%s)" % why) if why else ""))
        with open(dest[:-4] + ".checks.txt", "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        _log("SAVED (words-only test) " + rel + ": " + "; ".join("%d %s: %s" % (r[0], r[1], r[2]) for r in rows) + " -> " + dest)
        return {"ui": {"text": ["WORDS-ONLY TEST saved %s (%d x %d); numbers in %s" % (rel, pic.size[0], pic.size[1],
                                                                                        os.path.basename(dest)[:-4] + ".checks.txt")]}}

    def run(self, painted, vae, spring_item, feather=3, grain_check=True, repair_model=None,
            repair_clip=None, clothes_mask=None):
        from PIL import Image
        from scipy import ndimage
        it = spring_item
        rel = it["rel"]
        repainted = _picture_of(vae, painted)
        fall = Image.open(os.path.join(it["source"], *rel.split("/"))).convert("RGBA")
        if it.get("words_only"):
            return self._words_only(it, repainted, fall)
        w, h = fall.size
        new = Image.fromarray((repainted[0].cpu().numpy()[..., :3] * 255).clip(0, 255).round().astype(np.uint8))
        # back to her own size: the white padding round her (work_size) is cut off again
        left, top, pw, ph = it.get("pad") or (0, 0, w, h)
        box = (left, top, left + w, top + h)
        # a test keeps the size the painter painted at (Fashion Nude Rulebook rule B6, Q214 = 1): her own square cut
        # out of the painting before it is shrunk (2048 x 2048 painting: a 960 x 960 photo comes out 2048 x 2048)
        sc = new.size[0] / float(pw)
        big_size = (int(round(w * sc)), int(round(h * sc)))
        new_big = new.crop(tuple(v * sc for v in box)).resize(big_size, Image.LANCZOS)
        new = new.resize((pw, ph), Image.LANCZOS).crop(box)
        # No stencil (Fashion Nude Rulebook rule C1): every pixel is the generated picture's, and nothing of the
        # copy-from picture is laid on it. Where she is in the generated picture is the background finder's map of it,
        # brought back to her size the same way as the picture (to the padded size, then the white padding cut off).
        # On a cut-out photo that map is her see-through outline. In a scene or title picture, where the room fills
        # the picture, it is the area her body's repairs and checks work in, so nothing in the room is taken for her.
        her = np.asarray(Image.fromarray((_outline_of(repainted)[0].cpu().numpy() * 255).clip(0, 255).astype(np.uint8))
                         .resize((pw, ph), Image.BILINEAR).crop(box)).astype(np.float32)
        whole = np.ones((h, w), bool)
        a = np.asarray(fall).astype(np.float32)           # the copy-from picture: its see-through says cut-out or scene
        cut_out = bool((a[..., 3] < 255).any())
        rgb = np.asarray(new).astype(np.float32)          # the generated picture, whole
        alpha, specks = a[..., 3:], 0                     # a scene or title picture is solid all over
        inner = ndimage.binary_dilation(her >= 128, iterations=HER_MARGIN)
        if cut_out:
            al, specks = loose_specks(her, whole)
            alpha = al[..., None]
            rgb = rim_colour(rgb, al, whole)
            inner = whole                                 # her outline itself says where she is
        hair_px, hair_note = 0, ""
        try:
            rgb, hair_px = match_body_hair(rgb, alpha[..., 0], inner, bool(it.get("below_face")))
        except Exception as e:                                            # noqa: BLE001
            # a PC without the pose finder still makes the set; the log says the step was skipped
            hair_note = f", body hair colour NOT matched (the pose finder could not be used: {e})"
        body_notes, body_why = [], ""
        if it.get("below_face"):
            # her body is new: one skin tone from face to hands, her own tone, no bags under her eyes; then the
            # faults only a new body can have
            try:
                rgb, note = match_skin(rgb, alpha[..., 0], inner, it["woman"])
                body_notes.append(note)
                on_white = lambda c, al: np.where(al >= 128, c, 255).clip(0, 255).round().astype(np.uint8)
                like = face_likeness(on_white(a[..., :3], a[..., 3:]), on_white(rgb, alpha))
                body_notes.append("face likeness to her copy-from picture " + ("%.3f" % like if like is not None
                                                                        else "not measured (no face found)"))
                rgb, oa, odd = paint_odd_bits(rgb, alpha[..., 0], inner)
                alpha = oa[..., None]
                if odd:
                    body_notes.append("%d px of odd coloured bits painted over or taken away" % odd)
                rgb, nips, nip_note, nip_missing = fix_nipples(rgb, alpha[..., 0], it["woman"])
                if nip_note:
                    body_notes.append(nip_note)
                if it["woman"] in EYE_NUDGE:
                    rgb = nudge_eyes(np.dstack([rgb, alpha]), *EYE_NUDGE[it["woman"]])[..., :3]
                    body_notes.append("her eyes nudged (%.0f%% bigger, %.1f%% of her face height lower)"
                                      % ((EYE_NUDGE[it["woman"]][0] - 1) * 100, EYE_NUDGE[it["woman"]][1] * 100))
                ea, bag = soften_eye_bags(np.dstack([rgb, alpha]))
                if bag:
                    rgb = ea[..., :3]
                    body_notes.append("bags under her eyes softened (%.0f darker than her cheek)" % bag)
                side = side_hair_out(np.dstack([rgb, alpha])) if it["woman"] in SIDE_HAIR_CHECK else 0.0
                if side > SIDE_HAIR_OUT:
                    # repaired first: her side hair trimmed back, then measured again
                    ta, cut = trim_side_hair(np.dstack([rgb, alpha]))
                    if cut:
                        alpha = ta[..., 3:]
                        body_notes.append("her side hair stood out %.0f%% past her cheekbone: %d px trimmed"
                                          % (side * 100, cut))
                        side = side_hair_out(np.dstack([rgb, alpha]))
                seam = skin_step(rgb, alpha[..., 0])
                stray, stray_note = stray_hair(rgb, alpha[..., 0], inner)
                left_on = clothes_left(rgb, alpha[..., 0], inner, it["woman"] in RIBBON)
                brow_note, brow_why = eyebrow_check(a[..., :3], a[..., 3], rgb, alpha[..., 0])
                body_notes.append("eyebrows: " + brow_note)
                head_note, head_why = natsuki_head(rgb, alpha[..., 0]) if it["woman"] == "natsuki" else ("", "")
                if head_note:
                    body_notes.append("her own check, eyebrows' place, clip and pigtail: " + head_note)
                body_notes.append("face to neck colour step %.3f" % seam)
                # measured along her body, so a scene with her head tilted is measured too
                # only on a cut-out photo: a scene may show her close up, without her hips (Sayori, cg1: her chest
                # measured as her groin)
                look = groin_look(rgb, alpha[..., 0], keep=True) if cut_out else None
                pubic_col = pubic_colour(rgb, alpha[..., 0], look) if look else None
                pubic_why = pubic_fault(look, pubic_col)
                # no repair yet for a patch that is not trimmed or not one even colour (Fashion Nude Rulebook rule E17
                # asks for one): such a picture is made again (playbook section 11)
                card = card_entry(it["dest"], it["woman"], it["words"], body=True) if it.get("same_body") else None
                groin_why = groin_unlike(look, card.get("groin") if card else None, it["woman"])
                if look:
                    body_notes.append("groin %.3f hip widths squared, top %.2g, reaching %s up from her crotch "
                                      "(%.2g top to bottom), colour spread %s, strands on her mound %s, middle %.2g%s"
                                      % (look["area"], look["top"],
                                         "%.2g" % look["reach"] if look.get("reach") is not None else "(no gap)",
                                         look["span"], "%.1f" % pubic_col if pubic_col is not None else "(none)",
                                         "%.2g" % look["strands"] if look.get("strands") is not None else "(no gap)",
                                         look["mid"], "" if card else " (no body card yet)"))
                if seam > SEAM:
                    body_why = ("a seam: her neck is another colour than her face (%.3f, more than %.3f)"
                                % (seam, SEAM))
                elif brow_why:
                    body_why = brow_why
                elif stray:
                    body_why = stray_note
                elif nip_missing:
                    body_why = "her %s nipple is missing on a bare breast" % " and ".join(nip_missing)
                elif groin_why:
                    body_why = groin_why
                elif pubic_why:
                    body_why = pubic_why
                elif left_on > _a(CLOTHES_LEFT_PX):
                    body_why = "%d px of clothes left on her" % left_on
                elif side > SIDE_HAIR_OUT:              # her own check (Natsuki: rule E16), the wig first
                    body_why = ("her hair stands out past her left cheekbone by %.0f%% of her face width (more than "
                                "%.0f%%): it looks like a wig" % (side * 100, SIDE_HAIR_OUT * 100))
                elif head_why:
                    body_why = head_why
            except Exception as e:                                        # noqa: BLE001
                body_notes.append(f"body checks NOT done (a finder could not be used: {e})")
        out = Image.fromarray(np.dstack([rgb, alpha]).clip(0, 255).round().astype(np.uint8), "RGBA")
        dest = os.path.join(it["dest"], *rel.split("/"))
        why = body_why
        jaw_px, jaw_note, fleck_px = 0, "", 0
        if cut_out and rel.split("/")[0] in WOMEN:
            try:
                fixed, jaw_px, deep, after, specks_px = fill_jaw(np.asarray(out))
                if jaw_px or specks_px:
                    out = Image.fromarray(fixed.clip(0, 255).round().astype(np.uint8), "RGBA")
                if deep or specks_px:
                    jaw_note = ", " + jaw_words(jaw_px, deep, after, specks_px)
            except Exception as e:                                        # noqa: BLE001
                # a PC without the face finder still makes the set; the log says the repair was skipped
                jaw_note = f", jaw line NOT checked (the face finder could not be used: {e})"
        o = np.asarray(out).astype(np.float32)
        if cut_out:                                  # a cut-out photo: faults only a cut-out can have
            # (a check for new see-through openings inside her was built and taken out on 2026-11-24: every opening
            # it refused in the spring tests was a natural gap between an arm and her body, which a slimmer top
            # opens up, and neither size nor colour tells such a gap from a hole)
            fixed, fleck_px = fill_flecks(o[..., :3], o[..., 3], whole)
            if fleck_px:
                o = np.dstack([fixed, o[..., 3]])
                out = Image.fromarray(o.clip(0, 255).round().astype(np.uint8), "RGBA")
            fleck = white_flecks(o[..., :3], o[..., 3], whole)
            if fleck >= _a(FLECK_PX):
                why = "%d pixels of white flecks on her that painting over did not take away" % fleck
            else:
                try:
                    hand = extra_hand(out)
                    if hand:
                        why = hand + ": the editor generated a hand too many"
                except Exception as e:                                    # noqa: BLE001
                    # a PC without the hand finder still makes the set; the log says the check was skipped
                    _log(f"WARNING {rel}: extra-hand check NOT done (the hand finder could not be used: {e})")
        elif rel.startswith("scenes/"):
            blank = blank_patch(a[..., :3], o[..., :3], whole)
            if blank >= BLANK_PX:
                why = "a blank white patch of %d pixels where the room should be" % blank
        # the grain check runs on every picture (Fashion Nude Rulebook rule E19), measured by REPO_ddlc's
        # measure_photo_grain.py; each woman's limit is the grainiest of her uniform base photos plus its margin
        if grain_check:
            try:
                mpg = _grain_tool()
                os.makedirs(LOGDIR, exist_ok=True)
                tmp = os.path.join(LOGDIR, "_grain_check.png")
                out.save(tmp)
                g, lim = mpg.grain(tmp), mpg.limits().get(it.get("woman"))
                if lim is not None and g > lim and not why:
                    why = "grain %.2g over her limit %.2g" % (g, lim)
                gtxt = "grain %.2g (limit %s)" % (g, "%.2g" % lim if lim is not None else "none")
            except Exception as e:                                        # noqa: BLE001
                # a PC without REPO_ddlc's measuring tool still makes the set; the log says the check was skipped
                gtxt = "grain NOT checked (the measuring tool could not be used: %s)" % e
        else:
            gtxt = "grain check switched off in the save box"
        if why:
            n = _refused(it["dest"], rel)
            if n < MAX_TRIES:
                bad = os.path.join(LOGDIR, "refused", rel.replace("/", "__"))
                os.makedirs(os.path.dirname(bad), exist_ok=True)
                out.save(bad)
                _log(f"REFUSED {rel} (try {n} of {MAX_TRIES}): {why}; the try is in {bad}; it is tried again with a "
                     "new seed")
                return {"ui": {"text": [f"REFUSED {rel}: {why}"]}}
            # a picture that keeps failing is saved anyway, so the set is complete, and a person is told to look at it
            _log(f"SAVED WITH A FAULT {rel}: {why}, on all {MAX_TRIES} tries; listed in {LOOK}")
            _look(rel, f"saved with a fault after {MAX_TRIES} tries: {why}. Look at it; to try again, take it out of "
                       "the folder and press Run")
        _refused(it["dest"], rel, reset=True)
        if is_test(it["dest"]) and new_big.size != out.size:
            _save_png(painted_size(out, new, new_big, whole), dest)
        else:
            _save_png(out, dest)
        _log(f"SAVED {rel} "
             + ("(the whole picture generated, her body new; " + "; ".join(body_notes) + "), " if it.get("below_face")
                else "(the whole picture generated), ") + gtxt
             + (f", {specks} pixels of loose specks taken out" if specks else "")
             + (f", {hair_px} pixels of body hair given her head hair colour" if hair_px else "") + hair_note
             + jaw_note
             + (f", {fleck_px} pixels of white flecks painted over" if fleck_px else "")
             + f" -> {dest}")
        if (it.get("same_outfit") or it.get("same_body")) and rel.split("/")[0] in WOMEN and not why:
            # her first clean photo sets her outfit card, or in a fashion without clothes her body card
            outfit_card(it["dest"], it["woman"], it["words"], out, body=bool(it.get("same_body")))
        return {"ui": {"text": [f"SAVED {rel} ({it['left'] - 1} left)"]}}
