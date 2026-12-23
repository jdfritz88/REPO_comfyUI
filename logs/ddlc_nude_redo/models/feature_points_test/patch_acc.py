p = r"F:\Apps\freedom_system\REPO_comfyUI\custom_nodes\freedom_pose_map\nodes.py"
s = open(p, encoding="utf-8").read()
start = s.index('    if st("accessory, light") == "seen":')
end = s.index('    return " ".join(out)')
s = s[:start] + s[end:]
open(p, "w", encoding="utf-8").write(s)
print("node: accessory lines out")

q = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\models\feature_points_test\keep_test.py"
s = open(q, encoding="utf-8").read()
s = s.replace('''    if POSE.get("words") and not picture:      # the pose words belong in the first pass only
        words = words + [POSE["words"]]''',
'''    if POSE.get("words") and not picture:      # the pose words belong in the first pass only
        words = words + [POSE["words"]]
    if not picture and (POSE.get("notice") or {}).get("accessory, red", {}).get("state") == "seen" or \\
            (not picture and (POSE.get("notice") or {}).get("accessory, light", {}).get("state") == "seen"):
        w = fp.woman_of_map(name)[1]
        acc = {"monika": "Her large white ribbon stays at the base of her ponytail, both of its loops.",
               "sayori": "Her large red bow stays at the top of her head, picture right, and her throat ribbon at the "
                         "front of her throat.",
               "natsuki": "Her pigtail's red ribbon, the second red ribbon and her fringe clip stay in their places.",
               "yuri": "Her two small hair clips stay above her temples."}.get(w)
        if acc:
            words = words + [acc]''')
open(q, "w", encoding="utf-8").write(s)
print("harness: per-woman accessories")
