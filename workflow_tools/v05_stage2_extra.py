r"""Adds box "join6" to STEP 12 of the saved Freedom_SDXL_v05.json: stage 2's instruction = her clothes + the clothes
ending + the extra words (look_extra). Without the extra words the clothes pass cleaned Monika's glitch away (full run,
2026-11-16). Edits in place; does nothing if the box is there. Run v05_picture_conversion_layout.py after it.
"""
import json, os
V05 = os.path.join(r"F:\Apps\freedom_system\REPO_comfyUI\user\default\workflows", "Freedom_SDXL_v05.json")


def main():
    w = json.load(open(V05, encoding="utf-8"))
    roles = {n["properties"]["freedom_ddlc_role"]: n for n in w["nodes"]
             if isinstance(n.get("properties"), dict) and n["properties"].get("freedom_ddlc_role")}
    if "join6" in roles:
        print("already there"); return
    byid = {n["id"]: n for n in w["nodes"]}
    j5, enc, extra = roles["join5"], roles["enc2_pos"], roles["look_extra"]
    w["last_node_id"] += 1
    j6 = {"id": w["last_node_id"], "type": "StringConcatenate", "pos": list(j5["pos"]), "size": [600, 200], "flags": {},
          "order": max(n.get("order", 0) for n in w["nodes"]) + 1, "mode": j5.get("mode", 0),
          "inputs": [{"name": "string_a", "type": "STRING", "widget": {"name": "string_a"}, "link": None},
                     {"name": "string_b", "type": "STRING", "widget": {"name": "string_b"}, "link": None}],
          "outputs": [{"name": "STRING", "type": "STRING", "links": []}],
          "title": "STEP 12zz  -  StringConcatenate  -  + extra words  (= stage 2's instruction)",
          "properties": {"Node name for S&R": "StringConcatenate", "freedom_ddlc_role": "join6"},
          "widgets_values": ["", "", " "], "color": j5.get("color"), "bgcolor": j5.get("bgcolor")}
    if j5.get("properties", {}).get("freedom_mode_lock"):
        j6["properties"]["freedom_mode_lock"] = True
    w["nodes"].append(j6)
    byid[j6["id"]] = j6
    # move the join5 -> stage 2 instruction wire to join6
    pin = [i["name"] for i in enc["inputs"]].index("prompt")
    old = enc["inputs"][pin]["link"]
    for l in w["links"]:
        if l[0] == old:
            l[1], l[2] = j6["id"], 0
    j5["outputs"][0]["links"] = [x for x in j5["outputs"][0]["links"] if x != old]
    j6["outputs"][0]["links"].append(old)

    def link(s, d, name):
        w["last_link_id"] += 1
        lid = w["last_link_id"]
        i = [x["name"] for x in d["inputs"]].index(name)
        w["links"].append([lid, s["id"], 0, d["id"], i, "STRING"])
        s["outputs"][0]["links"] = (s["outputs"][0].get("links") or []) + [lid]
        d["inputs"][i]["link"] = lid
    link(j5, j6, "string_a")
    link(extra, j6, "string_b")
    j5["title"] = j5["title"].replace("(= stage 2's instruction; page try: Sayori)", "(stage 2; page try: Sayori)")
    tmp = V05 + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(w, f, indent=2)
    os.replace(tmp, V05)
    print("added join6, node", j6["id"])


if __name__ == "__main__":
    main()
