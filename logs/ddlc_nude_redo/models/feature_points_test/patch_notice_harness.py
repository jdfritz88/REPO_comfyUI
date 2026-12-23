p = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\models\feature_points_test\keep_test.py"
s = open(p, encoding="utf-8").read()

# map_pose(): keep the notice record, the crotch point and the facing from the node
s = s.replace('''    sk, cl, keep, words, _js = pose_map.FreedomPoseMap().map_pose(t, max(SIZEW, SIZEH))
    POSE["words"] = words''',
'''    sk, cl, keep, words, _js = pose_map.FreedomPoseMap().map_pose(t, max(SIZEW, SIZEH))
    d = json.loads(_js)
    POSE["notice"] = d.get("notice") or {}
    POSE["crotch"] = (d.get("pose") or {}).get("crotch")
    POSE["facing"] = (d.get("pose") or {}).get("facing")
    POSE["words"] = words''')

# pubic band: E8's box, hung off her crotch point (width and depth are the range under test)
s = s.replace('''def pubic_band(name):
    """A soft patch over her pubic place, from the skeleton's hip points (the map's own place, same as the pubic circle)."""
    data = json.load(open(os.path.join(HERE, name + ".points.json"), encoding="utf-8"))
    pts = data["pose"]["points"]
    l, r = pts["11"], pts["8"]
    z = SIZEH / float(max(data["size"]))
    cx = (l[0] + r[0]) / 2.0 * z
    hy = (l[1] + r[1]) / 2.0 * z
    w = abs(l[0] - r[0]) * z
    img = Image.new("L", (SIZEW, SIZEH), 0)
    ImageDraw.Draw(img).rectangle([cx - 0.30 * w, hy - 0.16 * w, cx + 0.30 * w, hy + 0.24 * w], fill=255)
    return np.asarray(img.filter(ImageFilter.GaussianBlur(SIZEW * 0.012)))''',
'''PUBIC_HALF = 0.30      # the pubic box: this many hip widths either side of her crotch point (a range under test, E8)
PUBIC_DEEP = 0.55      # ... and this far below it; nothing above the crotch point


def pubic_band(name):
    """E8's box: hung off her crotch point, between her hips, below it. Empty (all black) when the mound is not in view
    or the crotch point was not found."""
    if (POSE.get("notice") or {}).get("mound", {}).get("state") != "seen" or not POSE.get("crotch"):
        return np.zeros((SIZEH, SIZEW), np.uint8)
    data = json.load(open(os.path.join(HERE, name + ".points.json"), encoding="utf-8"))
    pts = data["pose"]["points"]
    zx, zy = SIZEW / 960.0, SIZEH / 1080.0
    cx, cy = POSE["crotch"][0] * zx, POSE["crotch"][1] * zy
    w = abs(pts["11"][0] - pts["8"][0]) * zx
    img = Image.new("L", (SIZEW, SIZEH), 0)
    ImageDraw.Draw(img).rectangle([cx - PUBIC_HALF * w, cy, cx + PUBIC_HALF * w, cy + PUBIC_DEEP * w], fill=255)
    return np.asarray(img.filter(ImageFilter.GaussianBlur(SIZEW * 0.012)))''')

# second(): skip the pubic band on the notice answer, not a separate flag
s = s.replace('''    if POSE.get("pubic_view") == "not in view":
        bands = [b for b in bands if b != "pubic"]        # her mound is out of view from behind''',
'''    if (POSE.get("notice") or {}).get("mound", {}).get("state") != "seen":
        bands = [b for b in bands if b != "pubic"]        # mound out of view or unread: no pubic band''')

# checks(): the harness prints "not read" for the items the notice stage could not read
s = s.replace('''    lines = [ln.replace("wig: not run", "wig: PAUSED for this test") for ln in lines]''',
'''    lines = [ln.replace("wig: not run", "wig: PAUSED for this test") for ln in lines]
    n = POSE.get("notice") or {}
    if n.get("mound", {}).get("state") == "not read":
        lines = ["5. groin: not read (her mound cannot be read from this picture)" if ln.startswith("5.") else ln
                 for ln in lines]
    if n.get("hand", {}).get("state") == "not read":
        lines = ["4. nipple missing: not read (her hands cannot be read from this picture)" if ln.startswith("4.") else ln
                 for ln in lines]''')
open(p, "w", encoding="utf-8").write(s)
print("patched")
