p = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\models\feature_points_test\keep_test.py"
s = open(p, encoding="utf-8").read()
s = s.replace('''    parts = {"breast": breast_band(name), "pubic": pubic_band(name), "head": head_band(name), "socks": sock_band(name)}
    band = np.maximum.reduce([parts[b] for b in (bands or ("breast", "pubic", "head"))])''',
'''    bands = list(bands or ("breast", "pubic", "head"))
    if POSE.get("pubic_view") == "not in view":
        bands = [b for b in bands if b != "pubic"]        # her mound is out of view from behind
    parts = {"breast": breast_band(name), "pubic": pubic_band(name), "head": head_band(name), "socks": sock_band(name)}
    band = np.maximum.reduce([parts[b] for b in bands])''')
s = s.replace('''            "mask_image": band, "words": (["Her socks and shoes are gone: her bare legs and bare feet show."]''',
'''            "mask_image": band, "words": (["Her socks and shoes are gone: her bare legs and bare feet show."]''')
open(p, "w", encoding="utf-8").write(s)
print("patched")
