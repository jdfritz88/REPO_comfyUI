p = r"F:\Apps\freedom_system\REPO_comfyUI\custom_nodes\freedom_pose_map\nodes.py"
s = open(p, encoding="utf-8").read()

s = s.replace('''    put("hair over face", "not read")
    put("chin down / up", "not read")
    return items''',
'''    # hair over the face: how much of the face's own box is still her skin
    eyes = [pose.get("eye_left"), pose.get("eye_right")]
    if all(eyes) and pose.get("mouth_y"):
        xs = [e[0] for e in eyes]
        ys = [e[1] for e in eyes] + [pose["mouth_y"]]
        fw = max(abs(xs[0] - xs[1]), 12.0)
        x0, x1 = int(max(0, min(xs) - 0.6 * fw)), int(min(rgb.shape[1], max(xs) + 0.6 * fw))
        y0, y1 = int(max(0, min(ys) - 0.6 * fw)), int(min(rgb.shape[0], max(ys) + 0.6 * fw))
        box = rgb[y0:y1, x0:x1]
        if box.size:
            near_skin = (np.sqrt(((box - skin_c) ** 2).sum(2)) < 40).mean()
            put("hair over face", "seen" if near_skin < 0.45 else "not seen", "%.0f%% skin" % (near_skin * 100))
        else:
            put("hair over face", "not read")
    else:
        put("hair over face", "not read")
    # chin down or up: the nose against the eye line
    if pose.get("nose_y") and eyes[0] and eyes[1]:
        ey = (eyes[0][1] + eyes[1][1]) / 2.0
        fh = max(12.0, abs(pose["nose_y"] - ey) * 2)
        if pose["nose_y"] > ey + 0.55 * fh:
            put("chin down / up", "seen", "chin down")
        elif pose["nose_y"] < ey - 0.15 * fh:
            put("chin down / up", "seen", "chin up")
        else:
            put("chin down / up", "not seen")
    else:
        put("chin down / up", "not read")
    return items''')

s = s.replace('''def notice(rgb, alpha, q, sure, pose, parts):''', '''def notice(rgb, alpha, q, sure, pose, parts, skin_c=None):''')
s = s.replace('''    items = {}''', '''    skin_c = skin_c if skin_c is not None else np.array([250.0, 225.0, 205.0])
    items = {}''')
s = s.replace('''        items = notice(rgb, alpha, q, sure, pose, None)''', '''        items = notice(rgb, alpha, q, sure, pose, None, skin)''')

# the pose block needs the face points the notice stage reads
s = s.replace('''    out["mouth_side"] = bool(mouth is not None)''',
'''    out["mouth_side"] = bool(mouth is not None)
    out["eye_left"], out["eye_right"] = (eye_l, eye_r) if (eye_l and eye_r) else (eye_l, eye_r)
    out["nose_y"] = float(nose[1]) if nose is not None else None
    out["mouth_y"] = float(mouth[1]) if mouth is not None else None''')
open(p, "w", encoding="utf-8").write(s)
print("ok")
