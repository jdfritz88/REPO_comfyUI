p = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\models\feature_points_test\keep_test.py"
s = open(p, encoding="utf-8").read()

s = s.replace('''def second(name, k, k_first):
    """The detail pass: the same seed, a low control strength, her breast band, pubic place and head, the detail words."""
    band = np.maximum.reduce([breast_band(name), pubic_band(name), head_band(name)])''',
'''def sock_band(name):
    """A soft band over her socks and shoes (the clothes still in the lowest quarter of her)."""
    data = json.load(open(os.path.join(HERE, name + ".points.json"), encoding="utf-8"))
    pic = Image.open(data["picture"]).convert("RGBA")
    a = np.asarray(pic.split()[3])
    rows = np.nonzero((a > 128).any(1))[0]
    t, b = int(rows.min()), int(rows.max())
    m = np.zeros_like(a, bool)
    m[int(t + 0.76 * (b - t)):] = True
    cl = np.asarray(Image.open(os.path.join(HERE, name + ".mask_clothes.png")).convert("L")) > 127
    m = m & cl
    img = Image.fromarray((m * 255).astype(np.uint8)).resize((SIZEW, SIZEH), Image.NEAREST)
    return np.asarray(img.filter(ImageFilter.GaussianBlur(SIZEW * 0.01)))


def second(name, k, k_first, bands=None):
    """The detail pass: the same seed, a low control strength, the bands asked for, the detail words."""
    parts = {"breast": breast_band(name), "pubic": pubic_band(name), "head": head_band(name), "socks": sock_band(name)}
    band = np.maximum.reduce([parts[b] for b in (bands or ("breast", "pubic", "head"))])''')

s = s.replace('''            "mask_image": band, "words": [BREAST, NIP2,''',
'''            "mask_image": band, "words": (["Her socks and shoes are gone: her bare legs and bare feet show."]
                                          if "socks" in (bands or ()) else []) + [BREAST, NIP2,''')

s = s.replace('''                p2, src2, run2, temps2 = second(name, k + "b", k)''',
'''                p2, src2, run2, temps2 = second(name, k + "b", k, spec.get("detail"))''')

s = s.replace('''    out[7].update(control="skeleton", strength=0.6, window="0-1", mask="clothes", words=[], cfg=2.5,
                  two_pass=False, picture2=True)          # the user's pick (old k06): the arm is kept inside the mask''',
'''    out[7].update(control="skeleton", strength=0.6, window="0-1", mask="clothes", words=[], cfg=2.5,
                  two_pass=False, picture2=True)          # the user's pick (old k06): the arm is kept inside the mask
    out[8].update(control="skeleton", strength=0.6, window="0-1", mask="clothes", words=[], cfg=2.5,
                  two_pass=True, picture2=True, detail=["socks", "pubic"])   # k08 + socks and mound only''')
open(p, "w", encoding="utf-8").write(s)
print("patched")
