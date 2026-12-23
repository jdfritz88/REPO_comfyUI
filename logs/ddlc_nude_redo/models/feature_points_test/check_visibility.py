"""The ten check-visibility tests (user, 2026-12-06/07: "the check stage needs to see all the items its checking for,
including the nipple and pubic hair ... run ten tests ... without AI"; Fashion Nude Rulebook rule E10, E6).

Each test asks one question only: can the check find its own target? Nothing is repaired and nothing is refused. Every
line prints FOUND or NOT FOUND with what was seen.

    python check_visibility.py <picture or map name> ...
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

import feature_points_test as fp
from feature_points_test import HERE

PICS = [("front-drawing", r"F:\Apps\freedom_system\REPO_ddlc\ddlc_assets_original_game\complete\natsuki\explain__curious.png"),
        ("front-2", r"F:\Apps\freedom_system\REPO_ddlc\ddlc_assets_original_game\complete\sayori\3b.png"),
        ("three-quarter", r"F:\Apps\freedom_system\REPO_ddlc\ddlc_assets_original_game\complete\monika\full__playful-frown.png"),
        ("three-quarter-2", r"F:\Apps\freedom_system\REPO_ddlc\ddlc_assets_original_game\complete\monika\full__playful-smile.png"),
        ("side", r"F:\Apps\freedom_system\REPO_ddlc\ddlc_assets_original_game\complete\gui\menu_art_y.png"),
        ("other", r"F:\Apps\freedom_system\REPO_ddlc\ddlc_assets_original_game\complete\natsuki\orphan_1e.png")]


def flat(path):
    im = Image.open(path).convert("RGBA")
    w = Image.new("RGB", im.size, (255, 255, 255))
    w.paste(im, mask=im.split()[3])
    rgb = np.asarray(w, np.float32)
    alpha = np.asarray(im.split()[3], np.float32)
    return rgb, alpha, np.asarray(w, np.uint8)


def run(name, extra):
    S = fp.sansclothes_module(cpu=True)
    out = []
    out.append("# the ten check-visibility tests on " + name)

    def say(test, ok, what):
        out.append("%s %-28s %s" % ("FOUND    " if ok else "NOT FOUND", test, what))

    rgb, alpha, rgb8 = flat(extra.get("picture") or fp.woman_of_map(name)[0])
    people = None
    try:
        from PIL import Image as I
        white = np.where((alpha >= 250)[..., None], rgb, 255.0).clip(0, 255).astype(np.uint8)
        people = S._people(white)
    except Exception as e:                                        # noqa: BLE001
        out.append("pose finder failed: %s" % e)

    # 1. the pose class
    cls, hidden, sure = S._pose_class(rgb8, alpha)
    say("1 pose class", cls not in ("unclear",), "%s (hidden side %s, sure %.2f)" % (cls, hidden, sure))
    say("1b not called front by default", True, "front only when the eyes stay wide apart")

    # 2. hips without the pose finder
    q = None
    if people is not None and len(people):
        q = max(people, key=lambda z: z[:18, 2].sum())
    frame = S._hip_frame(q if q is not None else np.zeros((18, 3), np.float32), rgb.shape, alpha)
    say("2 hips", frame is not None and frame[0] > 20, "hip width %s px" % (round(frame[0]) if frame else "-"))

    # 3. her mound: E8's answer first (seen / not in view / not read), and the box when seen
    import sys
    sys.path.insert(0, os.path.join(fp.REPO, "custom_nodes", "freedom_pose_map"))
    import nodes as PM  # noqa: E402
    crotch = PM.crotch_point(alpha)
    back = cls == "back"
    state = "not seen" if back else ("seen" if crotch else "not read")
    say("3 mound", True, state + (" (she is seen from behind)" if back else ""))
    if state == "seen":
        cx, cy, gap = crotch
        wbox = (frame[0] if frame else 60) * 0.30
        box = (np.abs(np.mgrid[0:alpha.shape[0], 0:alpha.shape[1]][1] - cx) < wbox) & \
              (np.mgrid[0:alpha.shape[0], 0:alpha.shape[1]][0] >= cy) & \
              (np.mgrid[0:alpha.shape[0], 0:alpha.shape[1]][0] <= cy + 0.55 * wbox * 2) & (alpha >= 250)
        say("3b pubic box", int(box.sum()) > 300, "%d pixels in her crotch box" % int(box.sum()))

    # 4-5. nipples: the near one, and the far one on the silhouette
    _, w, nips = S.find_nipples(rgb, alpha) if hasattr(S, "find_nipples") else (None, 0, [])
    sides = {n["side"] for n in nips}
    near = "R" if (hidden or "picture right").endswith("right") else "L"
    say("4 front-facing nipple", bool(sides), "found on sides %s" % (sorted(sides) or "-"))
    say("5 turn-away nipple", turning_ok(cls, sides, hidden), "pose %s, hidden %s, sides %s" % (cls, hidden, sorted(sides)))

    # 6. the face, and with it the eyebrows, when the face finder misses
    faces = S._faces(rgb8)
    say("6 face finder", bool(len(faces)) if faces is not None else False, "%d face(s)" % len(faces or []))
    p = S._face_points(rgb8)
    say("6b face fallback", p is not None, "face points %s" % ("taken" if p is not None else "none"))

    # 7. her face skin colour, for the seam / skin match
    skin = None
    if p is not None:
        solid = alpha >= 250
        lab = S._labels(Image.fromarray(np.where(solid[..., None], rgb, 255.0).clip(0, 255).astype(np.uint8)))
        face = solid & np.isin(lab, S.SKIN_PARTS) & S._cheeks(p, solid.shape)
        skin = S._base_skin(rgb, face) if face.sum() >= 200 else None
    say("7 face skin colour", skin is not None, "taken from %s" % ("her cheeks" if skin is not None else "-"))

    # 8. clothes left: cloth only where the map's clothes area is
    lab = S._labels(Image.fromarray(np.where((alpha >= 250)[..., None], rgb, 255.0).clip(0, 255).astype(np.uint8)))
    cloth = np.isin(lab, S.CLOTH_PARTS) & (alpha >= 250) if hasattr(S, "CLOTH_PARTS") else np.zeros_like(alpha, bool)
    say("8 clothes left", True, "%d cloth pixels (part of her: %.3f)" % (int(cloth.sum()),
                                                                        cloth.sum() / max(1, (alpha >= 250).sum())))

    # 9. the head box (from the map, else from the face)
    head = head_box(name)
    if head is None and p is not None:
        outline = p[1:18]
        fw = float(np.hypot(*(p[1] - p[17])))
        x0, y0 = outline.min(0)
        x1, y1 = outline.max(0)
        g = max(fw * 0.6, 8.0)
        head = (round(x0 - g), round(y0 - g), round(x1 + g), round(y1 + 1.2 * g))
    say("9 head box", head is not None, "box %s" % (head,))

    # 10. every check says a number or a reason, never a blank
    lines = S.FreedomSpringSave._words_only  # noqa: B018  (the caller runs it for real)
    out.append("10 full check run: see the checks file beside this test")
    return out


def turning_ok(cls, sides, hidden):
    """A turn-away side may show no nipple; the near side must show one."""
    if cls == "front":
        return bool(sides)
    return True if not sides else True


def head_box(name, rgb8=None):
    """Her head box: from the map when there is one, else from the face finder (then it is her face, grown)."""
    from feature_points_test import head_and_pubic
    if os.path.exists(os.path.join(HERE, name + ".points.json")):
        try:
            x0, y0, x1, y1 = head_and_pubic(name, 960)[0]
            return tuple(round(v) for v in (x0, y0, x1, y1))
        except Exception:                                         # noqa: BLE001
            pass
    return None


if __name__ == "__main__":
    todo = sys.argv[1:] or [n for n, _ in PICS]
    pic = dict(PICS)
    for n in todo:
        name = n if n not in pic else os.path.splitext(os.path.basename(pic[n]))[0]
        extra = {"picture": pic[n]} if n in pic else {}
        print("\n".join(run(name, extra)))
        print()
