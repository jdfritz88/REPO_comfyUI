p = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\models\feature_points_test\keep_test.py"
s = open(p, encoding="utf-8").read()
s = s.replace('''    m = m & cl''', '''    from scipy import ndimage
    m = m & ndimage.binary_dilation(cl, np.ones((7, 7)))''')
s = s.replace('''    out[19].update(control="skeleton", strength=1.0''', '''    out[20].update(control="skeleton", strength=1.0, window="0-0.55", mask="grown", words=ALL, cfg=2.5,
                   two_pass=True, picture2=True, detail=["socks"], detail_control=0.6)   # k30 + sock pass with light control
    out[19].update(control="skeleton", strength=1.0''')
open(p, "w", encoding="utf-8").write(s)
print("ok")
