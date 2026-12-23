p = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\models\feature_points_test\keep_test.py"
s = open(p, encoding="utf-8").read()

s = s.replace('''def setup_size(name):''', '''def code_stamp():
    """A short fingerprint of the code that makes a picture: the harness, the mapper node and the check module. Every
    result carries it, so a picture can never be mistaken for one made by other code (user, 2026-12-08)."""
    import hashlib
    h = hashlib.sha1()
    for f in (os.path.abspath(__file__),
              os.path.join(fp.REPO, "custom_nodes", "freedom_pose_map", "nodes.py"),
              os.path.join(fp.REPO, "custom_nodes", "freedom_picture_conversion", "sansclothes.py")):
        try:
            h.update(open(f, "rb").read())
        except OSError:
            h.update(b"missing")
    return h.hexdigest()[:10]


def setup_size(name):''')

s = s.replace('''                          "seconds": secs, "status": status, "outside": outside_change(name, to),''',
'''                          "seconds": secs, "status": status, "code": code_stamp(),
                          "outside": outside_change(name, to),''')

s = s.replace('''        print("WAY %s: outside strong %s (%s), changed %s, moved %s; %s %s" % (
            k,''', '''        print("WAY %s: code %s, outside strong %s (%s), changed %s, moved %s; %s %s" % (
            k, r.get("code"),''')
open(p, "w", encoding="utf-8").write(s)
print("patched")
