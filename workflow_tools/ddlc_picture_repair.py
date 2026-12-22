"""Repairs pictures of a fashion that are already saved, without making them again.

The new fashion set's save box does these repairs on every picture it saves. This tool does the same for pictures
saved before a repair existed: it changes only the small place that needs it, in the saved picture itself, in a few
seconds, where making the picture again takes about three minutes (user, 2026-11-25: "Pubic repairs can be
repainted instead of doing a complete picture regeneration"; "do repairs, not regenerations unless needed").

There are three repairs, and each is run on its own:
    colour  gives the hair between her hips her head hair colour (sansclothes.py match_body_hair)
    trim    makes that patch as short as a trimmed one where it is taller (sansclothes.py trim_body_hair)
    jaw     fills the indents in her jaw line with her own skin (sansclothes.py fill_jaw)

Every picture is measured, and only one that still needs the repair is changed, so the tool can be run again at any
time: after the repair code got better, a picture repaired only part of the way is repaired again. Before a
picture's first repair, the picture as it was is copied into the keep folder; that copy is never replaced, so it
always shows the picture before any repair. Give each repair its own keep folder.

Use, with ComfyUI's own Python:
    python ddlc_picture_repair.py colour|trim|jaw <fashion folder> <folder that keeps the pictures as they were> [woman]
With a woman's name at the end (monika, natsuki, sayori or yuri), only her pictures are looked at.
"""
import glob
import importlib.util
import os
import shutil
import sys

import numpy as np
from PIL import Image

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_sp = importlib.util.spec_from_file_location("spring", os.path.join(REPO, "custom_nodes", "freedom_picture_conversion",
                                                                    "sansclothes.py"))
S = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(S)
SAME = 0.015     # the patch already has her head hair colour when the step would change the share of red, green
                 # and blue in its thick part by less than this (brightness alone does not count)


def colour(rgb, alpha):
    """The picture with the patch in her head hair colour and what was done in words, or None and why not."""
    new, n = S.match_body_hair(rgb, alpha, np.ones(alpha.shape, bool))
    if not n:
        return None, "no body hair found between her hips (nothing changed)"
    move = np.abs(new - rgb).max(-1)
    ch = move > 1
    if not ch.any():
        return None, "already her head hair colour (nothing changed)"
    thick = move >= np.percentile(move[ch], 90)
    was, now = np.median(rgb[thick], 0), np.median(new[thick], 0)
    if np.abs(was / was.sum() - now / now.sum()).max() < SAME:
        return None, "already her head hair colour (nothing changed)"
    return new, "%d pixels of body hair given her head hair colour %s (was %s)" % (
        n, now.round().astype(int).tolist(), was.round().astype(int).tolist())


def trim(rgb, alpha):
    """The picture with the patch as short as a trimmed one and what was done in words, or None and why not."""
    inside = np.ones(alpha.shape, bool)
    found = S.body_hair(rgb, alpha, inside)
    if not found:
        return None, "no body hair found between her hips (nothing changed)"
    tall = [S.trim_needed(h) for h in found]
    if not max(tall):
        return None, "already as short as a trimmed one, or her body is turned (nothing changed)"
    new, n = S.trim_body_hair(rgb, alpha, inside)
    if not n:
        return None, "%.2f of her hip width tall, but there was too little bare skin around it to paint from " \
                     "(nothing changed)" % max(tall)
    now = [float(np.ptp(h["sv"][h["wisps"]])) for h in S.body_hair(new, alpha, inside)]
    return new, "body hair trimmed from %.2f to %.2f of her hip width tall (%d pixels changed)" % (
        max(tall), max(now) if now else 0, n)


def jaw(rgb, alpha):
    """The picture with her jaw indents filled and what was done in words, or None and why not (sansclothes.py fill_jaw,
    the same check and repair STEP 12 runs before it saves a cut-out photo)."""
    new, n, deep, after, specks = S.fill_jaw(np.dstack([rgb, alpha]))
    words = S.jaw_words(n, deep, after, specks)
    return (new, words) if n or specks else (None, words + " (nothing changed)")


def repair(how, path, keep):
    """Returns what was done with one picture, in words. The picture is measured every time, so one repaired only
    part of the way is repaired again when the repair has become better; its copy in the keep folder stays the one
    from before its first repair."""
    a = np.asarray(Image.open(path).convert("RGBA")).astype(np.float32)
    rgb, alpha = a[..., :3], a[..., 3]
    new, what = how(rgb, alpha)
    if new is None:
        return what
    os.makedirs(os.path.dirname(keep), exist_ok=True)
    if os.path.exists(keep):
        what += "; repaired again: the copy kept from before its first repair stays"
    else:
        shutil.copy2(path, keep)
    if new.shape[-1] == 3:                       # the hair repairs leave her outline as it is
        new = np.dstack([new, alpha])
    S._save_png(Image.fromarray(new.clip(0, 255).round().astype(np.uint8), "RGBA"), path)
    return "REPAIRED: " + what


if __name__ == "__main__":
    how = {"colour": colour, "trim": trim, "jaw": jaw}[sys.argv[1]]
    folder, keep = os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
    done = 0
    for f in sorted(glob.glob(os.path.join(folder, "*", "*.png"))):
        rel = os.path.relpath(f, folder)
        # a scene has no see-through outline, so it has no jaw line to check
        if rel.split(os.sep)[0] not in (tuple(sys.argv[4:5]) or S.WOMEN + (("scenes",) if how is not jaw else ())):
            continue
        try:
            what = repair(how, f, os.path.join(keep, rel))
        except Exception as e:                                            # noqa: BLE001
            what = "NOT DONE: %s" % e
        done += what.startswith("REPAIRED")
        print(rel, "-", what, flush=True)
    print("%d pictures repaired" % done)
