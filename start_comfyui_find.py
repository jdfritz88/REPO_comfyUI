"""Find what is installed and what has a FINAL update - menu 8's first half (start_comfyui_update.py is the second).

The user's list (2026-11-05): 1) confirm which add-ons are installed, 2) check again in a different way, 3) confirm which
LoRAs are installed - ALL installed, not only loaded, 4) ask the developers' sites, Hugging Face and Civitai for updates
to ComfyUI, every add-on and every LoRA, 5) updates must be FINAL releases, not incremental beta releases.

What counts as a final release (read from each site's own answers, 2026-11-05):
  GitHub          a release that is not marked "pre-release" or draft, with a plain number (v3.4.1).
  Comfy Registry  (api.comfy.org, where add-on makers publish) a version with the status "Active". A version the
                  Registry holds as "Flagged" or "Banned" is not offered; it is shown as held back, with that word.
  Git tags        only for an add-on with neither of the above, and only plain numbers.
  Civitai         a version of the SAME base model, "Published" and "Public", put up on a later day than the one here
                  (two versions from one day are parts of a set, like Wan's high and low noise files), with no
                  beta-type word in its name.
  Hugging Face    has no releases. The file on the repo's main line, when an older commit there held this exact file.
A maker's main line between releases is never offered, so an add-on with no release at all is reported as such.
Every look-up has three answers (Q91 = 1): found, not there, or FAILED - and a failure is said, never taken as "none".
"""
import hashlib
import json
import os
import re
import ssl
import subprocess
import tomllib
import urllib.error
import urllib.parse
import urllib.request

import start_comfyui as sc
import start_comfyui_keys as keys

UA = {"User-Agent": "freedom-update-check"}
LORA_EXT = (".safetensors", ".sft", ".ckpt", ".pt", ".pt2", ".pth", ".bin", ".pkl")   # comfy/folder_paths.py
FINAL_NUMBER = re.compile(r"^v?\d+(\.\d+)*$")
BETA_WORDS = re.compile(r"\b(alpha|beta|preview|nightly|wip|experimental|draft|test|rc\d*)\b", re.I)
KEYS_FILE = keys.KEYS_FILE   # Add model's keys (model_adder.py KEYS_FILE)
PATCH_DIR = os.path.join(sc.CHECK_LOGS, "fixes_kept")


def _ctx():
    try:
        import certifi                   # the Windows store fails Civitai ("certificate has expired", 2026-11-05)
        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        return ssl.create_default_context()


def site_key(url):
    """The saved key of the website this address belongs to, or "" - else the Civitai browser sign-in's token
    (renewed by start_comfyui_keys when it is about to run out). A credential is only ever sent to its own website."""
    site = keys.site_of(url)
    if not site:
        return ""
    key = keys.saved(site)
    return key or keys.oauth_token(site)


_gh = []


def _github_token():
    """gh's own sign-in, when there is one: GitHub allows 60 questions an hour without it."""
    if not _gh:
        try:
            _gh.append(subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, timeout=15).stdout.strip())
        except Exception:
            _gh.append("")
    return _gh[0]


class _SafeRedirect(urllib.request.HTTPRedirectHandler):
    """Follow a redirect, but drop the sign-in header as soon as the address leaves the website it belongs to.
    A download is answered with a redirect to already-signed storage (Civitai: R2 "X-Amz-..."), and sending our own
    Authorization there too is refused ("Only one auth mechanism allowed")."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        new = super().redirect_request(req, fp, code, msg, headers, newurl)
        if new is not None and keys.site_of(new.full_url) != keys.site_of(req.full_url):
            for where in (new.headers, new.unredirected_hdrs):
                for name in ("Authorization", "authorization"):
                    where.pop(name, None)
        return new


_openers = {}


def _opener():
    """URL opener that keeps Civitai working: its own certificate check (the Windows store fails it, 2026-11-05) and
    the redirect rule above."""
    if "o" not in _openers:
        _openers["o"] = urllib.request.build_opener(_SafeRedirect, urllib.request.HTTPSHandler(context=_ctx()))
    return _openers["o"]


def open_url(url, timeout=60):
    headers = dict(UA)
    key = site_key(url)
    if key:
        headers["Authorization"] = "Bearer " + key
    elif url.startswith("https://api.github.com/") and _github_token():
        headers["Authorization"] = "Bearer " + _github_token()
    return _opener().open(urllib.request.Request(url, headers=headers), timeout=timeout)


def get_json(url):
    """(answer, why): answer is the data, or None with why = "not there" (the site's own 404) or the failure."""
    try:
        with open_url(url) as r:
            return json.loads(r.read().decode("utf-8")), ""
    except urllib.error.HTTPError as e:
        return None, "not there" if e.code == 404 else f"the site answered HTTP {e.code}"
    except Exception as e:
        return None, str(e) or type(e).__name__


def vtuple(v):
    """'v3.4.1' -> (3, 4, 1), with trailing zeros dropped, so 8.30 and 8.30.0 are the same version."""
    parts = [int(x) for x in re.findall(r"\d+", str(v).split("+")[0])]
    while parts and parts[-1] == 0:
        parts.pop()
    return tuple(parts)


# --------------------------------------------------------------------------- #
# Final releases
# --------------------------------------------------------------------------- #
def github_finals(url):
    """([{version, tag, date, source}], failure). Only final releases; empty when the maker publishes none."""
    m = re.search(r"github\.com[/:]([^/]+)/([^/]+?)(\.git)?/?$", url)
    if not m:
        return [], ""
    data, why = get_json(f"https://api.github.com/repos/{m.group(1)}/{m.group(2)}/releases?per_page=30")
    if data is None:
        return [], "" if why == "not there" else f"GitHub: {why}"
    return [{"version": r["tag_name"], "tag": r["tag_name"], "date": (r.get("published_at") or "")[:10],
             "source": "GitHub final release"} for r in data
            if not r.get("prerelease") and not r.get("draft") and FINAL_NUMBER.match(r["tag_name"])], ""


def registry_versions(node_id):
    """([active final versions], {held version: word}, failure) from the Comfy Registry."""
    if not node_id:
        return [], {}, ""
    data, why = get_json(f"https://api.comfy.org/nodes/{urllib.parse.quote(node_id)}/versions")
    if data is None:
        return [], {}, "" if why == "not there" else f"Comfy Registry: {why}"
    active, held = [], {}
    for x in data:
        word = str(x.get("status", "")).replace("NodeVersionStatus", "")
        if word == "Active" and not x.get("deprecated") and FINAL_NUMBER.match(x["version"]):
            active.append({"version": x["version"], "tag": "", "date": (x.get("createdAt") or "")[:10],
                           "source": "Comfy Registry final release"})
        elif word in ("Flagged", "Banned"):
            held[x["version"]] = word
    return active, held, ""


def tag_finals(url):
    r = subprocess.run(["git", "ls-remote", "--tags", "--refs", url], capture_output=True, text=True, errors="replace",
                       timeout=60)
    if r.returncode:
        return [], f"the maker's page: {r.stderr.strip()[-120:]}"
    tags = [line.rsplit("/", 1)[-1] for line in r.stdout.splitlines()]
    return [{"version": t, "tag": t, "date": "", "source": "tagged final version"} for t in tags
            if FINAL_NUMBER.match(t)], ""


def local_version(path):
    """(version, Registry name) from the add-on's own pyproject.toml; ("", "") without one."""
    try:
        with open(os.path.join(path, "pyproject.toml"), "rb") as f:
            p = tomllib.load(f).get("project", {})
        return str(p.get("version") or ""), str(p.get("name") or "")
    except Exception:
        return "", ""


def newest_final(url, node_id):
    """(newest final release or None, {held: word} newer than it, failure text, the older final releases)."""
    gh, f1 = github_finals(url)
    reg, held, f2 = registry_versions(node_id)
    cands = gh or reg
    failure = f1 or f2
    if not cands and not failure:
        cands, failure = tag_finals(url)
    keep = sorted((c for c in cands if not any(vtuple(c["version"]) == vtuple(h) for h in held)),
                  key=lambda c: vtuple(c["version"]), reverse=True)
    best = keep[0] if keep else None
    top = vtuple(best["version"]) if best else ()
    return best, {h: w for h, w in held.items() if vtuple(h) > top}, failure, keep[1:]


def commit_of(path, remote, release):
    """The exact commit of a final release: its tag, or - for a Registry version without a tag - the commit that set
    that version in pyproject.toml (the Registry publishes from that file). "" when it cannot be established."""
    r = subprocess.run(["git", "-C", path, "ls-remote", "--tags", "--refs", remote], capture_output=True, text=True,
                       errors="replace", timeout=60)
    for line in r.stdout.splitlines():
        tag = line.rsplit("/", 1)[-1]
        if FINAL_NUMBER.match(tag) and vtuple(tag) == vtuple(release["version"]):
            rc, _, _ = sc.git("fetch", "--quiet", remote, f"+refs/tags/{tag}:refs/tags/{tag}", cwd=path)
            _, sha, _ = sc.git("rev-list", "-n", "1", tag, cwd=path)
            if not rc and sha:
                return sha
    _, shallow, _ = sc.git("rev-parse", "--is-shallow-repository", cwd=path)
    if shallow == "true":
        sc.git("fetch", "--quiet", "--unshallow", remote, cwd=path)
    sc.git("fetch", "--quiet", remote, "HEAD", cwd=path)
    _, shas, _ = sc.git("log", "--format=%H", "FETCH_HEAD", "--", "pyproject.toml", cwd=path)
    found = ""
    for sha in shas.split():
        _, text, _ = sc.git("show", f"{sha}:pyproject.toml", cwd=path)
        m = re.search(r'^version\s*=\s*"([^"]+)"', text, re.M)
        if m and vtuple(m.group(1)) == vtuple(release["version"]):
            found = sha                  # keep walking back: the OLDEST commit with this number is the release
        elif found:
            break
    return found


def patch_path(key):
    """A kept fix to the update's own folder (a git patch)."""
    return os.path.join(PATCH_DIR, re.sub(r"[^\w.-]", "_", key) + ".patch")


def venv_fix_path(key):
    """A kept fix to ComfyUI's Python folder (venv), which git does not see: a folder with the files, what they replaced,
    and venv_fix.json (user, 2026-12-08, Q300 = 1)."""
    return os.path.join(PATCH_DIR, re.sub(r"[^\w.-]", "_", key) + "_venv")


def our_fix(path, key):
    """True when the changes in this folder are a fix this update tool made and kept."""
    p = patch_path(key)
    if not os.path.exists(p):
        return False
    return subprocess.run(["git", "-C", path, "apply", "--reverse", "--check", p], capture_output=True).returncode == 0


# --------------------------------------------------------------------------- #
# Steps 1 and 2: add-ons, two ways
# --------------------------------------------------------------------------- #
def confirm_addons(j):
    """Both searches, combined (user, 2026-11-05: no comparison on screen; everything either one found gets asked about)."""
    combined = dict(sc.addons_from_folders())
    log, loaded, failed = sc.addons_from_comfyui_log()
    for name in loaded | failed:
        combined.setdefault(name, {"maker": "", "url": ""})
    others = {n: v for n, v in combined.items() if not n.startswith("freedom_")}
    j.say("")
    j.say(f"1-2) Add-ons, searched two ways: {len(combined)} in all, {len(combined) - len(others)} of yours and "
          f"{len(others)} made by others.")
    if log is None:
        j.say("     The second search could not be done: no ComfyUI start log with its add-on list is in logs\\.")
    return others


# --------------------------------------------------------------------------- #
# Step 3: every LoRA installed
# --------------------------------------------------------------------------- #
def lora_folders():
    """Where ComfyUI looks for LoRAs: models\\loras and every "loras" line in extra_model_paths.yaml."""
    import yaml
    found = [os.path.join(sc.DATA, "models", "loras")]
    with open(os.path.join(sc.DATA, "extra_model_paths.yaml"), encoding="utf-8") as f:
        conf = yaml.safe_load(f) or {}
    for sect in conf.values():
        if isinstance(sect, dict) and sect.get("loras"):
            for line in str(sect["loras"]).splitlines():
                if line.strip():
                    found.append(os.path.normpath(os.path.join(sect.get("base_path", ""), line.strip())))
    return [d for i, d in enumerate(found) if os.path.isdir(d) and d not in found[:i]]


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 22), b""):
            h.update(block)
    return h.hexdigest()


def _lora_record(path, name):
    meta = {}
    try:
        with open(path.rsplit(".", 1)[0] + ".metadata.json", encoding="utf-8") as fh:
            meta = json.load(fh)
    except Exception:
        pass
    size = os.path.getsize(path)
    sha = meta.get("sha256") if meta.get("size") == size else ""   # a replaced file gets a new fingerprint
    return {"path": path, "name": name, "file": os.path.basename(path), "meta": meta,
            "sha": (sha or sha256_of(path)).lower(), "size": size}


def installed_loras(j):
    """Both searches, combined: the folders, and the list ComfyUI's own code makes. Every LoRA, loaded or not."""
    paths = {}
    for folder in lora_folders():
        for root, _dirs, files in os.walk(folder):
            for f in sorted(files):
                if f.lower().endswith(LORA_EXT):
                    path = os.path.join(root, f)
                    paths[os.path.normcase(os.path.normpath(path))] = (path, os.path.relpath(path, folder))
    listed, why = loras_from_comfyui()
    for name, path in (listed or {}).items():
        if path:
            paths.setdefault(os.path.normcase(os.path.normpath(path)), (path, name))
    found = [_lora_record(path, name) for path, name in paths.values()]
    j.say("")
    j.say(f"3) LoRAs, searched two ways: {len(found)} in all, loaded or not.")
    if listed is None:
        j.say(f"   The second search could not be done: {why}")
    return found


LORA_LIST_CODE = """
import json, sys
import comfy.options
comfy.options.enable_args_parsing()
from comfy.cli_args import args
import folder_paths, utils.extra_config
for paths in args.extra_model_paths_config or []:
    for path in paths:
        utils.extra_config.load_extra_path_config(path)
names = folder_paths.get_filename_list("loras")
print("LORA_LIST=" + json.dumps({n: folder_paths.get_full_path("loras", n) for n in names}))
"""


def loras_from_comfyui():
    """ComfyUI's own folder_paths code, given the same start settings as menu 1, lists what its LoRA menus offer.
    ({name: full path}, "") or (None, why)."""
    try:
        r = subprocess.run([sc.COMFY_ARGV[0], "-c", LORA_LIST_CODE, *sc.COMFY_ARGV[2:]], cwd=sc.APP, capture_output=True,
                           text=True, errors="replace", timeout=120)
    except (OSError, subprocess.TimeoutExpired) as e:
        return None, str(e)
    for line in r.stdout.splitlines():
        if line.startswith("LORA_LIST="):
            return json.loads(line[10:]), ""
    return None, (r.stderr.strip() or r.stdout.strip() or f"exit {r.returncode}")[-300:]


def _civitai(lora):
    """(state, text, update or None). state: found / not there / failed."""
    v, why = get_json("https://civitai.com/api/v1/model-versions/by-hash/" + lora["sha"])
    if v is None:
        return ("not there", "", None) if why == "not there" else ("failed", "Civitai: " + why, None)
    if not v.get("modelId"):
        return "failed", "Civitai's answer had no model number", None
    m, why = get_json(f"https://civitai.com/api/v1/models/{v['modelId']}")
    if m is None:
        return "failed", "Civitai model page: " + why, None
    mine = (v.get("publishedAt") or v.get("createdAt") or "")[:10]
    best = None
    for x in m.get("modelVersions") or []:
        day = (x.get("publishedAt") or x.get("createdAt") or "")[:10]
        if (x.get("id") != v["id"] and x.get("baseModel") == v.get("baseModel") and day > mine
                and x.get("status", "Published") == "Published" and x.get("availability", "Public") == "Public"
                and not BETA_WORDS.search(x.get("name") or "") and (best is None or day > best[0])):
            best = (day, x)
    text = f"Civitai: {m.get('name')} {v.get('name')} ({v.get('baseModel')})"
    if not best:
        return "found", text, None
    x = best[1]
    files = [f for f in x.get("files") or [] if f.get("name", "").lower().endswith(LORA_EXT)]
    f = next((f for f in files if f.get("primary")), files[0] if files else None)
    if not f or not (f.get("hashes") or {}).get("SHA256") or not f.get("downloadUrl"):
        return "failed", f"Civitai lists {x.get('name')} without a file and fingerprint to check it by", None
    return "found", text, {"kind": "lora", "key": "lora:" + lora["name"], "label": lora["name"], "name": lora["name"],
                           "from_desc": v.get("name"), "to_desc": x.get("name"), "date": best[0], "source": "Civitai",
                           "old": lora["path"], "url": f["downloadUrl"], "sha": f["hashes"]["SHA256"].lower(),
                           "file": f["name"], "page": f"civitai.com/models/{v['modelId']}"}


def _hf_repos(lora):
    text = json.dumps(lora["meta"].get("modelDescription") or "") + " " + json.dumps(lora["meta"].get("civitai") or {})
    repos = re.findall(r"huggingface\.co/([\w.-]+/[\w.-]+)", text)
    terms = [os.path.splitext(lora["file"])[0]] + lora["name"].replace("\\", "/").split("/")[:-1]
    failure = ""
    for t in terms:
        data, why = get_json("https://huggingface.co/api/models?limit=5&search=" + urllib.parse.quote(t[:60]))
        if data is None and why != "not there":
            failure = why
        repos += [r["id"] for r in data or []]
    return list(dict.fromkeys(r.removesuffix(".git") for r in repos))[:8], failure


def _huggingface(lora):
    """(state, text, update or None). A file is only called newer when an older commit of that repo held this exact
    file - a same-named file in somebody else's repo proves nothing."""
    repos, failure = _hf_repos(lora)
    for rid in repos:
        info, why = get_json(f"https://huggingface.co/api/models/{rid}?blobs=true")
        if info is None:
            failure = failure or ("" if why == "not there" else why)
            continue
        sibs = info.get("siblings") or []
        if any((s.get("lfs") or {}).get("sha256") == lora["sha"] for s in sibs):
            return "found", f"Hugging Face: {rid} holds this exact file", None
        for s in sibs:
            if os.path.basename(s.get("rfilename", "")) != lora["file"] or not s.get("lfs"):
                continue
            folder = os.path.dirname(s["rfilename"])
            commits, _ = get_json(f"https://huggingface.co/api/models/{rid}/commits/main")
            for c in (commits or [])[1:11]:
                tree, _ = get_json(f"https://huggingface.co/api/models/{rid}/tree/{c['id']}/{urllib.parse.quote(folder)}")
                if any((t.get("lfs") or {}).get("oid") == lora["sha"] for t in tree or []):
                    new = s["lfs"]["sha256"]
                    return "found", f"Hugging Face: {rid}", {
                        "kind": "lora", "key": "lora:" + lora["name"], "label": lora["name"], "name": lora["name"],
                        "from_desc": lora["sha"][:8], "to_desc": new[:8], "date": (info.get("lastModified") or "")[:10],
                        "source": "Hugging Face", "old": lora["path"], "sha": new, "file": lora["file"],
                        "url": f"https://huggingface.co/{rid}/resolve/main/{urllib.parse.quote(s['rfilename'])}",
                        "page": f"huggingface.co/{rid}"}
    return ("failed", "Hugging Face: " + failure, None) if failure else ("not there", "", None)


# --------------------------------------------------------------------------- #
# Steps 4 and 5: ask everybody
# --------------------------------------------------------------------------- #
def comfy_row(j):
    import start_comfyui_update as up
    j.say("   asking ComfyUI's maker ...", screen=False)
    try:
        s = up.comfy_release_status()
    except up.UpdateProblem as e:
        return None, f"ComfyUI: could NOT be checked - {e}"
    if s["changed"] and not our_fix(sc.APP, "comfyui"):
        return None, "ComfyUI: not offered - files in its own folder were changed on this PC"
    if not s["update"]:
        return None, f"ComfyUI: up to date ({s['here_desc']}; newest final release {s['newest']})"
    return {"key": "comfyui", "label": "ComfyUI", "kind": "comfyui", "name": "", "from": s["here"], "from_ref": s["branch"],
            "from_desc": s["here_desc"], "to": s["there"], "to_desc": s["newest"], "date": s["date"],
            "source": "GitHub final release", "url": s["url"], "old_fix": bool(s["changed"]), "remote": s["remote"],
            "older": s["older"]}, ""


def addon_row(name, v, j):
    """(update or None, what to say)."""
    path = os.path.join(sc.CUSTOM_NODES, name)
    if not v["url"]:
        return None, f"{name}: cannot be checked - no download record"
    j.say(f"   asking about {name} ...", screen=False)
    here, node_id = local_version(path)
    best, held, failure, older = newest_final(v["url"], node_id)
    held = {h: w for h, w in held.items() if not here or find_newer(h, here)}     # older than this copy: no news
    top = max(held, key=vtuple, default="")
    held_text = f"{top} is held back: the Comfy Registry marks it {held[top]}" if top else ""
    tail = f" - {held_text}" if held_text else ""
    if best is None:
        if failure:
            return None, f"{name}: could NOT be checked - {failure}"
        return None, f"{name}: its maker publishes no final release, only unfinished work, so nothing is offered{tail}"
    if not here:
        _, here, _ = sc.git("describe", "--tags", "--abbrev=0", cwd=path)
    if here and vtuple(best["version"]) <= vtuple(here):
        return None, f"{name}: up to date ({here}; newest final release {best['version']}){tail}"
    _, changed, _ = sc.git("status", "--porcelain", "--untracked-files=no", cwd=path)
    if changed and not our_fix(path, name):
        return None, f"{name}: not offered - files in it were changed on this PC, and an update would mix them"
    sha = commit_of(path, "origin", best)
    if not sha:
        return None, f"{name}: could NOT be checked - the code of final release {best['version']} was not found"
    _, head, _ = sc.git("rev-parse", "HEAD", cwd=path)
    _, branch, _ = sc.git("rev-parse", "--abbrev-ref", "HEAD", cwd=path)
    return {"key": name, "label": name, "kind": "addon", "name": name, "from": head,
            "from_ref": "" if branch == "HEAD" else branch, "from_desc": here or head[:8], "to": sha,
            "to_desc": best["version"], "date": best["date"], "source": best["source"], "url": v["url"],
            "old_fix": bool(changed), "remote": "origin",
            "older": [r for r in older if not here or find_newer(r["version"], here)][:2]}, \
        f"{name}: {held_text}" if held_text else ""


def find_newer(a, b):
    return vtuple(a) > vtuple(b)


def lora_row(lora, j):
    j.say(f"   asking about {lora['name']} ...", screen=False)
    cs, ct, cu = _civitai(lora)
    hs, ht, hu = _huggingface(lora)
    if cu or hu:
        return cu or hu, ""
    fails = [t for s, t in ((cs, ct), (hs, ht)) if s == "failed"]
    if fails:
        return None, f"{lora['name']}: could NOT be checked - {'; '.join(fails)}"
    if cs == "found" or hs == "found":
        return None, f"{lora['name']}: up to date ({ct or ht})"
    return None, f"{lora['name']}: not on Civitai or Hugging Face, so there is nothing to compare it with"


def find_everything(j):
    """Returns (updates in install order: ComfyUI, LoRAs, add-ons; lines that say why the rest have no update)."""
    addons = confirm_addons(j)
    loras = installed_loras(j)
    j.say("")
    j.say("4) Asking the developers' sites, Hugging Face and Civitai - final releases only:")
    rows, notes = [], []

    def take(row, note):
        if row:
            rows.append(row)
        if note:
            notes.append(note)
    take(*comfy_row(j))
    for lora in loras:
        take(*lora_row(lora, j))
    for name, v in addons.items():
        take(*addon_row(name, v, j))
    return rows, notes
