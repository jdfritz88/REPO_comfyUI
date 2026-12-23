import re

p = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\models\feature_points_test\keep_test.py"
s = open(p, encoding="utf-8").read()

# take the pubic sentence back out of SPECS (it fought the notice stage's "not in view")
for w in ("monika", "sayori", "natsuki", "yuri"):
    s = re.sub(r" Her pubic hair is a small, closely trimmed tuft of [a-z ]+ hair, one even colour, no wider than her "
               r"mound\.", "", s)

# a pubic line per woman, used only when the mound is actually in view
s = s.replace('K30_FRAME = dict(', '''PUBIC_SPEC = {
    "monika": "Her pubic hair is a small, closely trimmed tuft of coral brown hair, one even colour, no wider than her "
              "mound.",
    "sayori": "Her pubic hair is a small, closely trimmed tuft of coral pink hair, one even colour, no wider than her "
              "mound.",
    "natsuki": "Her pubic hair is a small, closely trimmed tuft of pastel pink hair, one even colour, no wider than her "
               "mound.",
    "yuri": "Her pubic hair is a small, closely trimmed tuft of dark purple hair, one even colour, no wider than her "
            "mound.",
}
K30_FRAME = dict(''', 1)

# the prompt takes the pubic line only when the notice stage saw the mound
s = s.replace('body = " ".join([spec["frame"], POSE.get("words") or "", SPECS.get(fp.woman_of_map(name)[1])])',
              'woman = fp.woman_of_map(name)[1]\n'
              '        mound = (POSE.get("notice") or {}).get("mound", {}).get("state")\n'
              '        body = " ".join([spec["frame"], POSE.get("words") or "", SPECS[woman],\n'
              '                         PUBIC_SPEC[woman] if mound == "seen" else ""])')
open(p, "w", encoding="utf-8").write(s)
print("patched")
