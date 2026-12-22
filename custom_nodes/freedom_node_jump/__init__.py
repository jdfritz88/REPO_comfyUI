"""Jump to a node, and favorite boxes (user, 2026-12-01 and 2026-12-02).

The page does the jumping (web/node_jump.js): it finds the box whose title starts with the typed label (12ef), or the
group frame with the typed number (Group 12), in ComfyUI's own graph (user, 2026-12-02, Q247 = 1).
Since 2026-12-02 the jump and the favorite boxes are two buttons on ComfyUI's Run bar (web/run_bar.js). The
FreedomNodeJump box below is the jump as a box on the canvas; v05 uses the Run bar button.

Favorite boxes: each workflow has its own list, kept in user/default/freedom_favorites/<workflow file name>.json
and written the moment Add or Remove is pressed. The workflow file itself is never written."""
import json
import os
import re

import folder_paths
from aiohttp import web
from server import PromptServer


class FreedomNodeJump:
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {}}

    RETURN_TYPES = ()
    FUNCTION = "run"
    CATEGORY = "Freedom"
    DESCRIPTION = ("Type a box label (the number and letters at the start of its title, for example 12ef) and the "
                   "canvas jumps to that box and selects it; type a number alone (12) to jump to that group. "
                   "Only moves the view; it changes nothing in the workflow.")

    def run(self):
        return ()


FAV_DIR = os.path.join(folder_paths.get_user_directory(), "default", "freedom_favorites")


def _fav_file(workflow):
    """The list's file for a workflow path such as 'workflows/Freedom_SDXL_v05.json' (sub-folders kept in the name)."""
    name = str(workflow or "").replace("\\", "/")
    if name.startswith("workflows/"):
        name = name[len("workflows/"):]
    name = re.sub(r"[^A-Za-z0-9 ._()\-]+", "_", name.replace("/", "__")).strip(" .")
    if not name:
        return None
    if not name.lower().endswith(".json"):
        name += ".json"
    return os.path.join(FAV_DIR, name)


def _clean(items):
    out, seen = [], set()
    for it in items if isinstance(items, list) else []:
        try:
            nid = int(it.get("id"))
        except (TypeError, ValueError, AttributeError):
            continue
        if nid in seen:
            continue
        seen.add(nid)
        out.append({"id": nid, "title": str(it.get("title") or "")[:300]})
    return out


@PromptServer.instance.routes.get("/freedom/favorites/list")
async def favorites_list(request):
    path = _fav_file(request.query.get("workflow"))
    if not path:
        return web.json_response({"ok": False, "error": "No workflow name was given."})
    items = []
    if os.path.isfile(path):
        try:
            with open(path, encoding="utf-8") as f:
                items = _clean(json.load(f).get("favorites"))
        except (OSError, ValueError) as e:
            return web.json_response({"ok": False, "error": "The favorites file could not be read: %s" % e})
    return web.json_response({"ok": True, "favorites": items})


@PromptServer.instance.routes.post("/freedom/favorites/save")
async def favorites_save(request):
    try:
        body = await request.json()
    except ValueError:
        return web.json_response({"ok": False, "error": "The page sent no readable list."})
    path = _fav_file(body.get("workflow"))
    if not path:
        return web.json_response({"ok": False, "error": "No workflow name was given."})
    items = _clean(body.get("favorites"))
    try:
        os.makedirs(FAV_DIR, exist_ok=True)
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({"workflow": body.get("workflow"), "favorites": items}, f, indent=1, ensure_ascii=False)
        os.replace(tmp, path)
    except OSError as e:
        return web.json_response({"ok": False, "error": "The favorites file could not be written: %s" % e})
    return web.json_response({"ok": True, "favorites": items})


NODE_CLASS_MAPPINGS = {"FreedomNodeJump": FreedomNodeJump}
NODE_DISPLAY_NAME_MAPPINGS = {"FreedomNodeJump": "Jump to a box label or group"}
WEB_DIRECTORY = "./web"
__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS", "WEB_DIRECTORY"]
