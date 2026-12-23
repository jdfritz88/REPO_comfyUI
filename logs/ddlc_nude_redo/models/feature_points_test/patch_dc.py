p = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\models\feature_points_test\keep_test.py"
s = open(p, encoding="utf-8").read()
s = s.replace('''def second(name, k, k_first, bands=None):''', '''def second(name, k, k_first, bands=None, strength=0.7):''')
s = s.replace('''    spec = {"control": "skeleton", "strength": 0.7, "window": "0-1", "cfg": 2.5,''',
'''    spec = {"control": "skeleton" if strength else "none", "strength": strength, "window": "0-1", "cfg": 2.5,''')
s = s.replace('''                p2, src2, run2, temps2 = second(name, k + "b", k, spec.get("detail"))''',
'''                p2, src2, run2, temps2 = second(name, k + "b", k, spec.get("detail"), spec.get("detail_control", 0.7))''')
s = s.replace('''    out[14].update(control="depth", strength=0.75, window="0-0.35", mask="grown", words=[FIX], cfg=2.5,
                   two_pass=True, picture2=True, ctl_mask=False, detail=["socks"])   # k15 = the same''',
'''    out[14].update(control="depth", strength=0.75, window="0-0.35", mask="grown", words=[FIX], cfg=2.5,
                   two_pass=True, picture2=True, ctl_mask=False, detail=["socks"])   # k15 = the same
    out[15].update(control="depth", strength=0.75, window="0-0.35", mask="grown", words=[FIX], cfg=2.5,
                   two_pass=True, picture2=True, ctl_mask=False, detail=["socks"], detail_control=0.0)  # sock pass no control''')
open(p, "w", encoding="utf-8").write(s)
print("patched")
