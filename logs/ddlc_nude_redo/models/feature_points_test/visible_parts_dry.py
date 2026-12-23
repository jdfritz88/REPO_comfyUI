import feature_points_test as fp
import keep_test as kt

name = "yuri__menu_art_y"
kt.setup_size(name)
kt.map_pose(name)
spec = dict(kt.NEW["upto50d01"])
p, src, run_dir, temps = kt.job(name, "dry", spec)
print("control", spec["control"], "strength", spec["strength"], "window", spec["window"], "steps", spec["steps"],
      "cfg", spec["cfg"])
print("avoid tail:", p["287"]["inputs"]["spring_avoid"][-180:])
print("prompt:", p["275"]["inputs"]["prompt"][:260])
print("detail words:", spec.get("detail_words"))
