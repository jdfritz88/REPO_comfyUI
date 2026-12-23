import json
import os

import feature_points_test as fp
from feature_points_test import HERE
import keep_test as kt

S = fp.sansclothes_module(cpu=True)
kt.setup_size("yuri__menu_art_y")
kt.map_pose("yuri__menu_art_y")
name = "yuri__menu_art_y"
to = os.path.join(HERE, "keep", name + ".upto50d35.to.png")
chk = kt.checks(S, to, "scorecard_probe", name)
r = {"scan": chk["scan"], "faults": chk["faults"], "clothes": chk["clothes"], "perfect": chk["perfect"],
     "checks": chk["lines"][1:]}
print(json.dumps({k: r[k] for k in ("clothes", "perfect", "faults")}, indent=1))
print("check lines stored:", len(r["checks"]))
for ln in r["checks"]:
    print("  " + ln[:110])
