"""Sheet of feeling photos for checking by eye: each member's uniform reference photo, then her new photos, on grey."""
import os, sys
from PIL import Image
D = r"F:\Apps\freedom_system\REPO_ddlc"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs", "ddlc_feeling_photos_2026-11-19")

def sheet(girl, words, name, W=300):
    paths = [os.path.join(D, "ddlc_assets_uniform", girl, "relaxed__happy.png")] + \
            [os.path.join(D, "DDLC_assets_uniform_extra_emotions", girl, w.replace(" ", "_") + ".png") for w in words]
    paths = [p for p in paths if os.path.exists(p)]
    cols = min(len(paths), 8); rows = (len(paths) + cols - 1) // cols
    s = Image.new("RGB", (W * cols, W * rows), (190, 190, 190))
    for i, p in enumerate(paths):
        im = Image.open(p).convert("RGBA").resize((W, W))
        s.paste(im, ((i % cols) * W, (i // cols) * W), im)
    s.save(os.path.join(OUT, name))

if __name__ == "__main__":
    sheet(sys.argv[1], sys.argv[2].split(","), sys.argv[3])
