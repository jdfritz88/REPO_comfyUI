import os
import keep_test as kt
from feature_points_test import HERE

name = "yuri__menu_art_y"
kt.setup_size(name)
kt.map_pose(name)
p = os.path.join(HERE, "keep", "control_skeleton.png")
kt.POSE["skeleton"].save(p)
print(p, kt.POSE["skeleton"].size)
