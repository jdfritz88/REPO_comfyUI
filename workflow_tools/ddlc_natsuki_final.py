r"""Natsuki's last stage, all her photos (user, 2026-11-18, after picking on the pick page
https://claude.ai/artifact/C6B5UYKYTyMXBQspYvCUpT: version 7, then the face "ref_d10" - "That is a cute pout" - then
hair 0.90: "I picked. You got this.").

In the drawings her head, eyes and nose are drawn oversized on purpose; in a lifelike photo that looks deformed. Her
recipe, the same steps that made the picked picture, for each photo:
  1. hair stage (ddlc_hair_batch.job): head 0.82, hair 0.74, from her mouth-fixed photo
  2. real-sized eyes (logs/ddlc_hair_scale/features/eye_fix.py): smaller irises 0.70, the editor repaints her eyes
     at 0.65 - eyes stay open or closed as they are
  3. eyes 0.80 and nose 0.90 inside her face (feature_scale.shrink_features; her mouth keeps its size)
  4. her face repainted as a real, cute, petite young adult woman (features/natural_face.py) at full strength 1.0,
     with that photo's own drawing as picture 2 for the face's angle and expression, and the drawing's own mouth in
     words (ddlc_mouth_fix's mouth list)
  5. hair stage again, hair only, 0.90; her loose ribbon ends put back (features/ribbons_back.py)
Then: into the finished pictures, the game and F:\Chest (ddlc_lifelike_batch.deploy), listed in hair_done.txt.
Every step's picture is kept in logs/ddlc_hair_scale/natsuki_run/<photo>/ so a stopped run goes on where it stopped.
Run: <comfy venv python> ddlc_natsuki_final.py [--only a,b] [--limit N]
"""
import argparse, json, os, shutil, subprocess, sys, time
import numpy as np
from PIL import Image

import ddlc_lifelike_batch as b
import ddlc_hair_batch as hb
import ddlc_mouth_fix as mf

R = b.REPO
FEAT = os.path.join(R, "logs", "ddlc_hair_scale", "features")
sys.path.insert(0, FEAT)
sys.path.insert(0, os.path.join(R, "custom_nodes", "freedom_picture_conversion"))
import eye_fix          # noqa: E402
import natural_face     # noqa: E402
import feature_scale as fs  # noqa: E402

RUN = os.path.join(hb.TOPIC, "natsuki_run")
HEAD, HAIR1, IRIS, EYE_DENOISE, EYES, NOSE, FACE_DENOISE, FACE_GROW, HAIR2 = 0.82, 0.74, 0.70, 0.65, 0.80, 0.90, 1.0, 24, 0.90
EYE_WORDS = eye_fix.EYE_WORDS.replace("her angry expression exactly the same.",
                                      "her expression exactly the same; each eye stays open or closed exactly as it is "
                                      "now (a closed eye stays closed).")
FACE_WORDS = ("transform the image to realistic photograph. Picture 1 is a close-up photo of a real petite adult woman; "
              "picture 2 is a drawing of the same woman. Repaint her face as a real, cute, petite young adult woman's "
              "face with normal human proportions, facing the camera at the same angle as the face in picture 2, both "
              "eyes at the same height and evenly spaced, real adult eyes with pink irises (open or closed exactly as "
              "in picture 2), a small natural nose, soft round cheeks, a small chin, natural skin with fine texture and "
              "a light blush. Her expression is the one in picture 2, and her mouth: {mouth}. Keep the pink hair, bangs, "
              "hair clip and ribbons of picture 1 exactly the same style and color, and keep her neck, hands and "
              "clothes as they are.")
CLOSED_EYES = "Her eyes are closed, exactly as in picture 2: closed eyelids with lashes, no iris showing. "
# a photo with closed eyes keeps them closed (2026-11-18: the eye repaint opened Natsuki "annoyed"'s closed eyes; her
# drawing has them closed). Closed = the eye opening is flat: its height under 0.30 of its width (measured on all 39:
# annoyed, embarrassed, glad, prideful 0.13-0.23 in both poses; every open-eyed photo 0.37 or more). Iris color was
# not used: her blush counts as color.
OPEN_RATIO = 0.30


def eyes_closed(path):
    im = np.asarray(Image.open(path).convert("RGB"))
    p = fs.find_points(im)
    r = [np.ptp(p[idx][:, 1]) / max(np.ptp(p[idx][:, 0]), 1e-6) for idx in (fs.EYE_L, fs.EYE_R)]
    return float(np.mean(r)) < OPEN_RATIO


VOMIT_MOUTH = "her mouth is hidden behind her hand, exactly as in picture 2"
# the vomit photo (user, 2026-11-18): she has just found a fellow college student dead - wide-eyed shock and trauma,
# eyes staring at the bottom left of the picture, not at the camera; messy vomit; her arms as drawn. Its start photo
# was made again with its own words (input/ddlc_looks/_index.json face_words + extra, random start 2); here its eyes
# and face keep that look.
VOMIT_EYES = ("transform the image to realistic photograph. Picture 1 is a close-up photo of a real adult woman's face. "
              "Repaint only her two eyes as real human eyes of an adult woman in shock and horror: stretched wide open, "
              "white of the eye showing all around small pink irises, small pupils, the eyes turned down and to the left, "
              "staring at something on the floor at the lower left of the picture, not at the camera. Keep her eyelids' "
              "place, her eyebrows and everything else exactly as it is.")
VOMIT_FACE = ("transform the image to realistic photograph. Picture 1 is a close-up photo of a real petite adult woman; "
              "picture 2 is a drawing of the same woman. Repaint her face as a real, cute, petite young adult woman's "
              "face with normal human proportions, at the same angle as in picture 1. Her expression: shock and trauma - "
              "eyes stretched wide open in horror with white showing all around small pink irises, the eyes turned down "
              "and to the left, staring at something on the floor at the lower left of the picture, never at the camera; "
              "eyebrows raised and drawn together; pale, sweaty, sick skin with a faint flush. Her mouth is hidden behind "
              "her hand and the vomit, exactly as in picture 1. Keep her hand, the vomit, her pink hair, hair clip, "
              "ribbons and clothes exactly as they are.")


# redo (2026-11-18, checked by eye against the drawings): small open mouths came out nearly closed and the pout came out
# as big puckered lips. Clearer words and random start 2 for these (logs/ddlc_hair_scale/natsuki_run/redo.txt).
REDO_MOUTH = {
    "small_open": "her mouth is clearly open in a small round O shape, her lips apart all the way around, the dark "
                  "inside of her mouth visible, no teeth showing",
    "fang_open": "her mouth is clearly open in a rounded shape, as tall as it is wide, lips well apart, one small "
                 "pointed fang tooth showing at the top, the dark inside of her mouth visible",
    "pout": "a small sulky mouth: her lips are closed in a small soft line, not pushed forward, not puckered, no "
            "teeth showing",
}


def wipe_mouth(path, grow=10):
    """wipes her lips and the skin around them into plain skin (in place), so the face repaint draws a new mouth"""
    import cv2
    from scipy import ndimage
    im = np.asarray(Image.open(path).convert("RGBA"))
    p = fs.find_points(im[..., :3].copy())
    m = np.zeros(im.shape[:2], np.uint8)
    cv2.fillConvexPoly(m, cv2.convexHull(p[fs.MOUTH].astype(np.int32)), 1)
    m = ndimage.binary_dilation(m > 0, iterations=grow).astype(np.uint8) * 255
    rgb = cv2.inpaint(np.ascontiguousarray(im[..., :3]), m, 9, cv2.INPAINT_TELEA)
    Image.fromarray(np.dstack([rgb, im[..., 3]])).save(path)


def redo_names():
    p = os.path.join(hb.TOPIC, "natsuki_run", "redo.txt")
    return {line.split(":")[0].strip() for line in open(p) if line.strip()} if os.path.isfile(p) else set()


def vomit_back(start, final):
    """the hair stage takes the vomit spray beside her hair for loose hair and cleans it away (2026-11-18). Her hand
    and the vomit never move in the hair stage (arms are kept), so every vomit pixel of the start photo - brown,
    strongly colored - and the loose drops around it are copied back in the same place."""
    import cv2
    from scipy import ndimage
    A = np.asarray(Image.open(start).convert("RGBA")).astype(np.float32) / 255
    B = np.asarray(Image.open(final).convert("RGBA")).astype(np.float32) / 255
    hsv = cv2.cvtColor((A[..., :3] * 255).astype(np.uint8), cv2.COLOR_RGB2HSV)
    brown = (hsv[..., 0] >= 5) & (hsv[..., 0] <= 25) & (hsv[..., 1] > 120) & (A[..., 3] > 0.3)
    a = A[..., 3] > 0.3
    lab, k = ndimage.label(a)
    main = 1 + int(np.argmax(ndimage.sum(a, lab, range(1, k + 1))))
    loose = a & (lab != main)                    # the flying drops
    # only real vomit: brown patches of some size (single dark pixels on her ribbon edges are brown too, and her head
    # was made smaller, so they would land as specks on her hair), and loose drops that are brownish
    bl, bk = ndimage.label(brown)
    big = np.isin(bl, 1 + np.nonzero(ndimage.sum(brown, bl, range(1, bk + 1)) >= 40)[0]) if bk else brown
    ll, lk = ndimage.label(loose)
    drops = np.isin(ll, [i for i in range(1, lk + 1) if (brown | ((hsv[..., 0] <= 25) & (hsv[..., 1] > 60)))[ll == i].mean() > 0.3])
    m = ndimage.binary_dilation(big | drops, iterations=1) & a
    B[m] = A[m]
    Image.fromarray((np.clip(B, 0, 1) * 255 + .5).astype(np.uint8)).save(final)


def step_paths(n):
    d = os.path.join(RUN, n)
    os.makedirs(d, exist_ok=True)
    return d, [os.path.join(d, "step%d.png" % i) for i in range(1, 6)], os.path.join(d, "final.png")


def save_out(src, dst):
    for _ in range(30):
        try:
            with Image.open(src) as o:
                o.convert("RGBA").save(dst, format="PNG")
            os.remove(src)
            return
        except PermissionError:
            time.sleep(1)
    raise RuntimeError("could not move " + src)


def one(s, look, log):
    n = look["file"][:-4]
    d, st, final = step_paths(n)
    if not os.path.isfile(st[0]):                                   # 1. head and hair smaller
        save_out(hb.run_one(hb.job(s, "looks", n, scale=HAIR1, head=HEAD), n + " step 1", log), st[0])
    closed = eyes_closed(st[0])
    if not os.path.isfile(st[1]):                                   # 2. real-sized eyes (not for closed eyes)
        if closed:
            shutil.copyfile(st[0], st[1])
            log(n + " step 2: eyes closed, kept closed")
        else:
            vomit = n == "natsuki__full__vomit"
            eye_fix.fix(st[0], st[1], IRIS, 0.8 if vomit else EYE_DENOISE, words=VOMIT_EYES if vomit else EYE_WORDS)
            log(n + " step 2 done")
    if not os.path.isfile(st[2]):                                   # 3. eyes and nose smaller inside her face
        im = np.asarray(Image.open(st[1]).convert("RGBA")).astype(np.float32) / 255
        p = fs.find_points((im[..., :3] * 255).astype(np.uint8))
        o = fs.shrink_features(im, p, NOSE, False, eye_scale=EYES)
        Image.fromarray((o * 255 + .5).astype(np.uint8)).save(st[2])
        log(n + " step 3 done")
    if not os.path.isfile(st[3]) and n == "natsuki__full__vomit":   # 4. not for the vomit photo: the full repaint
        shutil.copyfile(st[2], st[3])                               # made her look sad, not shocked (2026-11-18)
        log(n + " step 4: kept (shocked look from the eye step)")
    if not os.path.isfile(st[3]):                                   # 4. a real, cute face, guided by her drawing
        redo = n in redo_names()
        if redo and mf.BY_FACE["natsuki"].get(look["face"]) == "pout":
            wipe_mouth(st[2])          # her start photo's puckered lips would be copied again (2026-11-18)
        kind = mf.BY_FACE["natsuki"].get(look["face"])
        mouth = VOMIT_MOUTH if n == "natsuki__full__vomit" else             (REDO_MOUTH.get(kind) if redo and kind in REDO_MOUTH else mf.mouth_words(look))
        words = VOMIT_FACE if n == "natsuki__full__vomit" else             FACE_WORDS.format(mouth=mouth) + (" " + CLOSED_EYES if closed else "")
        natural_face.fix(st[2], st[3], FACE_DENOISE, 2 if redo else 1, FACE_GROW, words=words,
                         ref=look["file"])
        log(n + " step 4 done")
    if not os.path.isfile(st[4]):                                   # 5. hair a tiny bit smaller again
        os.makedirs(os.path.join(hb.SRC, "hair_try"), exist_ok=True)
        shutil.copyfile(st[3], os.path.join(hb.SRC, "hair_try", n + ".png"))
        j = hb.job(s, "looks", n, scale=HAIR2, head=1.0)
        j["7"]["inputs"]["image"] = "ddlc_hair/hair_try/%s.png" % n
        save_out(hb.run_one(j, n + " step 5", log), st[4])
    if not os.path.isfile(final):                                   # her loose ribbon ends back
        r = subprocess.run([sys.executable, os.path.join(FEAT, "ribbons_back.py"), st[3], st[4], str(HAIR2), final],
                           capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError("ribbons_back: " + r.stderr[-500:])
        if n == "natsuki__full__vomit":
            vomit_back(os.path.join(hb.SRC, "looks", n + ".png"), final)
            log(n + ": vomit put back from the start photo")
    return final


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--minutes", type=float, default=0, help="start no new photo after this many minutes")
    ap.add_argument("--no-deploy", action="store_true", help="make the pictures but do not put them in the game")
    a = ap.parse_args()
    s = b.settings(); hb.hair_settings(); hb.sources(); mf.sb.scene_settings()
    looks = {l["file"][:-4]: l for l in json.load(open(os.path.join(b.INPUT, "_index.json"), encoding="utf-8"))}
    done_file = os.path.join(hb.TOPIC, "hair_done.txt")
    done = set(open(done_file).read().split()) if os.path.isfile(done_file) else set()
    todo = [n for n in sorted(looks) if n.startswith("natsuki") and "looks/" + n not in done
            and (not a.only or n in a.only.split(","))]
    if a.limit:
        todo = todo[:a.limit]
    logf = open(os.path.join(hb.TOPIC, "natsuki_run.log"), "a", encoding="utf-8")

    def log(msg):
        line = time.strftime("%Y-%m-%d %H:%M:%S ") + msg
        print(line, flush=True); logf.write(line + "\n"); logf.flush()

    log(f"natsuki last stage: {len(todo)} photos")
    t0 = time.time()
    for n in todo:
        if a.minutes and time.time() - t0 > a.minutes * 60:
            break
        try:
            final = one(s, looks[n], log)
            if not a.no_deploy:
                shutil.copyfile(final, os.path.join(hb.LOOKS_DONE, n + ".png"))
                log(f"{n}: in the game and in F:/Chest as {b.deploy(looks[n], final)}")
                with open(done_file, "a") as f:
                    f.write(f"looks/{n}\n")
        except Exception as e:  # noqa: BLE001
            log(f"{n}: FAILED {e}")
    log("natsuki last stage finished")


if __name__ == "__main__":
    main()
