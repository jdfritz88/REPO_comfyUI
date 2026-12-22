"""The check for missing parts, at every start of the start file (user, 2026-11-05: "it should offer to download any
missing components", "check for missing components and updates. If all are installed and updated then it runs normally").

Run two ways, so it uses only what comes with Python itself:
  - by start_comfyui.py, with ComfyUI's own Python, at each start and before menus 8 and 9;
  - by start_comfyui.bat, with a plain Python, when ComfyUI's own Python folder is missing or broken.

Parts, in the order they depend on each other: git, ComfyUI, its Python folder, its helper packages, the add-ons, the hidden
browser, Tailscale. Models are not parts: they are very large and each person picks their own.

Nothing downloads without a yes. All here = one line on screen, no log, and the start goes on. Something was missing = the last
screen says what was installed, what was not and why, and a log is written; a part that failed = the log also opens.

start_comfyui_parts.json holds what "complete" means: the exact versions of ComfyUI, the add-ons and the packages. It is
rewritten by itself whenever nothing is missing, so it follows every update.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import time

import start_comfyui as sc

PARTS_FILE = os.path.join(sc.DATA, "start_comfyui_parts.json")
GIT_IN_PROGRAM_FILES = os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), "Git", "cmd")
BROWSER_TEST = ("from playwright.sync_api import sync_playwright as s\n"
                "with s() as p:\n"
                "    p.chromium.launch().close()\n")
PACKAGE_LIST = ("import importlib.metadata as m, json\n"
                "print(json.dumps(sorted({d.metadata['Name'] + '==' + d.version for d in m.distributions()"
                " if d.metadata['Name']})))\n")


class Report:
    def __init__(self):
        self.lines, self.done, self.failed, self.declined, self.notes = [], [], [], [], []

    def say(self, text):
        print(text)
        self.lines.append(text)

    def finish(self):
        for note in self.notes:
            print(f"  Note: {note}")
        if not (self.done or self.failed or self.declined):
            print("  All parts are here.")
            return
        self.say("\n==================================================")
        self.say("  MISSING PARTS - WHAT HAPPENED")
        self.say("==================================================")
        for name in self.done:
            self.say(f"  [x] {name}: installed.")
        for name, why in self.failed:
            self.say(f"  [ ] {name}: NOT installed. Why: {why}")
        for name, why in self.declined:
            self.say(f"  [ ] {name}: not installed, because {why}")
        os.makedirs(sc.CHECK_LOGS, exist_ok=True)
        path = os.path.join(sc.CHECK_LOGS, time.strftime("%Y-%m-%d_%H%M%S_parts.txt"))
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(self.lines) + "\n")
        print(f"  Log: {path}")
        if self.failed:
            print("  The log opens now for you to read.")
            sc.open_for_user(path)


class PartProblem(Exception):
    pass


def run_show(cmd, r, cwd=None):
    """Run a download with its progress on screen and in the log. Stops with the last line it printed."""
    p = subprocess.Popen(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    last = ""
    for line in p.stdout:
        line = line.rstrip()
        if line:
            last = line
            r.say("    " + line)
    if p.wait():
        raise PartProblem(f"{os.path.basename(cmd[0])} stopped with: {last}")


def winget_install(package, page):
    """Windows' own installer tool. It runs in this window, so its own terms and questions are the person's to answer."""
    tool = shutil.which("winget")
    if not tool:
        raise PartProblem(f"this PC does not have Windows' installer tool (winget). Get it from {page}, then start this again")
    subprocess.run([tool, "install", "--id", package, "--exact"])


# --------------------------------------------------------------------------- #
# Is it here?
# --------------------------------------------------------------------------- #
def venv_python():
    return sc.COMFY_ARGV[0]


def quiet(cmd, timeout=120):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, errors="replace", timeout=timeout)
    except (OSError, subprocess.TimeoutExpired):
        return None


def have_git():
    if not shutil.which("git") and os.path.isdir(GIT_IN_PROGRAM_FILES):
        os.environ["PATH"] = GIT_IN_PROGRAM_FILES + os.pathsep + os.environ["PATH"]   # installed just now, or not on PATH
    return bool(shutil.which("git"))


def have_comfyui():
    return os.path.isfile(os.path.join(sc.APP, "main.py"))


def have_venv():
    r = quiet([venv_python(), "-c", "import sys"], 60)
    return bool(r) and r.returncode == 0


def plain_name(pin):
    return re.sub(r"[-_.]+", "-", pin.split("==")[0]).lower()


def installed_packages():
    r = quiet([venv_python(), "-c", PACKAGE_LIST], 60)
    return json.loads(r.stdout) if r and r.returncode == 0 else []


def missing_packages(parts):
    have = {plain_name(p) for p in installed_packages()}
    return [p for p in parts.get("packages", []) if plain_name(p) not in have]


def missing_addons(parts):
    return [a for a in parts.get("addons", []) if not os.path.isdir(os.path.join(sc.CUSTOM_NODES, a["name"]))]


def missing_own_addons(parts):
    return [n for n in parts.get("own_addons", []) if not os.path.isdir(os.path.join(sc.CUSTOM_NODES, n))]


def have_browser():
    r = quiet([venv_python(), "-c", BROWSER_TEST], 90)
    return bool(r) and r.returncode == 0


def have_tailscale():
    return os.path.exists(sc.TAILSCALE_EXE)


# --------------------------------------------------------------------------- #
# Getting it
# --------------------------------------------------------------------------- #
def get_comfyui(parts, r):
    c = parts.get("comfyui")
    if not c:
        raise PartProblem("the parts list (start_comfyui_parts.json) is missing, so the right version is not known")
    git = ["git", "-C", sc.APP]
    os.makedirs(sc.APP, exist_ok=True)   # not a clone: ComfyUI's Python folder may already sit in this folder
    run_show(git + ["init", "-q"], r)
    if "upstream" in sc.git("remote", cwd=sc.APP)[1].split():    # a download that was stopped earlier
        run_show(git + ["remote", "set-url", "upstream", c["url"]], r)
    else:
        run_show(git + ["remote", "add", "upstream", c["url"]], r)
    run_show(git + ["fetch", "upstream"], r)
    run_show(git + ["checkout", "-q", "-f", "-B", "master", c["commit"]], r)


def build_venv(r):
    venv = os.path.dirname(os.path.dirname(venv_python()))
    if os.path.exists(venv):             # kept, not deleted: it may be a copy from another PC
        os.rename(venv, venv + time.strftime("_broken_%Y-%m-%d_%H%M%S"))
    run_show([sys.executable, "-m", "venv", venv], r)


def get_packages(parts, pins, r):
    os.makedirs(sc.CHECK_LOGS, exist_ok=True)
    wanted = os.path.join(sc.CHECK_LOGS, "parts_packages_wanted.txt")
    with open(wanted, "w", encoding="utf-8") as f:
        f.write("\n".join(pins) + "\n")
    cmd = [venv_python(), "-m", "pip", "install", "--no-deps", "-r", wanted]   # the list already names every package
    if parts.get("torch_index"):
        cmd += ["--extra-index-url", parts["torch_index"]]
    try:
        run_show(cmd, r)
    finally:
        os.remove(wanted)


def get_addon(a, r):
    os.makedirs(sc.CUSTOM_NODES, exist_ok=True)
    # fetched under another name and renamed when whole, so a stopped download never looks like an installed add-on
    part_way = os.path.join(sc.CUSTOM_NODES, "__partial_" + a["name"])
    if os.path.exists(part_way):
        subprocess.run(["cmd", "/c", "rmdir", "/s", "/q", part_way])
    run_show(["git", "clone", "--recurse-submodules", a["url"], part_way], r)
    run_show(["git", "-C", part_way, "checkout", "-q", a["commit"]], r)    # an add-on's own install script is never run
    if a.get("repair"):                  # this install's own repair of the maker's code, written down by save_parts
        repair = os.path.join(sc.CUSTOM_NODES, "__repair_" + a["name"] + ".diff")
        with open(repair, "w", encoding="utf-8", newline="") as f:
            f.write(a["repair"])
        try:
            run_show(["git", "-C", part_way, "apply", "--ignore-whitespace", repair], r)
        finally:
            os.remove(repair)
    os.rename(part_way, os.path.join(sc.CUSTOM_NODES, a["name"]))


def get_browser(r):
    run_show([venv_python(), "-m", "playwright", "install", "chromium"], r)


# --------------------------------------------------------------------------- #
# The check itself
# --------------------------------------------------------------------------- #
def ask(question):
    """A yes/no question, answered with a number like every question in the start files (user, 2026-11-19).
    This file runs without start_comfyui.py (the .bat calls it with a plain Python), so it has its own copy."""
    print(f"  {question}")
    print("    1. Yes")
    print("    2. No")
    while True:
        try:
            ans = input("  Choose [1-2]: ").strip()
        except (EOFError, KeyboardInterrupt):
            return False
        if ans in ("1", "2"):
            return ans == "1"
        print("  Type 1 or 2.")


def part(r, offer, name, what, source, get, here):
    """Offer one missing part, get it, and look again. Returns True when it is here afterwards."""
    if not offer:
        return False
    r.say(f"\n  MISSING: {name}. {what}")
    r.say(f"  It comes from {source}.")
    if not ask(f"Download and install {name}?"):
        r.declined.append((name, "you said no."))
        return False
    try:
        get()
    except (OSError, PartProblem, subprocess.SubprocessError) as e:
        r.failed.append((name, str(e)))
        return False
    if here():
        r.done.append(name)
        return True
    r.failed.append((name, "the download finished, but the part still cannot be found."))
    return False


def fix_model_paths(r):
    """A folder of models named for another PC is pointed at the same folder beside this install. Models are never
    downloaded; a folder that is not here is only mentioned."""
    path = os.path.join(sc.DATA, "extra_model_paths.yaml")
    if not os.path.isfile(path):
        return
    with open(path, encoding="utf-8") as f:
        lines = f.readlines()
    changed = False
    for i, line in enumerate(lines):
        m = re.match(r"(\s*base_path:\s*)(.+?)\s*$", line)
        if not m or os.path.isdir(os.path.join(sc.DATA, m.group(2))):
            continue
        value = m.group(2).replace("\\", "/")
        at = value.lower().find("app_cabinet/")
        here = os.path.join(os.path.dirname(sc.CABINET), value[at:]) if at >= 0 else ""
        if here and os.path.isdir(here):
            lines[i] = m.group(1) + here.replace("\\", "/") + "\n"
            changed = True
            r.say(f"  The shared models folder now points to {os.path.normpath(here)}")
        else:
            r.notes.append(f"the shared models folder {value} is not on this PC. Models are not downloaded here.")
    if changed:
        with open(path, "w", encoding="utf-8") as f:
            f.writelines(lines)


def load_parts():
    try:
        with open(PARTS_FILE, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def save_parts():
    """Write down what this complete install is made of. Only called when nothing is missing."""
    names = sc.git("remote", cwd=sc.APP)[1].split()
    remote = "upstream" if "upstream" in names else (names[0] if names else "")
    addons, own = [], []
    for name, info in sc.addons_from_folders().items():
        path = os.path.join(sc.CUSTOM_NODES, name)
        if not os.path.isdir(path):
            continue
        if info["url"]:
            addon = {"name": name, "url": info["url"], "commit": sc.git("rev-parse", "HEAD", cwd=path)[1]}
            repair = subprocess.run(["git", "-C", path, "diff"], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
            if repair:                   # the maker's download does not hold it, so a new PC would lack it
                addon["repair"] = repair
            addons.append(addon)
        else:
            own.append(name)
    pins = [p for p in installed_packages() if plain_name(p) != "pip"]
    cuda = next((m.group(1) for p in pins for m in [re.match(r"torch==.*\+(cu\d+)$", p)] if m), "")
    parts = {"python": "3.13",
             "comfyui": {"url": sc.git("remote", "get-url", remote, cwd=sc.APP)[1],
                         "commit": sc.git("rev-parse", "HEAD", cwd=sc.APP)[1]},
             "addons": addons, "own_addons": own, "packages": pins,
             "torch_index": f"https://download.pytorch.org/whl/{cuda}" if cuda else ""}
    if parts != load_parts():
        with open(PARTS_FILE, "w", encoding="utf-8") as f:
            json.dump(parts, f, indent=1)


def check_all(offer=True):
    """offer=False only looks, for when the .bat has just asked. Returns True when an update could run."""
    r = Report()
    print("\n  Checking that every part is here ...")
    parts = load_parts()
    fix_model_paths(r)
    for folder in ("input", "output"):   # ComfyUI makes these after the add-ons load, and one add-on needs output before that
        os.makedirs(os.path.join(sc.DATA, folder), exist_ok=True)

    git = have_git() or part(
        r, offer, "git", "It downloads ComfyUI and the add-ons, and updates need it.", "its maker, through Windows' installer tool",
        lambda: winget_install("Git.Git", "https://git-scm.com/download/win"), have_git)

    comfy = have_comfyui()
    if not comfy and not git:
        r.failed.append(("ComfyUI", "it cannot be downloaded without git."))
    elif not comfy:
        comfy = part(r, offer, "ComfyUI", "This is the app itself.", "its maker's page on GitHub",
                     lambda: get_comfyui(parts, r), have_comfyui)
    maker_box = os.path.join(sc.APP, "custom_nodes", "websocket_image_save.py")   # ComfyUI's own; read from sc.CUSTOM_NODES here
    if os.path.isfile(maker_box) and not os.path.exists(os.path.join(sc.CUSTOM_NODES, os.path.basename(maker_box))):
        os.makedirs(sc.CUSTOM_NODES, exist_ok=True)
        shutil.copy2(maker_box, sc.CUSTOM_NODES)

    venv = have_venv()
    if not venv and os.path.basename(os.path.dirname(os.path.dirname(sys.executable))).lower() == "venv":
        r.failed.append(("ComfyUI's Python folder", "it stopped working while in use."))
    elif not venv:
        venv = part(r, offer, "ComfyUI's Python folder", "ComfyUI runs on it. The helper packages go in it next.",
                    "this PC's own Python, so nothing is downloaded yet", lambda: build_venv(r), have_venv)

    packages = venv
    pins = missing_packages(parts) if venv else []
    if pins:
        packages = part(r, offer, f"{len(pins)} helper package(s)",
                        "ComfyUI and its add-ons need them. All of them together take about 5 GB of disk space.",
                        "the public package store (PyPI) and PyTorch's own site",
                        lambda: get_packages(parts, pins, r), lambda: not missing_packages(parts))

    for a in missing_addons(parts):
        if not git:
            r.failed.append((a["name"], "it cannot be downloaded without git."))
            continue
        part(r, offer, a["name"], "This add-on is part of this ComfyUI.", a["url"], lambda a=a: get_addon(a, r),
             lambda a=a: os.path.isdir(os.path.join(sc.CUSTOM_NODES, a["name"])))
    for name in missing_own_addons(parts):
        r.failed.append((name, "this add-on is part of the start files' own folder and has no download. Copy that folder again."))

    browser = packages and have_browser()
    if packages and not browser:
        browser = part(r, offer, "the hidden browser", "Updates use it to open and test the workflow. It takes about 700 MB.",
                       "Playwright's download site", lambda: get_browser(r), have_browser)

    tailscale = have_tailscale() or part(
        r, offer, "Tailscale", "It lets your phone reach ComfyUI. After installing, open it once and sign in yourself.",
        "its maker, through Windows' installer tool",
        lambda: winget_install("Tailscale.Tailscale", "https://tailscale.com/download/windows"), have_tailscale)

    ready = bool(git and comfy and venv and packages and browser)
    complete = ready and tailscale and not (missing_addons(parts) or missing_own_addons(parts))
    if offer:
        r.finish()
    if complete:
        save_parts()
    return ready


def bat_main():
    """The .bat's way in, with a plain Python, when ComfyUI's own Python folder is missing or broken."""
    try:
        check_all()
    except Exception:
        sc.crash_report("the check for missing parts")


if __name__ == "__main__":
    bat_main()
