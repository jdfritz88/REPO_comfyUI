p = r"F:\Apps\freedom_system\REPO_comfyUI\custom_nodes\freedom_pose_map\nodes.py"
s = open(p, encoding="utf-8").read()
s = s.replace('''    for y in range(bottom - 1, int(top + 0.55 * (bottom - top)), -1):
        band = a[y]
        e = np.diff(np.concatenate([[0], band.astype(int), [0]]))
        starts, ends = np.nonzero(e == 1)[0], np.nonzero(e == -1)[0]
        if len(starts) >= 2 and starts[1] - ends[0] > 3:      # a real gap between the legs
            return (ends[0] + starts[1]) / 2.0, float(y), float(starts[1] - ends[0])
    return None''',
'''    want = top + 0.78 * (bottom - top)                  # the crotch sits near here, above the feet
    best = None
    for y in range(bottom - 1, int(top + 0.55 * (bottom - top)), -1):
        band = a[y]
        e = np.diff(np.concatenate([[0], band.astype(int), [0]]))
        starts, ends = np.nonzero(e == 1)[0], np.nonzero(e == -1)[0]
        if len(starts) >= 2 and starts[1] - ends[0] > 3:      # a real gap between the legs
            if best is None or abs(y - want) < abs(best[1] - want):
                best = ((ends[0] + starts[1]) / 2.0, float(y), float(starts[1] - ends[0]))
    return best''')
open(p, "w", encoding="utf-8").write(s)
print("patched nodes")

q = r"F:\Apps\freedom_system\REPO_comfyUI\custom_nodes\freedom_picture_conversion\sansclothes.py"
s = open(q, encoding="utf-8").read()
s = s.replace('''    if alpha is None or not np.any(alpha > 128):
        return "unclear", None, 0.0''',
'''    if alpha is None or not np.any(alpha > 128):
        return "unclear", None, 0.0
    try:                                                          # the mapper's own facing rule comes first (C0c)
        import sys
        _mp = os.path.join(REPO, "custom_nodes", "freedom_pose_map")
        if _mp not in sys.path:
            sys.path.insert(0, _mp)
        import nodes as _pm
        if _pm.crotch_point(alpha) is not None:
            _c = _pm.crotch_point(alpha)
            if _shoes_back(alpha):
                return "back", None, 0.8
    except Exception:                                             # noqa: BLE001
        pass''')
s = s.replace('''def _pose_class(rgb8, alpha, q=None):''', '''def _shoes_back(alpha):
    """Both shoes with their pointed ends tapering at the bottom edge = the body is turned away (the mapper's rule)."""
    from scipy import ndimage
    rows = np.nonzero((alpha > 128).any(1))[0]
    if len(rows) < 10:
        return False
    top, bottom = int(rows.min()), int(rows.max())
    band = alpha[int(bottom - 0.05 * (bottom - top)):] > 128
    e = np.diff(np.concatenate([[0], band.any(0).astype(int), [0]]))
    starts, ends = np.nonzero(e == 1)[0], np.nonzero(e == -1)[0] - 1
    if len(starts) != 2:
        return False
    out = []
    for x0, x1 in zip(starts, ends):
        up = band[-max(1, int(0.25 * band.shape[0])):, x0:x1 + 1].any(1).sum()
        out.append(band[-1, x0:x1 + 1].sum() <= 0.6 * max(1, up))
    return all(out)


def _pose_class(rgb8, alpha, q=None):''')
open(q, "w", encoding="utf-8").write(s)
print("patched sansclothes")
