p = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\models\feature_points_test\keep_test.py"
s = open(p, encoding="utf-8").read()
pairs = [
    ("SIZE = 1536", "SIZEW, SIZEH = 1536, 1536\n\n\ndef setup_size(name):\n    \"\"\"The working size: the picture's own shape at long side 1536, rounded to 8 (rule B11).\"\"\"\n    global SIZEW, SIZEH\n    w, h = json.load(open(os.path.join(HERE, name + \".points.json\"), encoding=\"utf-8\"))[\"size\"]\n    z = 1536.0 / float(max(w, h))\n    SIZEW, SIZEH = int(round(w * z / 8.0)) * 8, int(round(h * z / 8.0)) * 8"),
    ("resize((SIZE, SIZE)", "resize((SIZEW, SIZEH)"),
    ("g = SIZE * 0.02", "g = SIZEW * 0.02"),
    ("fp.way_masks(name, SIZE)", "fp.way_masks(name, max(SIZEW, SIZEH))"),
    ('Image.new("RGB", (SIZE, SIZE), (235, 235, 235))', 'Image.new("RGB", (SIZEW, SIZEH), (235, 235, 235))'),
    ('z = SIZE / float(max(pic.size))', 'z = SIZEW / float(max(pic.size))'),
    ('z = SIZE / float(max(data["size"]))', 'z = SIZEW / float(max(data["size"]))'),
    ('Image.new("L", (SIZE, SIZE), 0)', 'Image.new("L", (SIZEW, SIZEH), 0)'),
    ("GaussianBlur(SIZE * 0.012)", "GaussianBlur(SIZEW * 0.012)"),
    ("head_and_pubic(name, SIZE)", "head_and_pubic(name, max(SIZEW, SIZEH))"),
    ("GaussianBlur(SIZE * 0.02)", "GaussianBlur(SIZEW * 0.02)"),
    ('Image.new("RGB", (SIZE, SIZE), (255, 255, 255))', 'Image.new("RGB", (SIZEW, SIZEH), (255, 255, 255))'),
    ("x * SIZE / 960.0", "x * SIZEW / 960.0"),
    ("y * SIZE / 960.0", "y * SIZEH / 1080.0"),
]
for a, b in pairs:
    s = s.replace(a, b)
open(p, "w", encoding="utf-8").write(s)
print("patched")
