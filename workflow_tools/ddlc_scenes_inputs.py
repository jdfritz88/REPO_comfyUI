r"""Starting pictures for the DDLC story scenes (user, 2026-11-16, REPO_ddlc_chat Question 66): every version of the
original game's full-screen story scene pictures (game\images\cg, read only), layered the way the original game's
cgs.rpy and chapter scripts show them: background (if any) + base + face layer(s). Written to
input\ddlc_scenes\<name>.png (1280 x 720) with _index.json (name, girl, layers).
Left out: the two death scenes (s_kill, y_kill: Claude won't make realistic photos of them), the credits gallery
(copies of these scenes), and the dust / glitch effect overlays (animation effects, not part of the scene).
Run: python ddlc_scenes_inputs.py
"""
import json
import os
from PIL import Image

CG = os.path.join("F:" + os.sep, "Apps", "freedom_system", "app_cabinet", "Doki Doki AI Club", "game", "images", "cg")
OUT = os.path.join(r"F:\Apps\freedom_system\REPO_comfyUI", "input", "ddlc_scenes")

# name: (girl, [layers bottom to top]) - layer orders from the original cgs.rpyc and script-*.rpyc
SCENES = {}
n1 = ["n_cg1_bg", "n_cg1_base"]
SCENES["natsuki_cg1"] = ("Natsuki", n1)
for e in range(1, 6):
    SCENES[f"natsuki_cg1_exp{e}"] = ("Natsuki", n1 + [f"n_cg1_exp{e}"])
SCENES["natsuki_cg1b"] = ("Natsuki", ["n_cg1_bg", "n_cg1b"])
n2 = ["n_cg2_bg", "n_cg2_base"]
SCENES["natsuki_cg2"] = ("Natsuki", n2)
for e in (1, 2):
    SCENES[f"natsuki_cg2_exp{e}"] = ("Natsuki", n2 + [f"n_cg2_exp{e}"])
SCENES["natsuki_cg3"] = ("Natsuki", ["n_cg3_base"])
SCENES["natsuki_cg3_exp1"] = ("Natsuki", ["n_cg3_base", "n_cg3_exp1"])
SCENES["natsuki_cg3_exp1_cake"] = ("Natsuki", ["n_cg3_base", "n_cg3_exp1", "n_cg3_cake"])
SCENES["natsuki_cg3_exp2_cake"] = ("Natsuki", ["n_cg3_base", "n_cg3_cake", "n_cg3_exp2"])
SCENES["sayori_cg1"] = ("Sayori", ["s_cg1"])
for b in (1, 2):
    SCENES[f"sayori_cg2_base{b}"] = ("Sayori", [f"s_cg2_base{b}"])
    for e in (1, 2, 3):
        SCENES[f"sayori_cg2_base{b}_exp{e}"] = ("Sayori", [f"s_cg2_base{b}", f"s_cg2_exp{e}"])
SCENES["sayori_cg3"] = ("Sayori", ["s_cg3"])
SCENES["yuri_cg1"] = ("Yuri", ["y_cg1_base"])
for e in (1, 2, 3):
    SCENES[f"yuri_cg1_exp{e}"] = ("Yuri", ["y_cg1_base", f"y_cg1_exp{e}"])
y2 = ["y_cg2_bg1", "y_cg2_base", "y_cg2_details"]
SCENES["yuri_cg2"] = ("Yuri", y2)
SCENES["yuri_cg2_nochoc"] = ("Yuri", y2 + ["y_cg2_nochoc"])
for e in (2, 3):
    SCENES[f"yuri_cg2_nochoc_exp{e}"] = ("Yuri", y2 + ["y_cg2_nochoc", f"y_cg2_exp{e}"])
SCENES["yuri_cg3"] = ("Yuri", ["y_cg3_base"])
SCENES["yuri_cg3_exp1"] = ("Yuri", ["y_cg3_base", "y_cg3_exp1"])
SCENES["monika_classroom"] = ("Monika", ["monika/monika_bg"])

# Each scene's pose and expression in words, read by Claude from every drawing (2026-11-16, user: "must exactly match
# the poses, including legs arms thighs shoulders AND ESPECIALLY fingers AND MOST IMPORTANTLY expressions").
# "left"/"right" of her body are her own; "the left of the picture" is the viewer's.
POSE = {
    "natsuki_cg1": "She sits on the wooden floor with her back against the wall beside an open storage-room door, her "
        "knees pulled up to her chest and her arms around her knees; only the tops of her knees and her right shoulder "
        "show at the bottom of the picture. Her head is tilted far over to her left and is close to the camera at the "
        "right of the picture, and she looks up into the camera. Her short pink hair: the bangs sweep across her "
        "forehead over her right eye, the red X-shaped hair clip is on the left of the picture beside her eye, a small "
        "tuft on top of her head is tied with a red ribbon, and another loose red ribbon end sticks out at the left.",
    "natsuki_cg2": "Seen from behind and a little below, in a dim storage room: she bends forward at the hips in front of "
        "a dark bookshelf, holding a pink cardboard box of books against her stomach with both arms; her right hand is "
        "under the front corner of the box with the fingers curled around it. Her hips and the backs of her bare upper "
        "thighs face the camera. She looks back over her right shoulder into the camera, her face turned three-quarters "
        "toward us. Her short pink hair has a small bun on top tied with a dark red ribbon and a dark X-shaped hair clip.",
    "natsuki_cg3": "Seen from straight above: she lies on her back looking up into the camera, her upper arms on the "
        "floor and both forearms raised beside her head. Another person's two hands, in dark sleeves, come in from the "
        "bottom corners and hold her wrists. Her right hand (at the left of the picture) is a closed fist with the "
        "knuckles toward the camera. Her left hand (at the right of the picture) points its index finger up and to the "
        "left toward her face; the middle, ring and little fingers are curled loosely and the thumb rests against the "
        "middle finger. Her short pink hair spreads on the floor, with the red X-shaped hair clip at the left of her "
        "bangs and two red ribbons tied in her hair.",
    "sayori_cg1": "The camera is tilted about 30 degrees. She leans in close to the camera from the right of the "
        "picture, her head tilted, looking up into the camera. Another person's two hands, in grey sleeves, come in "
        "from the bottom left and tie a thin red ribbon bow at the neckline of her top with their fingers. Her short "
        "strawberry-blonde hair falls over her forehead and the big red bow is at the right side of her head.",
    "sayori_cg2": "Seen from above, in a storage room beside an open door at the right: she sits on the wooden floor, "
        "her body turned toward the camera, looking up into it with her head tilted. Her left leg is bent with the "
        "thigh lying on the floor and the knee pointing to the left of the picture; her right leg is folded under her. "
        "Her left arm is straight down at her side with the hand flat on the floor, fingers spread. Her right arm is "
        "raised and bent at the elbow, and her right hand rests on top of her head, the fingers in her hair. An open box "
        "of crayons lies on the floor at the left with crayons spilled. Her short strawberry-blonde hair has the big red "
        "bow at the right side of her head.",
    "sayori_cg3": "Outside a house on a sunny day, she hugs a young man with short brown hair in a black top, who is "
        "seen from behind at the bottom middle of the picture. Her chin rests on his left shoulder and her face is "
        "turned toward the camera. Her left arm goes over his shoulder with her left hand on his upper back near his "
        "neck, fingers spread; her right arm goes around his back with her right hand spread on his shoulder blade at "
        "the right. The big red bow is on top of her short strawberry-blonde hair.",
    "yuri_cg1": "Close up from her right side, in a sunny classroom: she sits at a school desk, her face in profile, "
        "looking down at a large open book in front of her. Her long straight dark purple hair falls down her back and "
        "over her shoulder, with one small purple hair clip above her ear; the hair on that side is tucked behind her ear, so her whole ear shows. Her left hand rests on the top edge of the "
        "book's left page with the fingers curled over it. Another person's hand at the bottom right holds the bottom of "
        "the right page: they are reading the book together.",
    "yuri_cg2": "Close up from her left side, against a dark grey wall: she stands with her head bowed, looking down to "
        "the lower left of the picture at an open book (only its page corner shows at the bottom left). Her long "
        "straight dark purple hair falls around her face, with one small purple hair clip on top of her head; her left "
        "ear shows.",
    "yuri_cg3": "She stands facing the camera in a living room with a bookshelf and a TV behind her, softly out of "
        "focus. Her head tilts a little to her left. Another person's arm in a dark sleeve comes in from the bottom "
        "right; that person's hand holds a white towel against the left side of her jaw and neck, drying her. Her own "
        "right hand, at the bottom right, rests on that person's forearm with the fingers touching it. Her long straight "
        "dark purple hair falls over her shoulders, with one small purple hair clip at the right of the picture.",
    "monika_classroom": "She sits behind a wooden desk in an empty classroom lit by warm evening sun from the windows, "
        "facing the camera. Her elbows rest on the desk, her forearms are raised, her fingers are interlaced, and her "
        "chin rests on the backs of her laced hands. Her long coral-brown hair is in a high ponytail with a big white "
        "bow, and the long white ribbon ends float out to both sides.",
}
POSE_EXTRA = {
    "natsuki_cg3_exp1_cake": "A small dab of white whipped cream sits on the tip of that pointing index finger.",
    "natsuki_cg3_exp2_cake": "A small dab of white whipped cream sits on the tip of that pointing index finger.",
    "sayori_cg2_base2": "Her right hand holds a small clear plastic snack box pressed against the top of her forehead.",
    "yuri_cg2": "A small square of chocolate is held between her lips.",
}
for _e in (1, 2, 3):
    POSE_EXTRA[f"sayori_cg2_base2_exp{_e}"] = POSE_EXTRA["sayori_cg2_base2"]
FACE = {
    "natsuki_cg1": "surprised: both eyes opened very wide and round, with white showing around the irises, the "
        "eyebrows raised high, a small round 'o' mouth - the lips form a small circle, no teeth or tongue showing, not "
        "smiling - a light blush",
    "natsuki_cg1_exp1": "happy laughter: both eyes closed in curved happy arcs, a wide open-mouthed smile with one "
        "small pointed tooth showing, a blush",
    "natsuki_cg1_exp2": "worried and embarrassed, not smiling: the eyebrows raised and tilted up in the middle, eyes "
        "wide open looking at the camera, a blush, a sweat drop on her cheek, the mouth a little open in a wavy, uneasy "
        "line with the corners turned down",
    "natsuki_cg1_exp3": "shy and awkward: eyes open looking a little to the side, a deep blush, a sweat drop on her "
        "cheek, the mouth closed in a small flat line",
    "natsuki_cg1_exp4": "calm and content: both eyes gently closed, the mouth closed and small, a light blush",
    "natsuki_cg1_exp5": "unimpressed: half-closed eyes looking to the side, a blush, the mouth closed and small",
    "natsuki_cg1b": "her face is a blank, unfinished smudge, exactly as in picture 1: no clear eyes, only faint blurred "
        "lines where the eyebrows and eyes would be, a tiny dot of a nose and no mouth",
    "natsuki_cg2": "a small smug closed-mouth smile, eyes open looking into the camera, one eyebrow a little raised, a "
        "blush and a small sweat drop",
    "natsuki_cg2_exp1": "startled: eyes open wide, the mouth open, a blush and a small sweat drop",
    "natsuki_cg2_exp2": "flustered shouting: eyes squeezed tightly shut, scrunched up hard as if tasting something very sour "
        "or shielding her eyes - no open eyes, no visible irises - the mouth wide open, a blush",
    "natsuki_cg3": "surprised and flustered: both eyes opened very wide and round, a blush, the lips only just "
        "parted - a small gap, no teeth showing, not smiling",
    "natsuki_cg3_exp1": "happy laughter: both eyes closed in curved happy arcs, a big open-mouthed smile with one small "
        "pointed tooth showing, a blush",
    "natsuki_cg3_exp2_cake": "nervous and embarrassed: eyes open, a blush, a sweat drop on her cheek, the mouth a little "
        "open in a wavy, uneasy line",
    "sayori_cg1": "a soft, shy smile with her upper teeth just showing, a heavy blush across her cheeks, both eyes open "
        "and half-lidded, looking warmly into the camera",
    "sayori_cg2_base1": "an embarrassed 'oops' face: her right eye (at the left of the picture) winks shut while her "
        "left eye is open, a sheepish grin showing her teeth, a blush and a small sweat drop",
    "sayori_cg2_base1_exp1": "a nervous laugh: her right eye (at the left of the picture) winks shut while her left eye "
        "is open, a wide grin with her teeth showing and her lips pulled back, a blush",
    "sayori_cg2_base1_exp2": "uneasy: her right eye (at the left of the picture) winks shut while her left eye is open, "
        "the mouth closed in a small wobbly smile, a blush",
    "sayori_cg2_base1_exp3": "a happy squint: BOTH eyes shut tight - no open eye, no visible iris - a big grin "
        "showing her teeth, a blush",
    "sayori_cg3": "about to cry: teary eyes with tears on her cheeks, the eyebrows raised and pinched together, the lips "
        "a little parted, a blush - sad and relieved at once",
    "yuri_cg1": "quietly reading: eyes half-lowered on the book, the mouth closed in a calm straight line, a light blush",
    "yuri_cg1_exp1": "glancing at the camera: her head stays lowered, but her eyes are turned sideways toward the "
        "camera - the irises in the corners of her eyes nearest the camera, looking at us - the mouth closed, a blush",
    "yuri_cg1_exp2": "a small gentle closed-mouth smile, eyes half-lowered on the book, a blush",
    "yuri_cg1_exp3": "startled: her eyes wide open with the irises turned sideways toward the camera, the eyebrows "
        "raised, the mouth open, a deeper blush and a small sweat drop",
    "yuri_cg2": "eyes half-lowered looking down at the book, a blush",
    "yuri_cg2_nochoc": "eyes half-lowered looking down at the book, a blush, the lips a little parted",
    "yuri_cg2_nochoc_exp2": "surprised: her eyes wide open with the irises turned sideways toward the camera while her "
        "head stays bowed, a blush, a sweat drop, the lips parted",
    "yuri_cg2_nochoc_exp3": "embarrassed: half-closed eyes glancing sideways toward the camera, a blush, a sweat drop, "
        "the lips a little parted",
    "yuri_cg3": "tired and moved: half-closed teary eyes looking at the camera, the eyebrows a little raised, the lips "
        "parted showing a little of her teeth, a blush",
    "yuri_cg3_exp1": "both eyes gently closed, the lips a little parted showing a little of her teeth, a blush",
    "monika_classroom": "a calm, gentle closed-mouth smile, the eyes a little lowered and looking straight into the "
        "camera",
}
for _b in (1, 2):                       # Sayori's two scene-2 versions share their four faces
    for _x in ("", "_exp1", "_exp2", "_exp3"):
        FACE[f"sayori_cg2_base2{_x}"] = FACE[f"sayori_cg2_base1{_x}"]
FACE["natsuki_cg3_exp1_cake"] = ("happy laughter: BOTH eyes closed in curved happy arcs - no open eye, no wink, no "
    "visible iris - a big open-mouthed smile with one small pointed tooth showing, a blush")


# Another person's clothing that the clothes stage must not repaint (the clothing model can't tell two people apart -
# it painted the young man's black top in Sayori's hug as her jeans, 2026-11-16). Per scene base: boxes in the
# drawing (x0, y0, x1, y1) and the brightest a pixel of that clothing may be (0-255, None = the whole box), read by
# Claude from the drawings. Saved as input\ddlc_scenes\_keep_<name>.png (white = keep), loaded by the job.
KEEP = {
    "natsuki_cg3": [((60, 600, 270, 720), 90), ((960, 630, 1180, 720), 90)],      # the other person's dark sleeves
    "sayori_cg1": [((0, 300, 225, 560), None), ((190, 630, 420, 720), None)],     # the other person's grey sleeves
    "sayori_cg3": [((390, 420, 980, 720), 70)],                                   # the young man's black top
    "yuri_cg1": [((760, 680, 920, 720), 120)],                                    # the other person's sleeve
    "yuri_cg3": [((880, 380, 1110, 720), 120)],                                    # the other person's dark sleeve
}


# Parts of her uniform the clothing model marked as something else, to repaint too (FreedomClothesMask also_repaint).
# Yuri scene 2: her vest came out as "Bag" and a patch as "Right-arm" - a blotch was left (2026-11-17); her arms and
# hands are not in that drawing at all, so nothing real is lost.
ALSO_REPAINT = {"yuri_cg2": "Bag, Left-arm, Right-arm"}


# Places the face stage also repaints, with the drawing's face as its guide (FreedomFaceCrop add_mask), as boxes in the
# drawing. Yuri scene 1: the drawing shows her whole ear (hair tucked behind it); stage 1 hid it under hair (2026-11-17).
FACE_EXTRA = {"yuri_cg1": [(295, 100, 370, 200)]}
FACE_EXTRA_WORDS = {"yuri_cg1": "; her hair is tucked behind her ear, so her whole ear shows, as in picture 2"}


# Scenes whose expression matched the drawing best with another face-stage seed (the random starting point of stage
# 3), chosen by eye from 3 more tries each (logs\ddlc_scenes_exact\seeds\, 2026-11-17). The rest use 12's seed.
FACE_SEED = {"natsuki_cg3": 2, "natsuki_cg3_exp1_cake": 3, "yuri_cg1_exp1": 1}


def box_mask(name, boxes_by_base, picture):
    """a white-on-black mask of the boxes for this scene, or None"""
    import numpy as np
    base = next((k for k in sorted(boxes_by_base, key=len, reverse=True) if name.startswith(k)), None)
    if not base:
        return None
    m = np.zeros((picture.size[1], picture.size[0]), np.uint8)
    for x0, y0, x1, y1 in boxes_by_base[base]:
        m[y0:y1, x0:x1] = 255
    return Image.fromarray(m)


def keep_mask(name, picture):
    """the keep mask of one scene from its drawing, or None"""
    import numpy as np
    base = next((k for k in sorted(KEEP, key=len, reverse=True) if name.startswith(k)), None)
    if not base:
        return None
    rgb = np.asarray(picture.convert("RGB")).astype(np.float32)
    lum = rgb @ np.array([0.299, 0.587, 0.114], np.float32)
    m = np.zeros(lum.shape, bool)
    for (x0, y0, x1, y1), top in KEEP[base]:
        part = np.zeros(lum.shape, bool)
        part[y0:y1, x0:x1] = True
        if top is not None:
            part &= lum <= top
        m |= part
    return Image.fromarray((m * 255).astype(np.uint8))


def words(name):
    base = next(k for k in sorted(POSE, key=len, reverse=True) if name.startswith(k))
    pose = POSE[base] + (" " + POSE_EXTRA[name] if name in POSE_EXTRA else "")
    extra = next((v for k, v in FACE_EXTRA_WORDS.items() if name.startswith(k)), "")
    return pose, FACE[name] + extra


def main():
    os.makedirs(OUT, exist_ok=True)
    index = []
    for name, (girl, layers) in SCENES.items():
        canvas = Image.new("RGBA", (1280, 720), (255, 255, 255, 255))
        for layer in layers:
            with Image.open(os.path.join(CG, *(layer + ".png").split("/"))) as im:
                canvas.alpha_composite(im.convert("RGBA"))
        canvas.convert("RGB").save(os.path.join(OUT, name + ".png"))
        keep = keep_mask(name, canvas)
        if keep is not None:
            keep.save(os.path.join(OUT, "_keep_" + name + ".png"))
        extra = box_mask(name, FACE_EXTRA, canvas)
        if extra is not None:
            extra.save(os.path.join(OUT, "_faceextra_" + name + ".png"))
        pose, face = words(name)
        index.append({"name": name, "file": name + ".png", "girl": girl, "layers": layers, "pose_words": pose,
                      "face_words": face, "keep": ("_keep_" + name + ".png") if keep is not None else None,
                      "face_stage": True, "face_blank": name == "natsuki_cg1b", "face_seed": FACE_SEED.get(name),
                      "face_extra": ("_faceextra_" + name + ".png") if extra is not None else None,
                      "also_repaint": ALSO_REPAINT.get(next((k for k in ALSO_REPAINT if name.startswith(k)), ""), "")})
    with open(os.path.join(OUT, "_index.json"), "w", encoding="utf-8") as f:
        json.dump(index, f, indent=1)
    print(len(index), "scene pictures in", OUT)


if __name__ == "__main__":
    main()
