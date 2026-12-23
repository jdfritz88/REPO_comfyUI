import os
import sys

import feature_points_test as fp
import keep_test as kt

name = "yuri__menu_art_y"
kt.setup_size(name)
kt.map_pose(name)
spec = dict(kt.NEW["upto50d35"], seed=1)
p, src, run_dir, temps = kt.job(name, "probe", spec)
prompt = p["275"]["inputs"]["prompt"]
print("PROMPT START")
print(prompt)
print("PROMPT END")
print("pubic words present:", "pubic hair" in prompt.lower())
print("hide sentences present:", "hidden by the turn" in prompt, "not in view" in prompt)
