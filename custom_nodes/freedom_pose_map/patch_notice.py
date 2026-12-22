p = r"F:\Apps\freedom_system\REPO_comfyUI\custom_nodes\freedom_pose_map\nodes.py"
s = open(p, encoding="utf-8").read()

# --- the crotch point and the notice items
s = s.replace('''def pose_reading(q, sure, rgb, alpha, w, h):''', '''def crotch_point(alpha):
    """The lowest point of the gap between her thighs: the picture's lower middle, where the outline splits in two.
    None when her legs show no gap (together, hidden, or out of frame)."""
    a = alpha > 128
    rows = np.nonzero(a.any(1))[0]
    if len(rows) < 10:
        return None
    top, bottom = int(rows.min()), int(rows.max())
    for y in range(bottom - 1, int(top + 0.55 * (bottom - top)), -1):
        band = a[y]
        e = np.diff(np.concatenate([[0], band.astype(int), [0]]))
        starts, ends = np.nonzero(e == 1)[0], np.nonzero(e == -1)[0]
        if len(starts) >= 2 and starts[1] - ends[0] > 3:      # a real gap between the legs
            return (ends[0] + starts[1]) / 2.0, float(y), float(starts[1] - ends[0])
    return None


def notice(rgb, alpha, q, sure, pose, parts):
    """The notice stage (rulebook C0f-C0j): every item with seen / not seen / not read. Items without a detector are
    "not read", never dropped."""
    items = {}

    def put(name, state, why=""):
        items[name] = {"state": state, "why": why}

    rows = np.nonzero((alpha > 128).any(1))[0]
    cols = np.nonzero((alpha > 128).any(0))[0]
    if len(rows) and len(cols):
        touch = (rows.min() <= 2 or rows.max() >= alpha.shape[0] - 3 or cols.min() <= 2
                 or cols.max() >= alpha.shape[1] - 3)
        put("crop", "seen" if touch else "not seen", "her outline runs into the frame edge")
    else:
        put("crop", "not read")
    put("far eye", "seen" if pose.get("far_eye") else "not read", pose.get("far_eye") or "")
    put("far ear", "not read")
    put("far shoulder", "not seen" if pose["arms"].get("picture right" if pose.get("nose_side") == "picture left"
                                                     else "picture left") == "hidden" else "not read")
    put("far arm", "seen" if pose.get("hidden_arm") else "not read", pose.get("hidden_arm") or "")
    hands = sum(1 for i in list(range(91, 112)) + list(range(112, 133)) if i < len(q) and sure(i))
    put("hand", "seen" if hands else "not read")
    put("far breast", "not read")
    put("mouth", "seen" if pose.get("mouth_side") else "not read")
    put("mound", "not seen" if pose.get("facing") == "back" else
        ("seen" if pose.get("crotch") else "not read"))
    # a pose that is not standing: lying (wide picture) and sitting (knees at or above the hips)
    h = float(rows.max() - rows.min() + 1) if len(rows) else 1.0
    w = float(cols.max() - cols.min() + 1) if len(cols) else 1.0
    if w / max(h, 1.0) > 1.15:
        put("lying", "seen", "her outline is wider than tall")
    else:
        put("lying", "not seen")
    if sure(9) and sure(12) and sure(8) and sure(11):
        put("sitting", "seen" if min(q[9, 1], q[12, 1]) <= max(q[8, 1], q[11, 1]) + 0.1 * h else "not seen")
    else:
        put("sitting", "not read")
    # accessories by their own colours, near the head
    head = rgb[int(rows.min()):int(rows.min() + 0.3 * h)] if len(rows) else rgb[:1]
    if len(head) >= 10:
        white = ((head.min(2) > 200) & (np.abs(head[..., 0] - head[..., 2]) < 25)).sum()
        red = ((head[..., 0] - head[..., 2] > 60) & (head[..., 0] > 130)).sum()
        dark = ((head.sum(2) < 260) & (head[..., 2] >= head[..., 0])).sum()
        put("accessory, light", "seen" if white >= 60 else "not seen", "%d light pixels by her head" % white)
        put("accessory, red", "seen" if red >= 25 else "not seen", "%d red pixels by her head" % red)
        put("accessory, dark clip", "seen" if dark >= 15 else "not seen")
    else:
        put("accessory, light", "not read")
        put("accessory, red", "not read")
        put("accessory, dark clip", "not read")
    put("hair over face", "not read")
    put("chin down / up", "not read")
    return items


def pose_reading(q, sure, rgb, alpha, w, h):''')

# mouth side is used by the notice stage
s = s.replace('''    out["nose_side"] = None
    if nose is not None and mouth is not None and abs(float(nose[0] - mouth[0])) >= 3:''',
'''    out["mouth_side"] = bool(mouth is not None)
    out["nose_side"] = None
    if nose is not None and mouth is not None and abs(float(nose[0] - mouth[0])) >= 3:''')

# crotch point in the pose block
s = s.replace('''    out["facing"] = "back" if back else ("three-quarter" if out["nose_side"] else "front")''',
'''    out["crotch"] = crotch_point(alpha)
    out["facing"] = "back" if back else ("three-quarter" if out["nose_side"] else "front")''')
open(p, "w", encoding="utf-8").write(s)
print("patched")
