"""DDLC extra feeling photos, batch 2 (REPO_ddlc session "ddlc-redux", 2026-11-19).

Instructions followed to the letter: REPO_ddlc/logs/extra_feeling_photos/INSTRUCTIONS.md. The list of photos is
REPO_ddlc/work/feeling_gaps.json (member -> feeling word, file to save to, example sentence).

Each photo: Qwen-Image 2.1 edit (same model and settings as ddlc_uniform_batch.py). <image1> = her College Uniform
photo whose mood is closest to the feeling (face, hair, uniform, camera distance), on white. The prompt keeps her face, hair and uniform and gives her a
new expression and a whole-body pose for the feeling (ddlc_feeling_poses.py, written from the example sentence),
with the view the rules ask for. The picture is made at <image1>'s size (960 x 960), the background is taken out
with ComfyUI's BiRefNet steps, and she is moved so her head sits where it sits in her uniform photos (same spot in
the game). A try is refused, and the next seed tried, if she is not cut off at the bottom edge (no feet rule) or her
head is not where it should be.

Usage: python ddlc_feeling_photos.py [--girl sayori,yuri] [--only word1,word2] [--redo] [--seeds 42,7,1234]
"""
import argparse
import functools
import json
import re
import os
import sys
import time

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ddlc_uniform_batch as ub  # noqa: E402  (shared settings, ComfyUI calls, uniform words)
import ddlc_title_photos as tp   # noqa: E402  (job builder, run_job, save_plain)
from ddlc_feeling_poses import POSES, VIEW, TONE_OF  # noqa: E402
from ddlc_edge_feather import clean  # noqa: E402  (light-rim removal, built in since 2026-11-20)

DDLC = os.path.join(ub.ROOT, "REPO_ddlc")
GAPS = os.path.join(DDLC, "work", "feeling_gaps.json")
LOGDIR = os.path.join(ub.REPO, "logs", "ddlc_feeling_photos_2026-11-19")
PICS = os.path.join(LOGDIR, "pictures")
SRC_SUB = "ddlc_feeling_src"
OUT_SUB = "ddlc_feeling"
NAMES = {"sayori": "Sayori", "natsuki": "Natsuki", "yuri": "Yuri", "monika": "Monika"}
# Some mood photos were removed on 2026-11-19 (never shown in the game); the nearest remaining mood stands in
# (REPO_ddlc: happy -> smiling, concerned -> worried, scared -> shocked or worried, blushing -> embarrassed/flustered).
NEAREST = {"happy": ["smiling"], "concerned": ["worried"], "scared": ["shocked", "worried"],
           "blushing": ["embarrassed", "flustered"]}

# Words asked for outside REPO_ddlc/work/feeling_gaps.json (REPO_ddlc, 2026-11-20); same fields as that list.
EXTRA = {
    "natsuki": [{"word": "averted_insecure", "file": "DDLC_assets_uniform_extra_emotions/natsuki/averted_insecure.png"}],
    "monika": [{"word": "curious", "file": "DDLC_assets_uniform_extra_emotions/monika/curious.png"}],
}

# Grain fix (logs/ddlc_grain_fix_2026-11-19/RECORD.md): made at 960 with cfg 1, the new poses came out over-sharpened
# and grainy (harsh speckled skin, wiry hair). Made at the model's working size and with guidance 2.5 plus these
# "don't want" words, they come out smooth like her original photos; the picture is scaled back to 960 afterwards.
WORK = 1328
CFG = 2.5
NEG = ("oversharpened, grainy, noisy, harsh skin texture, visible pores, wrinkles, speckled skin, wiry hair, "
       "aged face, gaunt face, washed out, faded colors")


def ref_name(girl, word, folder=None):
    """Her uniform photo used as <image1> (face, hair, uniform): the one whose mood is closest to the feeling."""
    mood = TONE_OF.get(word, "concerned")
    have = set(os.listdir(folder or os.path.join(DDLC, "ddlc_assets_uniform", girl)))
    for m in [mood] + NEAREST.get(mood, []):
        if f"relaxed__{m}.png" in have:
            return f"relaxed__{m}.png"
    raise SystemExit(f"{girl}/{word}: no photo for mood '{mood}' or its nearest moods")


def fixed_job(src, ref, p, prefix, seed):
    """tp.job with the grain fix (WORK, CFG, NEG)."""
    j = tp.job(src, ref, p, prefix, seed)
    j["7"]["inputs"]["resolution"] = WORK
    j["7"]["inputs"]["negative_prompt"] = NEG
    j["8"]["inputs"]["cfg"] = CFG
    return j

# Quiet, low-energy feelings (sad, tired, empty, numb, lost) still need the whole body (the REPO_ddlc check of
# 2026-11-19 sent back sayori/dazed, defeat, desolate and empty: arms at her sides, only the face changed).
LOW_ENERGY = ("Even though this is a quiet, low-energy feeling, her whole body shows it: her shoulders sag or curl in, "
              "her head bows or turns away, her weight sinks onto one hip or leg, and her hands DO something (hug "
              "herself, grip her arm, touch her face or neck, wrap around her middle); her arms are not hanging "
              "straight down and not held out from her body as in <image1>. ")

# Each member's plain uniform pose counts as "just standing" (REPO_ddlc checks of 2026-11-19): Natsuki's is both
# hands on her hips, Yuri's is both hands behind her back, Sayori's and Monika's are arms held a little out at the sides.
PLAIN = {
    "natsuki": "Her hands are not both resting on her hips as in <image1>. ",
    "yuri": "Her hands are not hidden behind her back; both hands are in front of her body and visible. ",
    "sayori": "Her arms are not held a little out from her sides as in <image1>. ",
    "monika": ("Her arms are not hanging down a little out from her sides with open hands as in <image1>, and her "
               "hands are not folded low in front of her skirt. "),
}

VIEW_WORDS = {
    "three-quarter": ("Three-quarter view, as in her uniform photos: her hips, torso and shoulders are turned about 45 "
                      "degrees to one side, so one shoulder is nearer the camera than the other and her body does not "
                      "face the camera square on; her head is turned the same way, with her eyes looking toward the "
                      "camera. The pose is done in this turned position."),
    "three-quarter-away": ("Three-quarter view, as in her uniform photos: her hips, torso and shoulders are turned about "
                           "45 degrees to one side; her head is turned further away and a little down, and her eyes "
                           "look down and away to the side, NOT at the camera. The pose is done in this turned position."),
    "front": "She faces the camera straight on.",
    "side": "She is seen from the side, in profile.",
}


def prompt(girl, word, pose, view):
    name = NAMES[girl]
    return (f"Make a new photo of the same young woman, {name}, from <image1>, showing the feeling '{word}' with her "
            f"face and her whole body. {pose} {VIEW_WORDS[view]} "
            "Her facial expression is new and clearly shows this feeling; it is not the expression from <image1> "
            "unless the feeling calls for it. "
            "Her pose, arms, hands, fingers, shoulders, neck, head turn, torso, hips and legs all show this feeling; "
            "she does not just stand with her arms hanging at her sides. "
            + PLAIN[girl] + (LOW_ENERGY if TONE_OF.get(word) == "sad" else "") +
            "Keep exactly the same as in <image1>: who she is (her face shape and features), eye color, skin, hair color, hairstyle and hair "
            "accessories, and her college uniform. "
            + ub.uniform_words(name).replace("exactly as drawn in <image2>", "exactly as she wears it in <image1>") +
            "Keep the same camera distance and framing as <image1>: she is the same size in the picture, the top of "
            "her head near the top, and the picture is cut off at her upper thighs below the skirt, so her knees, "
            "lower legs and feet are not in the picture. Plain white background, the same soft studio lighting, a "
            "realistic photograph.")


_FACES = None


def eye_spot(img):
    """The point midway between her two eyes, in pixels, or None if no face is found.

    Found with InsightFace's face finder (buffalo_l, detection only, on the processor so it does not compete with
    ComfyUI for the graphics card), on the picture laid on white. Placing by the eyes replaced placing by the top of
    her outline (2026-11-19): raised hands, and then raised arms thick at the shoulder, were taken for the top of her
    head and she was moved too low (sayori/exuberant, natsuki/victorious)."""
    global _FACES
    if _FACES is None:
        from insightface.app import FaceAnalysis
        _FACES = FaceAnalysis(name="buffalo_l", root=os.path.join(ub.REPO, "models", "insightface"),
                              allowed_modules=["detection"], providers=["CPUExecutionProvider"])
        _FACES.prepare(ctx_id=-1, det_size=(640, 640))
    bg = Image.new("RGBA", img.size, (255, 255, 255, 255))
    bg.alpha_composite(img.convert("RGBA"))
    faces = _FACES.get(np.asarray(bg.convert("RGB"))[:, :, ::-1])
    if not faces:
        return None
    k = max(faces, key=lambda f: f.det_score).kps
    return float((k[0][0] + k[1][0]) / 2), float((k[0][1] + k[1][1]) / 2)


@functools.lru_cache(maxsize=None)
def target(girl):
    """Where her eyes sit in her uniform photos: the middle value over all of them."""
    folder = os.path.join(DDLC, "ddlc_assets_uniform", girl)
    spots = [eye_spot(Image.open(os.path.join(folder, f))) for f in os.listdir(folder)]
    spots = np.array([e for e in spots if e])
    return float(np.median(spots[:, 0])), float(np.median(spots[:, 1]))


def place(img, tx, ty):
    """Move her so her eyes sit on the target; nothing is scaled (same camera distance). None if no face is found."""
    e = eye_spot(img)
    if e is None:
        return None
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    out.paste(img, (round(tx - e[0]), round(ty - e[1])), img)
    return out


EDGE_ROWS = 8     # check() looks at the row this far above the bottom edge
EDGE_WIDTH = 60   # px of solid body in that row that mean she runs off the bottom (both thighs are wider than this)


def check(img, raw):
    """Refuse a try that breaks the no-feet framing or puts her at another size."""
    if img is None:
        return "her face was not found, so she cannot be placed"
    ra = np.asarray(raw.getchannel("A")) >= 128
    bottom = np.nonzero(ra.any(1))[0].max()
    # the background remover fades the last few rows at the picture's edge, so a body cut off by the bottom edge can
    # end 4-5 rows short (monika/twisted clean seed 7, 2026-11-22: thighs 175 px wide at row 955, rows 956-959 faded);
    # legs or feet that end inside the picture are narrow or gone EDGE_ROWS rows above the bottom instead
    if bottom < raw.height - 3 and ra[raw.height - EDGE_ROWS].sum() < EDGE_WIDTH:
        return f"not cut off at the bottom (her outline ends at row {bottom} of {raw.height}: legs or feet show)"
    a = np.asarray(img.getchannel("A")) >= 128
    if a[:, :2].sum() + a[:, -2:].sum() > 4000:
        return "too much of her is cut off at the sides"
    if a[:2].sum() > 100:
        return "her raised hands are cut off at the top edge"
    return None


def items(girls, only):
    gaps = json.load(open(GAPS, encoding="utf-8"))
    for girl in girls:
        for e in gaps[girl] + EXTRA.get(girl, []):
            if only and e["word"] not in only:
                continue
            yield girl, e["word"], os.path.join(DDLC, *e["file"].split("/"))


def ref_input(girl, ref):
    os.makedirs(os.path.join(ub.INPUT, SRC_SUB), exist_ok=True)
    name = f"{girl}__{ref}"
    im = Image.open(os.path.join(DDLC, "ddlc_assets_uniform", girl, ref)).convert("RGBA")
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
    bg.alpha_composite(im)
    bg.convert("RGB").save(os.path.join(ub.INPUT, SRC_SUB, name))
    return f"{SRC_SUB}/{name}"


def kept_seeds():
    """The seed each finished photo was kept from, read from run.log (the last OK or KEPT line wins)."""
    kept = {}
    for line in open(os.path.join(LOGDIR, "run.log"), encoding="utf-8"):
        m = re.search(r" (?:OK|KEPT) (\w+__[\w-]+) seed (\d+)", line)
        if m:
            kept[m.group(1)] = m.group(2)
    return kept


def place_again(girls, only, log):
    kept = kept_seeds()
    for girl, word, dest in items(girls, only):
        name = f"{girl}__{word.replace(' ', '_')}"
        if not os.path.exists(dest) or name not in kept:
            continue
        raw = Image.open(os.path.join(PICS, f"{name}_seed{kept[name]}_raw.png")).convert("RGBA")
        out = place(raw, *target(girl))
        why = check(out, raw)
        if out is None:
            log(f"NOT PLACED AGAIN {name}: {why}; the file is left as it was")
            continue
        tp.save_plain(clean(out), dest)
        log(f"PLACED AGAIN {name} seed {kept[name]}" + (f" - NOTE: {why}" if why else ""))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--girl", default="sayori,natsuki,yuri,monika")
    ap.add_argument("--only", default="")
    ap.add_argument("--redo", action="store_true", help="make it again even if the file is already there")
    ap.add_argument("--seeds", default="42,7,1234")
    ap.add_argument("--place-again", action="store_true",
                    help="no new pictures: place every finished photo again from its kept raw picture")
    a = ap.parse_args()
    girls = a.girl.split(",")
    only = set(w for w in a.only.split(",") if w)
    seeds = [int(s) for s in a.seeds.split(",")]
    os.makedirs(PICS, exist_ok=True)
    logf = open(os.path.join(LOGDIR, "run.log"), "a", encoding="utf-8")

    def log(msg):
        line = time.strftime("%Y-%m-%d %H:%M:%S ") + msg
        print(line, flush=True)
        logf.write(line + "\n")
        logf.flush()

    tp.PICS = PICS                     # run_job keeps the raw pictures here
    if a.place_again:
        place_again(girls, only, log)
        return
    refs, spots = {}, {}
    for girl, word, dest in items(girls, only):
        if os.path.exists(dest) and not a.redo:
            continue
        if word not in POSES[girl]:
            log(f"SKIP {girl} {word}: no pose written for it")
            continue
        if girl not in spots:
            spots[girl] = target(girl)
        ref = ref_name(girl, word)
        if (girl, ref) not in refs:
            refs[girl, ref] = ref_input(girl, ref)
        view = VIEW.get(girl, {}).get(word) or ("front" if girl == "monika" else "three-quarter")
        p = prompt(girl, word, POSES[girl][word], view)
        name = f"{girl}__{word.replace(' ', '_')}"
        done = False
        for seed in seeds:
            t0 = time.time()
            raw_path = tp.run_job(fixed_job(refs[girl, ref], None, p, f"{OUT_SUB}/{name}", seed), f"{name}_seed{seed}", log)
            if not raw_path:
                continue
            raw = Image.open(raw_path).convert("RGBA")
            if raw.size != (960, 960):
                raw = raw.resize((960, 960), Image.LANCZOS)
            out = place(raw, *spots[girl])
            why = check(out, raw)
            if why:
                log(f"refused {name} seed {seed} ({time.time() - t0:.0f} s): {why}")
                continue
            tp.save_plain(clean(out), dest)
            log(f"OK {name} seed {seed} in {time.time() - t0:.0f} s ({view}, from {ref}) -> {dest}")
            done = True
            break
        if not done:
            log(f"NOT MADE {name}: every seed was refused")


if __name__ == "__main__":
    main()
