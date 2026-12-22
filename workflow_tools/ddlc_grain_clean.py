"""Take the grain out of DDLC feeling photos (REPO_ddlc session "ddlc-redux", 2026-11-19).

The user found many feeling photos over-sharpened and grainy in the game (harsh speckled skin, wiry hair). Measured with
REPO_ddlc/tools/measure_photo_grain.py; each woman's limit is her grainiest original uniform photo + 0.3.

Cause (tests in logs/ddlc_grain_fix_2026-11-19/): the grain is in the raw model output, not in placing or edge
cleaning. The uniform feeling batch (ddlc_feeling_photos.py) made each new pose at 960 x 960, below Qwen-Image 2.1's
working size of about 1328, with guidance (cfg) 1, which also turns the "don't want" words off. A same-seed remake
gives the same grain (monika/despair 8.73); cache off, 40 steps or soft-skin words barely change it. Guidance 2.5 with
a "not grainy" negative gives 4.06, and working at 1328 gives 4.07. Gentle filters (non-local means, bilateral) reach
only 6.0 before smearing, and a partial repaint started from the grainy photo keeps the grain (0.3-0.6: 8.0-7.6).

The cleaning pass: a full repaint at 1328 with guidance 2.5 and the "not grainy" negative. <image1> is the grainy photo
itself ("keep this photo exactly the same"), so face, expression, pose and framing stay. <image2> is her original uniform
photo of the same mood, used only for hair colour and skin finish (without it the hair colour drifted; with a calm
photo the expression went calm too). Then the background is
removed, she is placed by the eyes on the same target as her look's set (the feeling batches' rule), the light rim is
cleaned, and the result is measured.

--preview writes into logs/ddlc_grain_fix_2026-11-19/preview/ and changes nothing in REPO_ddlc. Without it, the
original is copied first to logs/ddlc_grain_fix_2026-11-19/originals/<set>/<girl>/<word>.png (never overwritten if
already there), then the photo is replaced.
Look match (--set uniform_look / fashion_look, the DDLC session's face scan of 2026-11-22, logs/ddlc_face_scan/): the
same pass on her ORIGINAL look sets (ddlc_assets_uniform / ddlc_assets_fashion), for photos whose make-up, eye shade,
skin and hair colour differ from her column-5 look (Sayori's and Monika's "full" pose groups: heavy red eyeliner, bigger
glossy eyes, whiter skin, pinker or darker glossier hair; face-finder similarity 0.56-0.66 against 0.82-0.85 for her
other poses). <image2> is then her column-5 reference look (LOOK_REF: the feeling photo most like her average in the
scan), and LOOK names what to take from it; she stays where her eyes already are (these sets are not placed on a shared
eye target). The user's answers still hold: column-5 look with no pasted original pixels (Q177), the expression exactly
the same, neither weaker nor stronger.

Mouth repaint (--mouth FILE, look sets only; the DDLC session's fallback of 2026-11-22, for a photo whose look passes
but whose mouth the wording cannot bring back): FILE is a look-match try whose look already passed. The original's mouth
area is lined up on the try's face (an affine fit of the 106 face points of the mouth, nose and jaw), its colours are
moved to the try's own colours there (mean and spread per Lab channel, so her column-5 lips and skin, not the original's
red lipstick), and it is laid into the try with a soft oval edge, only where both photos are solid at least START_IN px
in from a see-through pixel (the original's white fringe between a hair strand and her jaw made a white fleck). That picture is only the STARTING point: ComfyUI
repaints the oval alone (a latent noise mask) at --strength (0.5 = medium), so no original pixel is kept (Q177). Outside
the oval, and on her see-through outline, the try is kept as it was (no second edge clean). A try where pixels near
her outline turned whitish is refused (whitened()). Then the grain check.

A fashion photo that is missing because every try was refused starts from the photo maker's closest try
(logs/ddlc_fashion_feeling_photos_2026-11-19/closest/<girl>/<word>.png, ddlc_fashion_feeling_photos.py).

Usage: python ddlc_grain_clean.py --set uniform|fashion|uniform_look|fashion_look girl:word[,word] ... [--preview] [--seeds 42,7]
       python ddlc_grain_clean.py --set fashion_look sayori:full__nervous --mouth <passed-look try.png> [--strength 0.5]
       python ddlc_grain_clean.py --set uniform --grainy sayori [--max 3]   (her photos on too_grainy.json with no
       CLEANED / NOT CLEANED line in run.log yet)
"""
import argparse
import os
import shutil
import sys
import time
import importlib.util

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ddlc_uniform_batch as ub      # noqa: E402
import ddlc_title_photos as tp       # noqa: E402
import ddlc_feeling_photos as fp     # noqa: E402
import ddlc_fashion_feeling_photos as ff  # noqa: E402  (fashion eye target)
from ddlc_edge_feather import clean  # noqa: E402

_spec = importlib.util.spec_from_file_location("mpg", os.path.join(fp.DDLC, "tools", "measure_photo_grain.py"))
mpg = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mpg)
_spec = importlib.util.spec_from_file_location("mec", os.path.join(fp.DDLC, "tools", "measure_eye_colour.py"))
mec = importlib.util.module_from_spec(_spec)     # its face finder gives the 106 face points (mouth 52-71)
_spec.loader.exec_module(mec)

LOGDIR = os.path.join(ub.REPO, "logs", "ddlc_grain_fix_2026-11-19")
SETS = {"uniform": ("DDLC_assets_uniform_extra_emotions", "ddlc_assets_uniform", fp.target),
        "fashion": ("DDLC_assets_fashion_extra_emotions", "ddlc_assets_fashion", ff.target),
        "uniform_look": ("ddlc_assets_uniform", "ddlc_assets_uniform", None),    # None: she stays where her eyes are
        "fashion_look": ("ddlc_assets_fashion", "ddlc_assets_fashion", None)}
# her column-5 reference look: the uniform feeling photo closest to her average face (logs/ddlc_face_scan/findings)
LOOK_REF = {"sayori": "weary", "natsuki": "deflated", "yuri": "evading", "monika": "disappointed"}
# women whose <image2> is given as a head-and-shoulders crop: Monika's whole disappointed photo gave its upright pose
# with a held-out hand and its big bow to her leaning "full" photos (rounds 1-2 of 2026-11-22, 4 of 6 tries each)
LOOK_CROP = {"monika"}
_LOOK_KEEP = ("Take only these from <image2>; her expression, gaze, how wide her eyes are open, her brows, mouth and "
              "cheeks, her head tilt, pose, clothes and framing stay exactly as in <image1>. ")
LOOK = {
    "sayori": ("Her make-up, eye colour, skin tone and hair colour are exactly as in <image2>: soft natural make-up with "
               # "soft grey-blue irises" turned them grey (a 3-4, b 0-3 against her own -6 / -15; test 1, 2026-11-22)
               "no red eyeliner, no red or pink eye shadow and no heavy lashes; natural-sized eyes with soft sky-blue "
               "irises, clearly blue, not grey and not bright glossy blue; warm natural skin, not pale white; soft "
               "peach-salmon hair, not pink. "
               # the face scan's head measure (2026-11-22): her "full" group's hair is 15-20% bigger than all her other
               # photos (top 2.47-2.51 / brow width 4.04-4.12 eye spacings against 2.13 / 3.49 in column 5)
               # "neat short bob ... smooth and close to her head" (test 5) reached her size but made a smooth rounded
               # helmet with the ends curled in one piece, another haircut (DDLC, against weary, defeat, relaxed__smiling,
               # excited__glad); and it copied <image2>'s side hair clip, which her base poses do not have
               "Her hair is her usual short layered bob, the same size as in <image2>: choppy layered ends with "
               "separate pointed strands at the sides, the ends flicking a little outward at her jaw, and a slightly "
               "messy fringe in pieces; not a smooth rounded helmet bob with the ends curled in, and no fuller, wider, "
               "taller or spikier than in <image2>. Her red bow stays as in <image1>; there is no hair clip at the "
               "side of her head (the clip in <image2> is not worn in this photo). "
               + _LOOK_KEEP),
    "monika": ("Her make-up, eyes, skin tone and hair colour are exactly as in <image2>: soft natural make-up; "
               "natural-sized eyes, not bigger and not doll-like, with green irises as in <image2>; warm natural skin; "
               "soft coral-brown hair with a soft finish as in <image2>, not a darker, glossier red; natural pink lips, "
               "no red lipstick. Her hair keeps its own shape and size from <image1>: the long side locks, the fringe and "
               "the long ponytail swinging out to the side, exactly as in <image1>; her white bow and small hair clip are "
               "exactly as in <image1>, the same size and in the same place. Her whole body stays exactly as in <image1>: she leans forward toward the viewer with her head "
               "tilted, her arms and hands exactly as in <image1>; she does NOT stand up straight and does NOT hold out "
               "a hand as in <image2>. " + _LOOK_KEEP),
}
SRC_SUB = "ddlc_grain_src"
WORK, CFG, NEG = fp.WORK, fp.CFG, fp.NEG    # the grain fix, shared with the feeling photo generator
PROMPT = ("Keep this photo exactly the same: the same young woman, her face and her facial expression exactly as it is "
          "(every detail of her eyebrows, eyes, gaze and mouth, nothing added and nothing taken away), her hair "
          "accessories, her pose, hands and every finger, her clothes, the framing and the white background. Only "
          "give it a clean, gentle photographic finish: smooth natural skin, soft natural hair, soft even studio light. "
          "Her facial expression is exactly the one in <image1>, just as strong, never the expression of <image2>. "
          "Her hair color and her skin tone and finish are exactly as in the photo <image2> of the same woman; take "
          "only the hair color and the skin and photo finish from <image2>, not its pose, expression or framing.")


def color_ref(girl, word):
    """Her original uniform photo of the mood the feeling photo was made from (nearest remaining mood if removed):
    hair colour and skin finish only. The preview of 2026-11-20 used her sad photo for every word, and its calm
    expression bled in (sayori/desperate lost her open mouth, natsuki/noted her grin)."""
    return fp.ref_name(girl, word)


def white_input(path, name):
    os.makedirs(os.path.join(ub.INPUT, SRC_SUB), exist_ok=True)
    im = Image.open(path).convert("RGBA")
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
    bg.alpha_composite(im)
    bg.convert("RGB").save(os.path.join(ub.INPUT, SRC_SUB, name))
    return f"{SRC_SUB}/{name}"


# Expression details the clean-up loses unless they are named (eye checks of 2026-11-20: winks and closed eyes opened,
# tear wording by word ADDED tears to natsuki/despair). Named only where the original photo shows them (REPO_ddlc:
# "add the tear wording only where her original photo actually shows tears ... the same for winks and closed eyes").
# Read by eye from each original (faces_yuri.png, faces_monika.png); the retry wording is REPO_ddlc's.
_CLOSED = "Both of her eyes are closed, exactly as in <image1>. "
_WINK = "She is winking: one eye closed, the other eye open, exactly as in <image1>. "
_SIDE = "Her eyes look to the side, away from the camera, exactly as in <image1>. "
_DOWN = "Her eyes look down, exactly as in <image1>. "
_HALF = "Her eyelids are half-lowered, exactly as in <image1>. "
_TEARS = "Keep the tear streaks on her cheeks exactly as they are in <image1>. "
EXPR = {
    "sayori": {"anguished": _TEARS, "broken": _TEARS, "despair": _TEARS, "wounded": _TEARS,
               # the short wording gave a plain sad face without the smile (2026-11-20, seeds 42 / 7 / 1234)
               "devastated": "Her big blue eyes are wide open and glistening, looking at the viewer, with tears on both "
                             "cheeks. A small, tight, held-back smile through her tears: lips only slightly parted with "
                             "just a thin line of upper teeth, no lower teeth, the corner on her left a little higher; "
                             "head tilted to one side, exactly as in <image1>. Not a broad or happy grin, not a pout and "
                             "not a crying mouth. ",
               "relaxed": "Winking, one eye closed, the other eye open. ",
               # look match (2026-11-22), read from the original by eye at 3x; test 1 came out weaker (a smaller
               # mouth, cheeks barely puffed), so the size is named against <image1>. Nervous test 2 ("as wide and as
               # tall", "her tongue showing") overshot: mouth height 0.50 eye spacings against the original's 0.37;
               # test 3 ("only a little open ... a row of upper teeth") got the size (0.353-0.357) but made a toothy grin
               # with the teeth together on seeds 42, 7 and 1234, so the shape is described part by part; test 4
               # ("a small rounded 'ah'") got the shape but round: height 0.41-0.46, width 0.62-0.65 against 0.37 / 0.71;
               # test 5 ("a wide, shallow 'ah'") opened it more (0.46-0.50; mouth / face height 0.217-0.221 against
               # 0.189). Test 3's "only a little open" was the one wording that held the size, so it leads here.
               # Test 7 (this wording without the width) held the height (0.188) but came out narrow and quiet (width
               # 0.63 against 0.71, relaxed lips, little tongue; DDLC: the original is a wide, eager, keyed-up "ah")
               # round 8 (this line with "only a little open" first) passed on uniform seed 7, but fashion opened taller on
               # all three seeds (+0.02 mouth / face height, a big oval "ah"): the limit leads the mouth phrase (DDLC)
               # round 10 (the limit first) moved it only 0.006: "parted into a wide oval" asked for the shape that failed;
               # round 11 asks for a narrow opening, the lower lip close under the upper teeth (DDLC)
               # round 11 kept "the lower lip drawn down so her pink tongue shows across the bottom", which pulls the other
               # way; from the mouth repaint on: "a little of her pink tongue showing behind her lower lip" (DDLC)
               "full__nervous": "Her head is tilted to one side; her eyes are wide open and look at the viewer. Her "
                                "mouth is open only as much as in <image1>: a small nervous opening that shows her "
                                "upper teeth, NOT opened taller, wider or rounder than in <image1>, not a shout. It is "
                                "an anxious, keyed-up half-smile, as wide as in <image1>: her lips are parted only a "
                                "little, in a narrow opening much wider than it is tall, her lower lip close under her "
                                "upper teeth, the upper lip lifted to show her upper teeth and a little of her pink "
                                "tongue showing behind her lower lip, as in <image1>; no lower teeth are visible and her teeth are apart, not a grin and not a gasp. "
                                "It is exactly as open as in <image1>: not taller and not smaller. ",
               # pouting test 2 ("round and fully puffed out ... as big as") overshot: face width at mouth level 1.73
               # eye spacings against the original's 1.63 (test 1 was too flat)
               # test 5 seed 7 had the pucker right; its cheeks puffed a little less than the original low down, where
               # the original bulges out to the jaw line beside the mouth (DDLC at 4x)
               # the rest of the group, read from each original by eye (uniform and fashion show the same face)
               # DDLC (2026-11-22, both outfits at face size): blushing's eyes are big and round, not squinting, and the
               # blush is the feeling itself; annoyed's cheeks ARE puffed low down like pouting, but with flat lips
               # round 8 (seed 7, both outfits) had the eyes, smile and tilt right, but two saturated round pink patches;
               # the original's blush is soft and blended, rosiest on her right cheek around the shine (DDLC)
               "full__blushing": "Her head is tilted to one side and she looks at the viewer with a happy open smile: "
                                 "her eyes big, round and open, the lower lids only slightly lifted by the smile; a "
                                 "soft, blended rosy blush, strongest on her right cheek around the small white shine "
                                 "and lighter on her other cheek, as in <image1>: not round painted patches, not "
                                 "stronger; the small white shine on her cheek kept as in <image1>, no more; her mouth "
                                 "is open in a happy smile with her upper teeth showing and no lower teeth, exactly as "
                                 "open as in <image1>: not wider, not taller and not smaller. ",
               # round 9's "flat pout, the corners not pulled down" gave a flat pressed line curving down, a grumpy frown;
               # the original's lips are bunched toward the middle in a pursed "hmph" (DDLC, round 10: mouth only)
               # round 8 ("brows a little lowered and drawn in") brought an angry frown with a crease between the brows,
               # the mouth corners turned down and the cheeks less ballooned than the original (DDLC)
               "full__annoyed": "A sulky, annoyed stare: her brows only a little lowered, NOT drawn together into a "
                                "frown, no crease between the brows, her eyes open and staring flatly at the viewer; "
                                "her lips pushed forward and bunched toward the middle in a small pursed 'hmph' "
                                "pout, the upper lip pushed out a little over the lower lip, the mouth corners level and "
                                "tucked in, as in <image1>; not a flat line, not a frown, not a kiss; her cheeks puffed "
                                "with air low down so her face bulges outward beside and below her mouth, with a small crease at the "
                                "jaw, exactly as in <image1>: not more and not less. ",
               # test 7 seed 7 had the right lips but only gently full cheeks, a soft kiss-pucker; the original is a
               # sulky ballooned pout (DDLC, whole face)
               "full__pouting": "A sulky, ballooned pout. Her eyes are open and look at the viewer; her lips are pushed "
                                "forward and pressed together in a round pucker; her cheeks are blown up with air, "
                                "bulging out so the outline of her face pushes outward beside her mouth, with a small "
                                "crease where the bulge meets her jaw, exactly as in <image1>: not more and not less. ",
               "tired": "A small sleepy yawn, her mouth a little open in a small round shape, exactly as in <image1>; not a wide yawn. "},
    "natsuki": {"despair": "There are no tears on her face. ", "accepting": "Both of her eyes are fully closed, exactly as in <image1>; she is NOT winking. ", "encouraging": _WINK,
                "matter-of-fact": _WINK,
                # fashion clean of 2026-11-22: seeds 42, 7 and 1234 wiped the tears; seed 42 softened the frown
                # naming them plainly then overshot (long tear streams, a stronger grimace), so: as many, as strong
                "tearful": "A few small tears on her cheeks, exactly as in <image1>: the same number and size of tears, "
                           "no long streams and no more tears than in <image1>. ",
                # "grimace" made a furrowed crying face on seeds 42, 7 and 1234 (2026-11-22); describe her face instead
                "desperate": "Her brows are raised in the middle and drawn a little together, and her mouth is slightly "
                             "open showing her lower teeth, the lips pulled a little to one side: a strained, worried "
                             "look exactly as in <image1>. She is not crying, and her brow is not deeply furrowed. ",
                # seed 42 dulled her eyes to brown (a 8 / 14 against the uniform twin's 20); the twin's tear was
                # already missing in the fashion try
                # "clear bright pink" + "a single small tear" overshot (vivid magenta eyes, two round tear beads)
                # seeds 42, 7, 1234, 555 and 31 all painted the waving fingers slim with pointed tips (2026-11-22)
                "perfunctory": "Her raised waving hand has normal, full-width fingers with rounded fingertips and short "
                               "nails, exactly as in <image1>; the fingers are not thin, not long and not pointed. "
                               # with the finger words alone her eyes came out weak pink (a 5 / 13 against 20 / 21)
                               "Her eyes are the same soft pink-red as in <image2>, with a dark rim; not dull or brown, "
                               "and not brighter. ",
                "masking": "Her eyes are the same soft pink-red as in <image2>, with a dark rim; not brown, and not "
                           "brighter or more vivid. One tiny tear glint just under her left eye, barely visible; no drops. "},
    "yuri": {"defeat": _CLOSED, "peaceful": _CLOSED, "ecstatic": _CLOSED, "teasing": _WINK, "burden": _DOWN,
             "deflated": _DOWN, "anticlimactic": _SIDE,
             "elated": "A big open-mouthed smile showing her teeth, exactly as in <image1>. ",
             "euphoric": "A big open-mouthed smile showing her teeth, exactly as in <image1>. "},
    "monika": {"bittersweet": _CLOSED, "dismissal": _CLOSED, "flabbergasted": _CLOSED, "tentative": _CLOSED,
               # round 1 also copied <image2>'s upright pose with a held-out hand (4 of 6 tries); LOOK["monika"] names
               # her leaning pose. Her bow: the smile originals wear a big white bow and the frown originals a white bow
               # behind her head plus a small clip; rounds 2-3 wrongly asked for "NO big white bow" (2026-11-22)
               # her "full" pose (look match, Fix 3 of 2026-11-22): she leans forward with her head tilted (the pose
               # stays); part by part, from the originals at face size (uniform and fashion show the same faces)
               # round 1 ("lips closed and pushed a little forward in a small pout") gave a puckered kiss on all
               # three seeds; the original is a small closed mouth, a little lopsided, with a dimple at one corner
               "full__playful-frown": ("A sly, sulky little look. Her eyes are open and look at the viewer, as wide "
                                       "open as in <image1>, not wider and not narrower; her brows relaxed as in "
                                       "<image1>; her mouth small, the lips closed and relaxed, one corner pulled in a "
                                       "little with a small dimple beside it, so the mouth is a little lopsided, as in "
                                       "<image1>; her lips are NOT pushed forward or puckered; her cheeks relaxed, not "
                                       "puffed. Exactly as strong as in <image1>: not weaker and not stronger, not a "
                                       "kiss, not a pout and not a smile. "),
               "full__playful-smile": ("A playful closed-mouth smile. Her eyes are open and look at the viewer, as wide "
                                       "open as in <image1>, the lower lids only slightly lifted by the smile; her "
                                       "brows relaxed as in <image1>; her lips closed in a gentle smile with both "
                                       "corners turned up and a small dimple at each corner, as in <image1>, no teeth "
                                       "showing; her cheeks lifted a little by the smile. Exactly as strong as in "
                                       "<image1>: not weaker and not stronger, not a grin and not a smirk. "),
               "mischievous": _WINK, "evasive": _SIDE, "speculative": _SIDE, "despair": _TEARS,
               # retries after REPO_ddlc's check of 2026-11-20: these became winks
               "humble": "Both of her eyes are fully closed, exactly as in <image1>; she is NOT winking. ",
               "snarky": "Both of her eyes are fully closed, with a smug smile, exactly as in <image1>; she is NOT winking. ",
               "sly": ("Both eyes stay open, with the eyelids half lowered, looking to the side, exactly as in <image1>; "
                       "she is NOT winking. "),
               "ashamed": ("One eye is a narrowed, half-open squinting eye, still open, and the other eye open, with a "
                           "wide grin, glancing aside, exactly as in <image1>; she is NOT winking. "),
               # retries after the eye check of 2026-11-20 (check_monika_1-3.png); "half-lowered" alone came out as a wink
               "catching": "Both of her eyes are fully closed, exactly as in <image1>; she is NOT winking. ",
               "calculated": ("Both eyes stay open, with the upper eyelids half lowered in a narrow, knowing look, exactly "
                              "as in <image1>; she is NOT winking and neither eye is closed. "),
               "ominous": ("Both eyes stay open, with the upper eyelids half lowered in a narrow, knowing look and a thin "
                           "smile, exactly as in <image1>; she is NOT winking and neither eye is closed. "),
               # the short wording gave a friendly cheerful smile (2026-11-20, seeds 42 / 7 / 1234)
               # round 2 ("almost white irises", "wide grin") overshot: glowing white eyes, a wide-open laugh
               "twisted": ("Her eyes are narrowed almost to slits in a squinting smile: the upper lids cover the top "
                           "third of the irises and the lower lids are pushed up by her raised cheeks, with thick dark "
                           "eyeliner; pale grey-brown irises with sharp white glints, not white or glowing. Her lips are "
                           "stretched wide but parted only a little; her upper teeth show in a row, and her tongue rests "
                           "just under them and fills the bottom of her mouth; no lower teeth are visible; not laughing "
                           "and not open wide, exactly as in <image1>. The smile does not reach her eyes: sinister, not gleeful, pretty or cheerful; she is "
                           "NOT winking and her eyes are not closed. "),
               "crazed": ("Wide-open staring eyes with white showing around the irises and a wide manic grin showing her "
                          "teeth, exactly as in <image1>. "),
               "repulsed": ("A disgusted grimace, exactly as in <image1>: nose wrinkled, upper lip raised, clenched teeth "
                            "showing, brows drawn together. "),
               "focused": ("A focused frown, exactly as in <image1>: brows drawn down and together, eyes narrowed and "
                           "intent. ")},
}


# Words whose originals have both eyes open (half-lowered) or both closed: a wink is unwanted (REPO_ddlc, 2026-11-20).
NOT_WINKING = {("monika", w) for w in ("catching", "calculated", "ominous", "twisted", "humble", "snarky", "sly")} |               {("yuri", "ecstatic"), ("natsuki", "accepting"), ("monika", "ashamed")}


def job(src, ref, seed, cfg=CFG, girl="", word="", look=False):
    p = PROMPT + " " + (LOOK[girl] if look else "") + EXPR.get(girl, {}).get(word, "")
    j = tp.job(src, ref, p, "ddlc_grain_clean/clean", seed)
    j["7"]["inputs"]["resolution"] = WORK
    j["7"]["inputs"]["negative_prompt"] = NEG + (", winking, one eye closed" if (girl, word) in NOT_WINKING else "")
    j["8"]["inputs"]["cfg"] = cfg
    return j


def grain_of(img):
    tmp = os.path.join(LOGDIR, "pictures", "_grain_check.png")
    img.save(tmp)
    return mpg.grain(tmp)


def finish(out, girl, lim, edge=True):
    """The edge clean (left out for --mouth: the try it starts from is already cleaned, and a second clean ate about
    10,000 outline pixels on the first mouth repaint, 2026-11-22), then the grain check. Returns (photo or None, grain, why). The face is the cleaned repaint's
    (column 5 on logs/ddlc_grain_fix_2026-11-19/features/keep_test_sheet.png): the user chose it on 2026-11-20 (Q177 = 2,
    "column 5 is the best version not column six"), so the original's features are NOT pasted back; the pasting
    step that was tried is kept as a record in logs/ddlc_grain_fix_2026-11-19/features/ddlc_face_keep.py."""
    if edge:
        out = clean(out)
    g = grain_of(out)
    if g > lim[girl]:
        return None, g, f"grain {g:.2f} over the limit {lim[girl]:.2f}"
    return out, g, "under the limit"


SOLID = 250    # alpha counted as solid: the background remover leaves her body at 253, not 255
START_IN = 4   # px in from any see-through pixel before the original's mouth area may enter the starting picture
NEAR_EDGE = 12  # px from a see-through pixel where whitened() looks for background flecks
MOUTH_RX, MOUTH_RY = 0.62, 0.42   # the repainted oval around the mouth, in eye spacings (mouth width is about 0.65)
MOUTH_SOFT = 0.08                  # its soft edge (blur radius), in eye spacings
_FIT = list(range(52, 72)) + list(range(72, 87)) + list(range(0, 33, 2))   # mouth, nose, jaw points for the line-up


def _points(img):
    """The 106 face points and the eye spacing of the biggest face, on white."""
    bg = Image.new("RGBA", img.size, (255, 255, 255, 255))
    bg.alpha_composite(img.convert("RGBA"))
    f = mec.biggest_face(np.asarray(bg.convert("RGB")))
    lm = f.landmark_2d_106
    return lm, float(np.hypot(*(lm[87:97].mean(0) - lm[33:43].mean(0)))), bg.convert("RGB")


def look_ref(girl, path, cref):
    """Her column-5 look photo as <image2>: whole, or for LOOK_CROP only a head-and-shoulders box (from 0.6 eye spacings
    above her brows to 1.3 below her chin, 1.55 each side of her face: her face, make-up, eyes and the colour of her
    fringe and side locks, as little of her bow and no arms), kept at its own place and size on the full photo with
    everything else white. A small cut-out crop was tried first: it pulled the framing in (11 of 13 refusals were the
    same pose drawn bigger, x1.15-1.45); in place, 1 of 4 was refused (Monika's fashion smile, 2026-11-23)."""
    if girl not in LOOK_CROP:
        return white_input(path, f"{girl}__lookref__{cref}")
    lm, sp, rgb = _points(Image.open(path))
    brow, chin, cx = min(lm[43:52, 1].min(), lm[97:106, 1].min()), lm[0:33, 1].max(), lm[0:33, 0].mean()
    os.makedirs(os.path.join(ub.INPUT, SRC_SUB), exist_ok=True)
    box = (int(cx - 1.55 * sp), int(brow - 0.6 * sp), int(cx + 1.55 * sp), int(chin + 1.3 * sp))
    name = f"{girl}__lookref_inplace__{cref}"
    out = Image.new("RGB", rgb.size, (255, 255, 255))
    out.paste(rgb.crop(box), box[:2])
    out.save(os.path.join(ub.INPUT, SRC_SUB, name))
    return f"{SRC_SUB}/{name}"


def _oval(size, centre, sp, grow=0.0, soft=True, rx=MOUTH_RX):
    m = Image.new("L", size, 0)
    rx, ry = (rx + grow) * sp, (MOUTH_RY + grow) * sp
    ImageDraw.Draw(m).ellipse((centre[0] - rx, centre[1] - ry, centre[0] + rx, centre[1] + ry), fill=255)
    return m.filter(ImageFilter.GaussianBlur(MOUTH_SOFT * sp)) if soft else m


def mouth_start(try_img, orig_img, name, rx=MOUTH_RX, dx=0.0):
    """The starting picture and the repaint mask for --mouth (see the top of this file). Returns the two input names
    for ComfyUI (both at the working size) and the soft oval used to lay the repaint back into the try."""
    import cv2
    lt, sp, try_rgb = _points(try_img)
    lo, _, orig_rgb = _points(orig_img)
    M, _ = cv2.estimateAffinePartial2D(lo[_FIT].astype(np.float32), lt[_FIT].astype(np.float32))
    warped = cv2.warpAffine(np.asarray(orig_rgb), M, try_img.size, borderValue=(255, 255, 255))
    centre = lt[52:72].mean(0) + (dx * sp, 0)     # dx: the oval moved sideways, in eye spacings (+ = to the right)
    soft = _oval(try_img.size, centre, sp, rx=rx)
    # only where both photos are solid, a few px in from any see-through pixel: the original's white background
    # fringe in the gap between a hair strand and her jaw came in here and survived the repaint as a white fleck
    # (fashion annoyed, 2026-11-22); there the start keeps the try's own pixels
    a_o = cv2.warpAffine(np.asarray(orig_img.convert("RGBA").getchannel("A")), M, try_img.size, borderValue=0)
    both = ((a_o >= SOLID) & (np.asarray(try_img.getchannel("A")) >= SOLID)).astype(np.uint8)
    both = cv2.erode(both, np.ones((2 * START_IN + 1, 2 * START_IN + 1), np.uint8))
    w = (np.asarray(soft, np.float32) / 255 * both)[..., None]
    # the original's colours moved to the try's colours inside the oval (Lab mean and spread)
    sel = w[..., 0] > 0.5
    lab_o = cv2.cvtColor(warped, cv2.COLOR_RGB2LAB).astype(np.float32)
    lab_t = cv2.cvtColor(np.asarray(try_rgb), cv2.COLOR_RGB2LAB).astype(np.float32)
    mo, so = lab_o[sel].mean(0), lab_o[sel].std(0) + 1e-3
    mt, st = lab_t[sel].mean(0), lab_t[sel].std(0)
    lab_o = np.clip((lab_o - mo) / so * st + mt, 0, 255).astype(np.uint8)
    moved = cv2.cvtColor(lab_o, cv2.COLOR_LAB2RGB).astype(np.float32)
    start = (moved * w + np.asarray(try_rgb, np.float32) * (1 - w)).astype(np.uint8)
    os.makedirs(os.path.join(ub.INPUT, SRC_SUB), exist_ok=True)
    big = (WORK, WORK)
    Image.fromarray(start).resize(big, Image.LANCZOS).save(os.path.join(ub.INPUT, SRC_SUB, name + "_mouthstart.png"))
    hard = _oval(try_img.size, centre, sp, grow=0.12, soft=False, rx=rx)      # a little wider than the soft edge
    hard.convert("RGB").resize(big, Image.LANCZOS).save(os.path.join(ub.INPUT, SRC_SUB, name + "_mouthmask.png"))
    return f"{SRC_SUB}/{name}_mouthstart.png", f"{SRC_SUB}/{name}_mouthmask.png", soft


OUTLINE_DIFF = 0.35            # a look-match try whose body outline differs from the original's by more than this share
OUTLINE_AREA = (0.85, 1.15)    # or whose outline area is outside this ratio took another pose (from <image2>)


def outline_change(out, start):
    """Refusal reason, or None, for a look-match try whose body outline is not the original's: Monika's round 1 of
    2026-11-22 copied <image2>'s upright pose in 4 of 6 tries with her eyes on the same spot, so fp.check let them
    through; in round 3 it caught the same lean drawn closer or farther (area x1.36-1.44). DDLC measured: copied poses 77-123% different with area 1.36-1.60; kept poses 8-17% with 1.00-1.02;
    Sayori's installed remakes 11-20%."""
    a = np.asarray(start.convert("RGBA").getchannel("A")) > 128
    b = np.asarray(out.convert("RGBA").getchannel("A")) > 128
    diff, area = float((a ^ b).sum() / a.sum()), float(b.sum() / a.sum())
    if diff > OUTLINE_DIFF or not OUTLINE_AREA[0] <= area <= OUTLINE_AREA[1]:
        return f"her body outline is not the original's ({diff:.0%} different, area x{area:.2f}): another pose or size"
    return None


HEAD_SIZE = 0.10              # a look-match try whose eye spacing differs from the original's by more than this share


def head_size_change(out, start):
    """Refusal reason, or None, for a look-match try whose head grew or shrank: the eye spacing from the 106 face
    points, in pixels on the 960 photo. Monika's round-3 smile seed 7 kept her outline but her head grew x1.29
    (DDLC, 2026-11-22); Sayori's 8 installed remakes are x1.01-1.09."""
    r = _points(out)[1] / _points(start)[1]
    if abs(r - 1) > HEAD_SIZE:
        return f"her head is another size (eye spacing x{r:.2f})"
    return None


def whitened(out, base):
    """How many pixels within NEAR_EDGE px of a see-through pixel turned whitish (lightness over 88 and more than 8
    lighter than the try): the check that would have caught the jaw-line fleck of 2026-11-22."""
    import cv2

    def light(im):
        bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
        bg.alpha_composite(im)
        return cv2.cvtColor(np.asarray(bg.convert("RGB")), cv2.COLOR_RGB2LAB)[..., 0].astype(np.float32) * 100 / 255
    solid = (np.asarray(base.getchannel("A")) >= SOLID).astype(np.uint8)
    near = cv2.distanceTransform(solid, cv2.DIST_L2, 5) <= NEAR_EDGE
    lo, lb = light(out), light(base)
    return int((near & (lo > 88) & (lo - lb > 8)).sum())


EDGE_KEEP, EDGE_FULL = 4, 10   # px from a see-through pixel: the try kept as it is up to here, the repaint full from here


def keep_solid(soft, base):
    """The oval, faded out toward her outline: 0 up to EDGE_KEEP px from a see-through pixel, rising smoothly to 1 at
    EDGE_FULL px, so her outline always stays the try's own. A hard cut 2 px in first stopped dark specks in the
    see-through rim (fashion annoyed, 2026-11-22), but a repaint that darkens the skin by about 3 points then left the
    untouched rim lighter, a faint line just inside her jaw (Monika's uniform frown, DDLC at 10x, 2026-11-23)."""
    import cv2
    solid = (np.asarray(base.getchannel("A")) >= SOLID).astype(np.uint8)
    t = np.clip((cv2.distanceTransform(solid, cv2.DIST_L2, 5) - EDGE_KEEP) / (EDGE_FULL - EDGE_KEEP), 0, 1)
    w = t * t * (3 - 2 * t)
    return Image.fromarray((np.asarray(soft, np.float32) * w).astype(np.uint8))


def mouth_job(start, mask, ref, seed, strength, cfg=CFG, girl="", word=""):
    """job() repainting only the mouth oval of the starting picture, at this strength."""
    j = job(start, ref, seed, cfg, girl, word, look=True)
    j["15"] = {"class_type": "LoadImage", "inputs": {"image": start}}
    j["16"] = {"class_type": "VAEEncode", "inputs": {"pixels": ["15", 0], "vae": ["4", 0]}}
    j["17"] = {"class_type": "LoadImageMask", "inputs": {"image": mask, "channel": "red"}}
    j["18"] = {"class_type": "SetLatentNoiseMask", "inputs": {"samples": ["16", 0], "mask": ["17", 0]}}
    j["8"]["inputs"]["latent_image"] = ["18", 0]
    j["8"]["inputs"]["denoise"] = strength
    return j


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", required=True, choices=SETS)
    ap.add_argument("items", nargs="*", help="girl:word[,word]")
    ap.add_argument("--grainy", default="", help="girl: take her words from REPO_ddlc/work/too_grainy.json")
    ap.add_argument("--max", type=int, default=0, help="stop after this many photos (short foreground chunks)")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--seeds", default="42,7")
    ap.add_argument("--cfg", type=float, default=CFG)
    ap.add_argument("--mouth", default="", help="repaint only the mouth of this passed-look try (look sets)")
    ap.add_argument("--strength", type=float, default=0.5, help="--mouth: how much of the oval is painted over")
    # Monika's frown (2026-11-23): on her small tilted face the sly crease beside one mouth corner sat on the soft edge
    # of the 0.62 oval, so a 0.5 repaint left the mouth even; a wider oval moved toward that corner takes it in without
    # reaching her jaw edge on the other side
    ap.add_argument("--mouth-rx", type=float, default=MOUTH_RX, help="--mouth: the oval's half-width, eye spacings")
    ap.add_argument("--mouth-dx", type=float, default=0.0, help="--mouth: move the oval sideways, eye spacings (+ right)")
    a = ap.parse_args()
    folder, look, target = SETS[a.set]
    lim = mpg.limits()
    tp.PICS = os.path.join(LOGDIR, "pictures")
    logf = open(os.path.join(LOGDIR, "run.log"), "a", encoding="utf-8")

    def log(msg):
        line = time.strftime("%Y-%m-%d %H:%M:%S ") + msg
        print(line, flush=True)
        logf.write(line + "\n")
        logf.flush()

    items = list(a.items)
    if a.grainy:
        import json
        bad = json.load(open(os.path.join(fp.DDLC, "work", "too_grainy.json"), encoding="utf-8"))["too_grainy"]
        import re
        tried = set()
        if os.path.exists(os.path.join(LOGDIR, "run.log")):
            for line in open(os.path.join(LOGDIR, "run.log"), encoding="utf-8"):
                mm = re.search(rf" (?:NOT )?CLEANED {a.set} {a.grainy}/([\w-]+)", line)
                if mm:
                    tried.add(mm.group(1))
        todo = [w for w in bad.get(f"{folder}/{a.grainy}", []) if w not in tried]
        if todo:
            items.append(f"{a.grainy}:" + ",".join(todo))
    done = 0
    for it in items:
        girl, words = it.split(":")
        spot = target(girl) if target else None
        for word in words.split(","):
            if a.max and done >= a.max:
                return
            done += 1
            look = target is None
            if look:
                cref = LOOK_REF[girl] + ".png"
                ref = look_ref(girl, os.path.join(fp.DDLC, "DDLC_assets_uniform_extra_emotions", girl, cref), cref)
            else:
                cref = color_ref(girl, word)
                ref = white_input(os.path.join(fp.DDLC, "ddlc_assets_uniform", girl, cref), f"{girl}__colorref__{cref}")
            path = os.path.join(fp.DDLC, folder, girl, word + ".png")
            backup = os.path.join(LOGDIR, "originals", a.set, girl, word + ".png")
            closest = os.path.join(ub.REPO, "logs", "ddlc_fashion_feeling_photos_2026-11-19", "closest", girl, word + ".png")
            # always the original, also on a retry; a missing photo starts from the photo maker's closest try
            start = next((p for p in (backup, path, closest) if os.path.exists(p)), path)
            before = mpg.grain(start)
            if look:
                spot = fp.eye_spot(Image.open(start))
            if a.mouth:
                if not look:
                    sys.exit("--mouth is for the look sets (uniform_look, fashion_look)")
                base = Image.open(a.mouth).convert("RGBA")
                src, mask, soft = mouth_start(base, Image.open(start), f"{a.set}__{girl}__{word}", a.mouth_rx, a.mouth_dx)
            else:
                src = white_input(start, f"{a.set}__{girl}__{word}.png")
            best = None
            for seed in [int(s) for s in a.seeds.split(",")]:
                j = (mouth_job(src, mask, ref, seed, a.strength, a.cfg, girl, word) if a.mouth
                     else job(src, ref, seed, a.cfg, girl, word, look))
                raw_path = tp.run_job(j, f"clean_{a.set}__{girl}__{word}{'_mouth' if a.mouth else ''}_seed{seed}", log)
                if not raw_path:
                    continue
                raw = Image.open(raw_path).convert("RGBA").resize((960, 960), Image.LANCZOS)
                if a.mouth:     # the repainted oval laid into the try; outside it the try stays as it was
                    out = base.copy()
                    out.paste(raw, (0, 0), keep_solid(soft, base))
                    out.putalpha(base.getchannel("A"))
                    white = whitened(out, base)
                    if white:
                        log(f"refused {a.set} {girl}/{word} seed {seed}: {white} pixels near her outline turned "
                            "whitish (a background fleck)")
                        continue
                else:
                    out = fp.place(raw, *spot)
                why = fp.check(out, raw) or (outline_change(out, Image.open(start)) or head_size_change(
                    out, Image.open(start)) if look and not a.mouth else None)
                if why:
                    log(f"refused {a.set} {girl}/{word} seed {seed}: {why}")
                    continue
                out, g, why = finish(out, girl, lim, edge=not a.mouth)
                log(f"tried {a.set} {girl}/{word} seed {seed}: grain {before:.2f} -> "
                    f"{'%.2f' % g if g is not None else '?'} (limit {lim[girl]:.2f}); {why}")
                if out is not None:
                    best = (out, g, seed)
                    break
            if not best:
                log(f"{'PREVIEW FAILED' if a.preview else 'NOT CLEANED'} {a.set} {girl}/{word}: no try reached her limit; "
                    "the photo is left as it was")
                continue
            out, g, seed = best
            if a.preview:
                dest = os.path.join(LOGDIR, "preview", a.set, girl, word + ".png")
            else:
                keep = os.path.join(LOGDIR, "originals", a.set, girl, word + ".png")
                if not os.path.exists(keep):
                    os.makedirs(os.path.dirname(keep), exist_ok=True)
                    shutil.copy2(start, keep)
                dest = path
            tp.save_plain(out, dest)
            log(f"{'PREVIEW' if a.preview else 'CLEANED'} {a.set} {girl}/{word} seed {seed}: {before:.2f} -> {g:.2f} -> {dest}")


if __name__ == "__main__":
    main()
