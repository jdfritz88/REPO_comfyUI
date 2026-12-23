p = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\models\feature_points_test\feature_points_test.py"
s = open(p, encoding="utf-8").read()
old = '''    words = p["287"]["inputs"]
    words.update(box("FreedomWordsSpring"))'''
new = '''    words = p["287"]["inputs"]
    words.update(box("FreedomWordsSpring"))
    # E8: with the mound out of view her words must not ask for pubic hair that cannot show
    if POSE.get("facing") == "back":
        import re
        for w in list(words):
            if isinstance(words[w], str) and "She has visible pubic hair:" in words[w]:
                words[w] = re.sub(r"She has visible pubic hair:.*?no hair on them\\.", "", words[w]).replace("  ", " ")'''
assert old in s
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8").write(s)
print("ok fp")

q = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\models\feature_points_test\keep_test.py"
s = open(q, encoding="utf-8").read()
old = '''    if n.get("hand", {}).get("state") == "not read":'''
new = '''    if POSE.get("facing") == "back" and any(ln.startswith("4.") and "MISSING" in ln for ln in lines):
        lines = [ln.replace("MISSING:", "MISSING (far side, may not show):") if ln.startswith("4.") else ln
                 for ln in lines]
    if n.get("hand", {}).get("state") == "not read":'''
assert old in s
s = s.replace(old, new, 1)
open(q, "w", encoding="utf-8").write(s)
print("ok harness")
