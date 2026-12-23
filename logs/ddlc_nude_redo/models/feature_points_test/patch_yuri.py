p = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\models\feature_points_test\keep_test.py"
s = open(p, encoding="utf-8").read()

s = s.replace('''def masks(name):
    """The change masks at the working size: her clothes, the clothes grown, her breast band, and the keep mask."""
    raw = np.asarray(Image.open(os.path.join(HERE, name + ".mask_clothes.png")).convert("L").resize((SIZEW, SIZEH),
                                                                                                  Image.NEAREST))''',
'''def masks(name):
    """The change masks at the working size: her clothes, the clothes grown, her breast band, and the keep mask."""
    path = os.path.join(HERE, name + ".mask_clothes.png")
    if not os.path.exists(path):
        from freedom_pose_map.nodes import FreedomPoseMap          # the mapper is part of the recipe (rule B9 step 1)
        pic = json.load(open(os.path.join(HERE, name + ".points.json"), encoding="utf-8"))["picture"]
        import torch
        im = Image.open(pic).convert("RGBA")
        t = torch.from_numpy(np.asarray(im, np.float32)[None] / 255.0)
        _sk, cl, _keep, _w, _j = FreedomPoseMap().map_pose(t, max(SIZEW, SIZEH))
        Image.fromarray((cl[0].numpy() * 255).astype(np.uint8)).save(path)
    raw = np.asarray(Image.open(path).convert("L").resize((SIZEW, SIZEH), Image.NEAREST))''')

s = s.replace('''def pictures(name):
    """Picture 2: her drawing with red circles round each garment (the guard on what "take off" means)."""
    data = json.load(open(os.path.join(HERE, name + ".points.json"), encoding="utf-8"))
    pic = Image.open(data["picture"]).convert("RGBA")
    white = Image.new("RGB", pic.size, (255, 255, 255))
    white.paste(pic, mask=pic.split()[3])
    big = white.resize((SIZEW, SIZEH), Image.LANCZOS)
    d = ImageDraw.Draw(big)
    for poly in __import__("keep_clothes_mask").POLY:
        xs = [x * SIZEW / 960.0 for x, y in poly]
        ys = [y * SIZEH / 1080.0 for x, y in poly]
        d.ellipse([min(xs) - 10, min(ys) - 10, max(xs) + 10, max(ys) + 10], outline=(255, 0, 0), width=8)
    return big''',
'''def pictures(name):
    """Picture 2: her drawing with a red line round her clothes (the guard on what "take off" means)."""
    data = json.load(open(os.path.join(HERE, name + ".points.json"), encoding="utf-8"))
    pic = Image.open(data["picture"]).convert("RGBA")
    white = Image.new("RGB", pic.size, (255, 255, 255))
    white.paste(pic, mask=pic.split()[3])
    big = white.resize((SIZEW, SIZEH), Image.LANCZOS)
    m = np.asarray(Image.open(os.path.join(HERE, name + ".mask_clothes.png")).convert("L").resize((SIZEW, SIZEH),
                                                                                                  Image.NEAREST)) > 127
    from scipy import ndimage
    edge = m & ~ndimage.binary_erosion(m, np.ones((9, 9)))
    big.paste(Image.new("RGB", big.size, (255, 0, 0)), mask=Image.fromarray((edge * 255).astype(np.uint8)))
    return big''')

s = s.replace('''    res_path = os.path.join(FOLDER, name + ".results.json")''',
'''    setup_size(name)
    res_path = os.path.join(FOLDER, name + ".results.json")''')
open(p, "w", encoding="utf-8").write(s)
print("patched")
