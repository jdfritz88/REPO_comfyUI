p = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\models\feature_points_test\keep_test.py"
s = open(p, encoding="utf-8").read()

# the depth map, made once, is offered as a second control image
s = s.replace('''    POSE["keep"] = (keep[0].numpy() * 255).astype(np.uint8)''',
'''    POSE["keep"] = (keep[0].numpy() * 255).astype(np.uint8)
    dp = os.path.join(HERE, name + ".depth.png")
    POSE["depth"] = Image.open(dp).convert("RGB").resize((SIZEW, SIZEH), Image.LANCZOS) if os.path.exists(dp) else None''')

# job(): the depth control, and the denoise of a refine pass
s = s.replace('''    if spec["control"] != "none":                        # the pose condition, on top of the model before the sampler''',
'''    p["278"]["inputs"]["denoise"] = spec.get("denoise", 1.0)
    if spec["control"] == "depth" and POSE.get("depth") is not None:
        cf = "fpt_keep_depth_%s.png" % k
        POSE["depth"].save(os.path.join(fp.REPO, "input", cf))
        temps.append(os.path.join(fp.REPO, "input", cf))
        p["9601"] = {"class_type": "ModelPatchLoader", "inputs": {"name": PATCH}}
        p["9602"] = {"class_type": "LoadImage", "inputs": {"image": cf}}
        p["9603"] = {"class_type": "QwenImageDiffsynthControlnet", "inputs": {
            "model": p["278"]["inputs"]["model"], "model_patch": ["9601", 0], "vae": ["273", 0],
            "image": ["9602", 0], "strength": spec["strength"],
            "start_percent": float(spec["window"].split("-")[0]), "end_percent": float(spec["window"].split("-")[1])}}
        p["278"]["inputs"]["model"] = ["9603", 0]
    elif spec["control"] != "none":                      # the pose condition, on top of the model before the sampler''')

# run(): an optional refine pass between the first pass and the detail pass
s = s.replace('''            if spec["two_pass"]:''',
'''            if spec.get("refine"):
                pr, srcr, runr, tempsr = job(name, k + "r", {"control": "none", "strength": 0.0,
                                                             "window": "0-1", "cfg": 2.5, "words": [],
                                                             "mask_image": None, "denoise": spec["refine"]},
                                             picture=to)
                mader, secr, str_, _ = queue(pr, srcr, runr, ["9205"])
                shutil.move(mader["9205"], to)
                secs, status = secs + secr, status + " + refine"
                for tr in tempsr:
                    try:
                        os.remove(tr)
                    except OSError:
                        pass
            if spec["two_pass"]:''')

# the four experiments first
s = s.replace('''    # the final recipe, three seeds
    for i, seed in enumerate((20261123, 20261124, 20261125)):''',
'''    # experiments: depth control and the order structure -> refine -> detail
    ALL = [FIX, TURN, HIDDEN, SILHOUETTE, WAIST, KNEES]
    out[0].update(control="depth", strength=0.65, window="0-0.3", mask="none", words=ALL, cfg=2.5,
                  two_pass=False, picture2=True, ctl_mask=False)
    out[1].update(control="depth", strength=0.65, window="0-0.3", mask="none", words=ALL, cfg=2.5,
                  two_pass=True, picture2=True, ctl_mask=False, refine=0.45)
    out[2].update(control="depth", strength=0.8, window="0-0.5", mask="none", words=ALL, cfg=2.5,
                  two_pass=True, picture2=True, ctl_mask=False, refine=0.45)
    out[3].update(control="skeleton", strength=0.8, window="0-1", mask="none", words=ALL, cfg=2.5,
                  two_pass=True, picture2=True, ctl_mask=False, refine=0.45)
    for i, seed in enumerate((20261123, 20261124, 20261125)):''')
open(p, "w", encoding="utf-8").write(s)
print("patched")
