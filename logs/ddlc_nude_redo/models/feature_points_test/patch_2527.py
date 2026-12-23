p = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\models\feature_points_test\keep_test.py"
s = open(p, encoding="utf-8").read()
old = '''    out[15].update(control="depth", strength=0.75'''
new = '''    out[15].update(control="skeleton", strength=1.0, window="0-0.55", mask="grown", words=ALL, cfg=2.5,
                   two_pass=False, picture2=True)                       # k22's frame, grown mask against the halo
    out[16].update(control="skeleton", strength=1.0, window="0-0.55", mask="grown", words=ALL, cfg=2.5,
                   two_pass=True, picture2=True, detail=["socks"], detail_control=0.0)   # + socks by words
    out[17].update(control="skeleton", strength=0.8, window="0-0.55", mask="grown", words=ALL, cfg=2.5,
                   two_pass=False, picture2=True)                       # a little weaker
    out[1].update(control="depth", strength=0.75'''
assert old in s
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8").write(s)
print("ok")
