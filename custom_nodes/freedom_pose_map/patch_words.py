p = r"F:\Apps\freedom_system\REPO_comfyUI\custom_nodes\freedom_pose_map\nodes.py"
s = open(p, encoding="utf-8").read()
start = s.index("def words(pose):")
end = s.index("class FreedomPoseMap:")
new = '''def _unread(name):
    return "%s cannot be read from this picture" % name


def words(pose, items):
    """The prompt sentences, built from the notice states (rule C0f-C0j, C13-C15). Seen items are said where they are,
    not-seen items say they are not there, unread items say they cannot be read."""
    out = []
    def st(name):
        return (items.get(name) or {}).get("state", "not read")

    if st("lying") == "seen":
        out.append("She is lying down, her body across the picture.")
    elif st("sitting") == "seen":
        out.append("She is sitting, her knees up near her hips.")
    elif st("sitting") == "not read":
        out.append(_unread("whether she is standing, sitting or lying") + ".")

    if pose.get("facing") == "back":
        out.append("Her BODY IS TURNED AWAY FROM THE VIEWER: her back and her buttocks face the viewer. Paint her from "
                   "behind, not from the front.")
    if pose.get("turn_side"):
        out.append("She is turned three-quarters to the %s of the picture." % pose["turn_side"].split()[-1])
    if st("crop") == "seen":
        out.append("The picture crops her: her outline runs out of the frame.")
    if st("far eye") == "seen":
        out.append("The eye on the %s of the picture is the far eye, close to the edge of her face."
                   % str(pose["far_eye"]).split()[-1])
    elif st("far eye") == "not read":
        out.append(_unread("her far eye") + ".")
    if pose.get("hidden_arm"):
        out.append("Her arm on the %s of the picture is hidden behind her back, so no hand comes to the front."
                   % pose["hidden_arm"].split()[-1])
    elif st("far arm") == "not read":
        out.append(_unread("her far arm") + ".")
    for side, up in (pose.get("arm_up") or {}).items():
        if up:
            out.append("Her arm on the %s of the picture is bent up, her hand up near her chin." % side.split()[-1])
    if st("hand") == "not read":
        out.append(_unread("her hands") + ".")
    if pose.get("waist_bend_side"):
        out.append("Her waist bends inward on the %s of the picture." % pose["waist_bend_side"].split()[-1])
    if pose.get("hip_edge_side"):
        out.append("Her hip and buttock edge bulges out on the %s of the picture." % pose["hip_edge_side"].split()[-1])
    out.append("Both her legs show from the front at the bottom of the picture."
               if pose["legs"].startswith("two") else "Her legs stay as they are in picture 1.")

    if pose.get("facing") in ("three-quarter", "front") and pose.get("turn_side"):
        out.append("Because she is turned, the breast on the turned-away side shows only its outer curve, and the "
                   "nipple's outline sits on that curve; the breast that faces the picture front carries the nipple.")
    elif st("far breast") == "not read":
        out.append(_unread("her far breast") + ".")
    if st("mouth") == "not read":
        out.append(_unread("her mouth") + ".")
    if st("hair over face") == "not read":
        out.append(_unread("whether hair lies over her face") + ".")

    if st("mound") == "not seen" and pose.get("facing") == "back":
        out.append("Her mound and her pubic hair are not in view from this angle: no pubic hair shows.")
    elif st("mound") == "not read":
        out.append(_unread("her mound") + ", so no pubic hair is drawn.")

    if st("accessory, light") == "seen":
        out.append("Her light ribbon shows exactly as in picture 1, in its place.")
    elif st("accessory, light") == "not seen":
        out.append("No light ribbon shows in this picture.")
    if st("accessory, red") == "seen":
        out.append("Her red ribbons and bow show exactly as in picture 1, in their places.")
    elif st("accessory, red") == "not seen":
        out.append("No red ribbon or bow shows in this picture.")
    if st("accessory, dark clip") == "seen":
        out.append("Her hair clip shows exactly as in picture 1.")
    return " ".join(out)


'''
s = s[:start] + new + s[end:]
s = s.replace('''        skel = skeleton(q, sure, pose, {"body": body}, sw, sh)''',
'''        items = notice(rgb, alpha, q, sure, pose, None)
        skel = skeleton(q, sure, pose, {"body": body}, sw, sh)''')
s = s.replace('''        text = words(pose)''', '''        text = words(pose, items)''')
s = s.replace('''                text, json.dumps({k: v for k, v in pub.items() if not k.startswith("_")}, default=str))''',
'''                text, json.dumps({"pose": {k: v for k, v in pub.items() if not k.startswith("_")},
                                  "notice": items}, default=str))''')
open(p, "w", encoding="utf-8").write(s)
print("patched")
