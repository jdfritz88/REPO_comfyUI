p = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\models\feature_points_test\keep_test.py"
s = open(p, encoding="utf-8").read()

s = s.replace("SIZEW, SIZEH = 1536, 1536", "SIZEW, SIZEH = 1536, 1536\nPOSE = {}      # the mapper's own output for this picture: words, skeleton, clothes, keep")

# job(): the mapper's words and skeleton go into every way
s = s.replace('''    words = list(spec["words"])
    if words:''',
'''    words = list(spec["words"])
    if POSE.get("words"):
        words = words + [POSE["words"]]
    if words:''')

s = s.replace('''    if spec["control"] != "none":                        # the pose condition, on top of the model before the sampler
        cf = "fpt_keep_skel_%s.png" % k
        skeleton(name, with_face=spec["control"] == "skeleton_face").save(os.path.join(fp.REPO, "input", cf))''',
'''    if spec["control"] != "none":                        # the pose condition, on top of the model before the sampler
        cf = "fpt_keep_skel_%s.png" % k
        sk = POSE.get("skeleton")
        (sk if sk is not None else skeleton(name, with_face=spec["control"] == "skeleton_face")).save(
            os.path.join(fp.REPO, "input", cf))''')

s = s.replace('''def masks(name):''', '''def map_pose(name):
    """The mapper, run on her picture (rule B9 step 1): the pose words, the skeleton, the clothes and the keep mask."""
    sys.path.insert(0, os.path.join(fp.REPO, "custom_nodes", "freedom_pose_map"))
    import nodes as pose_map
    import torch
    pic = json.load(open(os.path.join(HERE, name + ".points.json"), encoding="utf-8"))["picture"]
    im = Image.open(pic).convert("RGBA")
    t = torch.from_numpy(np.asarray(im, np.float32)[None] / 255.0)
    sk, cl, keep, words, _js = pose_map.FreedomPoseMap().map_pose(t, max(SIZEW, SIZEH))
    POSE["words"] = words
    POSE["skeleton"] = Image.fromarray((sk[0].numpy() * 255).astype(np.uint8))
    POSE["clothes"] = (cl[0].numpy() * 255).astype(np.uint8)
    POSE["keep"] = (keep[0].numpy() * 255).astype(np.uint8)


def masks(name):''')

# masks(): take the clothes straight from the mapper
s = s.replace('''    path = os.path.join(HERE, name + ".mask_clothes.png")
    if not os.path.exists(path):
        sys.path.insert(0, os.path.join(fp.REPO, "custom_nodes", "freedom_pose_map"))
        import nodes as pose_map                                   # the mapper is part of the recipe (rule B9 step 1)
        FreedomPoseMap = pose_map.FreedomPoseMap
        pic = json.load(open(os.path.join(HERE, name + ".points.json"), encoding="utf-8"))["picture"]
        import torch
        im = Image.open(pic).convert("RGBA")
        t = torch.from_numpy(np.asarray(im, np.float32)[None] / 255.0)
        _sk, cl, _keep, _w, _j = FreedomPoseMap().map_pose(t, max(SIZEW, SIZEH))
        Image.fromarray((cl[0].numpy() * 255).astype(np.uint8)).save(path)
    raw = np.asarray(Image.open(path).convert("L").resize((SIZEW, SIZEH), Image.NEAREST))''',
'''    path = os.path.join(HERE, name + ".mask_clothes.png")
    if POSE.get("clothes") is not None:
        Image.fromarray(POSE["clothes"]).save(path)
    elif not os.path.exists(path):
        map_pose(name)
        Image.fromarray(POSE["clothes"]).save(path)
    raw = np.asarray(Image.open(path).convert("L").resize((SIZEW, SIZEH), Image.NEAREST))''')

s = s.replace('''    setup_size(name)
    res_path = os.path.join(FOLDER, name + ".results.json")''',
'''    setup_size(name)
    map_pose(name)
    res_path = os.path.join(FOLDER, name + ".results.json")''')
open(p, "w", encoding="utf-8").write(s)
print("patched")
