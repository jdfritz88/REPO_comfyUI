import os
import sys

import feature_points_test as fp
from feature_points_test import HERE
import keep_test as kt

S = fp.sansclothes_module(cpu=True)
name = "yuri__menu_art_y"
kt.setup_size(name)
kt.map_pose(name)
chk = kt.checks(S, os.path.join(HERE, "keep", name + ".upto50d03.to.png"), "upto50d03", name)
print("clothes", chk["clothes"], "faults", chk["faults"], "perfect", chk["perfect"])
