"""Start, restart and quit ComfyUI on its own, without the kobold launcher - run by start_comfyui.bat.

The way ComfyUI is started and stopped is taken from REPO_koboldccp_sst_tts_media\\launcher.py (_make_comfyui_service,
Service.start / Service.stop), so both start it the same way (user, 2026-11-04: "Please make a bat that starts comfy").

One menu, shown the same way whether ComfyUI runs or not (user, 2026-11-19: "Lets consolidate to one menu"). Its top line
says what runs now, read fresh each time. Each choice has one key, the one shown:
  1 Start ComfyUI only               this PC only (127.0.0.1)
  2 Start ComfyUI, server and phone  also this PC's Tailscale address, so the phone can reach it - only when chosen
  3 Restart ComfyUI                  with the same phone access as before
  4 Restart Tailscale only           ComfyUI keeps running
  5 Restart ComfyUI and Tailscale
  6 Quit ComfyUI                     Tailscale stays as it is
  7 Quit ComfyUI and Tailscale
  8 Check for updates again          start_comfyui_find.py and start_comfyui_update.py beside this file
  9 Roll back the last update
 10 Sign in to Civitai / save keys     Google, Discord or e-mail, or an API key; the updates and Add model download with it
  0 Quit everything and close the window (the .bat closes the window after a normal end)

Quitting always means every ComfyUI app, tool and server of this install, whoever started it - this window, another
window, the kobold launcher or a script (user, 2026-11-19: "close ANY relenvent comfui app, tool, or server"):
every ComfyUI of this install on any port (the update's test copy too), whatever listens on ComfyUI's port or the test
copy's port, and the update's hidden test browser. When the kobold launcher brings ComfyUI back, the window offers to
close the launcher too. The update uses the same quitting when it needs ComfyUI stopped (close_all).

"Its servers" = Tailscale (user, 2026-11-04), the separate app that lets the iPhone reach ComfyUI. It is switched with
its own command tool: "tailscale down" disconnects it, "tailscale up" with no settings connects it again with the
settings it already has (tested 2026-11-04: settings unchanged, no admin rights needed). Disconnecting it cuts every
Tailscale link to this PC, not only ComfyUI's.

Missing parts are checked at every start by start_comfyui_setup.py beside this file (user, 2026-11-05), then updates.
ComfyUI's output goes to REPO_comfyUI\\logs\\comfyui_<date>_<hhmmss>_start_bat.log, as the launcher does.
When the launcher's ComfyUI settings change, change COMFY_ARGV here to match - except --cache-none, which the
user had removed from this start file on 2026-11-20 (the launcher adds it only with its GPU auto-swap on).
"""
import json
import os
import signal
import socket
import subprocess
import sys
import time
import urllib.request

import start_comfyui_keys as keys

DATA = os.path.dirname(os.path.abspath(__file__))        # found from where these start files sit, on any PC
CABINET = os.path.join(os.path.dirname(DATA), "app_cabinet")   # app_cabinet sits beside this folder
APP = os.path.join(CABINET, "comfyui")
PORT = int(os.environ.get("FREEDOM_COMFY_TEST_PORT") or 8188)   # the variable is only for Claude's tests
TAILSCALE_EXE = os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), "Tailscale", "tailscale.exe")
URL = f"http://127.0.0.1:{PORT}"
TEST_PORT = 8199                         # the update's test copy of ComfyUI
LAUNCHER = ("kobold", "launcher.py")     # the kobold launcher's command line; it restarts a stopped ComfyUI
START_TIMEOUT = 180                      # launcher.py: start_timeout=180 for ComfyUI

COMFY_ARGV = [
    os.path.join(APP, "venv", "Scripts", "python.exe"), "main.py",
    "--port", str(PORT), "--disable-auto-launch",
    "--base-directory", DATA,
    "--extra-model-paths-config", os.path.join(DATA, "extra_model_paths.yaml"),
    "--disable-pinned-memory",
    "--enable-compress-response-body",
    # No --cache-none (user, 2026-11-20: "permanently remove --cache-none from startup"): it was there for the
    # launcher's GPU auto-swap; without it ComfyUI keeps loaded models between jobs instead of reloading them each time.
]


def port_answers():
    try:
        with socket.create_connection(("127.0.0.1", PORT), timeout=2):
            return True
    except OSError:
        return False


def healthy():
    try:
        with urllib.request.urlopen(URL + "/system_stats", timeout=3) as r:
            return r.status == 200
    except Exception:
        return False


def tailscale_ip():
    """This PC's own Tailscale address, asked from Tailscale itself; "" when it has none."""
    try:
        r = subprocess.run([TAILSCALE_EXE, "ip", "-4"], capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.TimeoutExpired):
        return ""
    words = r.stdout.split()
    return words[0] if r.returncode == 0 and words else ""


def tailscale_up():
    """True when this PC has its Tailscale address right now."""
    ip = tailscale_ip()
    try:
        out = subprocess.run(["ipconfig"], capture_output=True, text=True, errors="replace").stdout
    except OSError:
        return False
    return bool(ip) and ip in out


def tailscale_state():
    """Tailscale's own word for its state ("Running", "Stopped", ...), or "" when it cannot be asked."""
    try:
        r = subprocess.run([TAILSCALE_EXE, "status", "--json"], capture_output=True, text=True, timeout=20)
        return json.loads(r.stdout).get("BackendState", "")
    except Exception:
        return ""


def tailscale_connect():
    if not os.path.exists(TAILSCALE_EXE):
        print("  Tailscale is not installed, so the phone has no way in. The check at the start of this window offers it.")
        return False
    if tailscale_state() == "Running" and tailscale_up():
        print("  Tailscale: already connected")
        return True
    print("  Tailscale: connecting ...", end="", flush=True)
    subprocess.run([TAILSCALE_EXE, "up"], capture_output=True, text=True, timeout=60)
    for _ in range(30):
        if tailscale_state() == "Running" and tailscale_up():
            print(" connected")
            return True
        time.sleep(1)
    print(" NOT connected - open the Tailscale app from the tray to see why (a new PC must sign in there once)")
    return False


def tailscale_disconnect():
    if not os.path.exists(TAILSCALE_EXE):
        print("  Tailscale is not installed, so there is nothing to disconnect.")
        return
    print("  Tailscale: disconnecting ...", end="", flush=True)
    subprocess.run([TAILSCALE_EXE, "down"], capture_output=True, text=True, timeout=60)
    print(" disconnected (your phone has no way in until it is connected again)"
          if tailscale_state() != "Running" else " could NOT be disconnected")


def tailscale_restart():
    tailscale_disconnect()
    time.sleep(2)
    return tailscale_connect()


def start(phone_access):
    """Start ComfyUI from this window. Returns (process, log file, phone access), or None when it did not start."""
    if port_answers():
        print(f"\n  ComfyUI is already running on port {PORT}. Choose 3 to restart it, or 6 to quit it first.")
        return None
    if not os.path.isfile(os.path.join(APP, "main.py")):
        print(f"\n  ComfyUI is missing from {APP}, so it cannot start.")
        print("  Close this window and start it again, then say yes when it offers to download ComfyUI.")
        return None
    if phone_access and not tailscale_connect():
        print("\n  Tailscale did not connect, so this PC has no Tailscale address and the phone")
        print("  could not reach ComfyUI. Choose 1 for this PC only, or try 2 again.")
        return None

    argv = list(COMFY_ARGV)
    if phone_access:
        ip = tailscale_ip()
        argv += ["--listen", f"127.0.0.1,{ip}"]
        print("\n  >>> COMFYUI SERVER + PHONE ACCESS - reachable on this PC's Tailscale IP <<<")
    else:
        print("\n  >>> COMFYUI ONLY - this PC only, no server/phone access <<<")

    log_path = os.path.join(DATA, "logs", time.strftime("comfyui_%Y-%m-%d_%H%M%S_start_bat.log"))
    logf = open(log_path, "a", encoding="utf-8", errors="replace")
    print(f"  Log: {log_path}")
    print("  ComfyUI: starting ...", end="", flush=True)
    proc = subprocess.Popen(
        argv, cwd=APP, stdout=logf, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
        creationflags=subprocess.CREATE_NEW_PROCESS_GROUP,
        # COMFYUI_MOBILE_TELEMETRY=0: the phone add-on (3.3.6 and later) sends no telemetry; CivitAI look-ups stay
        # on its default (user, 2026-11-04, Q83 = 2). Keep the same in the kobold launcher (_make_comfyui_service).
        env={**os.environ, "PYTHONUNBUFFERED": "1", "COMFYUI_MOBILE_TELEMETRY": "0"},
    )
    deadline = time.time() + START_TIMEOUT
    while time.time() < deadline:
        if proc.poll() is not None:
            print(f" EXITED early (code {proc.returncode}) - see the log above")
            logf.close()
            return None
        if healthy():
            print(" running")
            print(f"\n  ComfyUI (this PC) : {URL}")
            if phone_access:
                print(f"  ComfyUI (phone)   : http://{ip}:{PORT}   (Comfy Portal app)")
                print(f"  Mobile browser    : http://{ip}:{PORT}/mobile")
            return proc, logf, phone_access
        print(".", end="", flush=True)
        time.sleep(3)
    print(f" did not answer within {START_TIMEOUT} seconds - see the log above. Stopping it.")
    stop(proc, logf)
    return None


def stop(proc, logf, grace=20):
    """Safely stop ComfyUI: a polite CTRL+BREAK first, then force (launcher.py Service.stop)."""
    if proc.poll() is not None:
        print(f"  ComfyUI: had already stopped (exit {proc.returncode})")
    else:
        print("  ComfyUI: stopping ...", end="", flush=True)
        try:
            proc.send_signal(signal.CTRL_BREAK_EVENT)
            proc.wait(timeout=grace)
            print(" stopped")
        except (OSError, ValueError, subprocess.TimeoutExpired):
            print(" force ...", end="", flush=True)
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(proc.pid)], capture_output=True)
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                pass
            print(" stopped" if proc.poll() is not None else " could NOT be stopped")
    try:
        logf.close()
    except OSError:
        pass


def wait_port_free(grace=30):
    """After a stop, wait until port 8188 is really free before starting again (launcher.py restart_comfyui)."""
    deadline = time.time() + grace
    while time.time() < deadline:
        if not port_answers():
            return True
        time.sleep(1)
    return False


# --------------------------------------------------------------------------- #
# Reading what is installed; the update (menu 8) uses these. Records go to logs\update_checks\.
# --------------------------------------------------------------------------- #
CUSTOM_NODES = os.path.join(DATA, "custom_nodes")
CHECK_LOGS = os.path.join(DATA, "logs", "update_checks")


def git(*args, cwd):
    r = subprocess.run(["git", "-C", cwd, *args], capture_output=True, text=True, errors="replace")
    return r.returncode, r.stdout.rstrip(), r.stderr.strip()   # rstrip: keep the indent of listed lines


def addons_from_folders():
    """Way 1: read every entry in custom_nodes and where its files came from (its git download record)."""
    found = {}
    for name in sorted(os.listdir(CUSTOM_NODES), key=str.lower):
        path = os.path.join(CUSTOM_NODES, name)
        if name.startswith((".", "__")) or name.endswith(".disabled"):
            continue
        if not (os.path.isdir(path) or name.endswith(".py")):
            continue
        maker, url = "", ""
        if os.path.isdir(os.path.join(path, ".git")):
            _, url, _ = git("remote", "get-url", "origin", cwd=path)
            parts = url.rstrip("/").removesuffix(".git").split("/")
            maker = parts[-2] if len(parts) >= 2 else ""
        found[name] = {"maker": maker, "url": url}
    return found


def addons_from_comfyui_log():
    """Way 2: the list ComfyUI itself printed at its newest start ("Import times for custom nodes")."""
    logs = [os.path.join(DATA, "logs", f) for f in os.listdir(os.path.join(DATA, "logs"))
            if f.startswith("comfyui") and f.endswith(".log")]
    for log in sorted(logs, key=os.path.getmtime, reverse=True):
        with open(log, encoding="utf-8", errors="replace") as f:
            text = f.read()
        i = text.rfind("Import times for custom nodes:")
        if i < 0:
            continue
        loaded, failed = set(), set()
        for line in text[i:].splitlines()[1:]:
            if "seconds" not in line:
                break
            entry = os.path.basename(line.split("seconds", 1)[1].split(":", 1)[1].strip().split(" (")[0])
            (failed if "IMPORT FAILED" in line else loaded).add(entry)
        return log, loaded, failed
    return None, set(), set()



# --------------------------------------------------------------------------- #
# What runs, and quitting it - used by the menu and by the update (start_comfyui_update.py)
# --------------------------------------------------------------------------- #
def all_processes():
    """Every process on this PC: {process id: {ppid, name, cmd, exe}}. One question to Windows."""
    ps = ("Get-CimInstance Win32_Process | Select-Object ProcessId,ParentProcessId,Name,CommandLine,ExecutablePath | "
          "ConvertTo-Json -Compress")
    r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True, errors="replace",
                       timeout=90)
    rows = json.loads(r.stdout or "[]")
    rows = [rows] if isinstance(rows, dict) else rows
    return {x["ProcessId"]: {"ppid": x.get("ParentProcessId"), "name": x.get("Name") or "",
                             "cmd": x.get("CommandLine") or "", "exe": x.get("ExecutablePath") or ""} for x in rows}


def port_owners(ports):
    """{port: process id} for each of these ports that something listens on."""
    out = {}
    try:
        r = subprocess.run(["netstat", "-ano", "-p", "TCP"], capture_output=True, text=True, errors="replace", timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return out
    for line in r.stdout.splitlines():
        parts = line.split()
        if len(parts) >= 5 and parts[3] == "LISTENING":
            port = parts[1].rsplit(":", 1)[-1]
            if port.isdigit() and int(port) in ports:
                out[int(port)] = int(parts[4])
    return out


def related_processes():
    """Every ComfyUI app, tool and server of this install that runs now, whoever started it:
    [(process id, what it is, its command line)]. Only the top process of each, because stopping it takes its children
    too (a Python folder's python.exe starts a second python.exe). Asked from Windows, because after a window closes
    nothing else remembers them. This window itself is never in the list."""
    procs = all_processes()
    me, pid = set(), os.getpid()
    while pid in procs and pid not in me:          # this Python and its parents (the .bat, the console)
        me.add(pid)
        pid = procs[pid]["ppid"]
    found = {}
    for pid, x in procs.items():
        cmd = x["cmd"].lower()
        if "main.py" in cmd and CABINET.lower() in cmd and "comfyui" in cmd:
            port = cmd.split("--port", 1)[1].split()[0] if "--port" in cmd else "?"
            found[pid] = f"ComfyUI on port {port}"
        elif "ms-playwright" in x["exe"].lower():
            found[pid] = "the update's hidden test browser"
    for port, pid in port_owners({PORT, TEST_PORT}).items():
        if pid not in found and pid in procs:
            found[pid] = f"{procs[pid]['name']} (it uses port {port})"
    return sorted((p, what, procs[p]["cmd"]) for p, what in found.items()
                  if procs[p]["ppid"] not in found and p not in me)


def stop_process(pid):
    """Force is the only way: a process started in another window cannot be sent the polite CTRL+BREAK."""
    subprocess.run(["taskkill", "/T", "/F", "/PID", str(pid)], capture_output=True)
    for _ in range(20):
        r = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True, errors="replace")
        if str(pid) not in r.stdout:
            return True
        time.sleep(1)
    return False


def launcher_behind_port():
    """The kobold launcher's process id when it started what answers on ComfyUI's port, else None."""
    procs = all_processes()
    pid, seen = port_owners({PORT}).get(PORT), set()
    while pid in procs and pid not in seen:
        seen.add(pid)
        cmd = procs[pid]["cmd"].lower()
        if all(word in cmd for word in LAUNCHER):
            return pid
        pid = procs[pid]["ppid"]
    return None


def close_all(own=None, tailscale=False, say=print):
    """Quit every ComfyUI app, tool and server of this install: this window's own ComfyUI politely (own = what start()
    returned), every other one by force. With tailscale=True Tailscale is disconnected too. If the kobold launcher brings
    ComfyUI back, the person is offered to close the launcher here as well. True when ComfyUI's port is free at the end."""
    if own is not None:
        stop(own[0], own[1])
    targets = related_processes()
    if not targets and own is None:
        say("  ComfyUI: none is running")
    for pid, what, _ in targets:
        say(f"  {what} (process {pid}): " + ("stopped" if stop_process(pid) else "could NOT be stopped"))
    if tailscale:
        if tailscale_state() == "Running":
            tailscale_disconnect()           # this is both the server and the phone's way in
        else:
            say("  Tailscale: already disconnected, so the phone has no way in")
    if wait_port_free(15):
        time.sleep(5)                        # the kobold launcher restarts a stopped ComfyUI within a few seconds
        if not port_answers():
            return True
    lp = launcher_behind_port()
    if lp is None:
        say(f"  Something that is not part of this install still answers on port {PORT}.")
        return False
    say(f"  ComfyUI came back: the kobold launcher (process {lp}) restarts it when it stops.")
    say("  Closing the launcher also closes everything it started (KoboldCpp, SillyTavern, the voices).")
    if choose(["Close the kobold launcher too", "Leave it running"], say) != 1:
        say("  The kobold launcher was left running, and so is its ComfyUI.")
        return False
    say(f"  Kobold launcher (process {lp}): " + ("stopped" if stop_process(lp) else "could NOT be stopped"))
    return close_all(None, False, say)


def choose(options, say=print):
    """Every question in the start files is answered with a number, never a letter (user, 2026-11-19). Shows the
    options as 1, 2, ... and returns the number picked. A closed window counts as the last option, which is always the
    safe one (cancel, or leave it as it is)."""
    for i, text in enumerate(options, 1):
        say(f"    {i}. {text}")
    while True:
        try:
            ans = input(f"  Choose [1-{len(options)}]: ").strip()
        except (EOFError, KeyboardInterrupt):
            return len(options)
        if ans.isdigit() and 1 <= int(ans) <= len(options):
            return int(ans)
        say(f"  Type a number from 1 to {len(options)}.")


def open_for_user(path):
    """Show a log in the PC's own text viewer. No Claude Code or anything else is needed for this."""
    try:
        os.startfile(path)
    except OSError as e:
        print(f"  Please open this file yourself: {path} ({e})")


def crash_report(where):
    """Any error in the code of this start file: said on screen, written to a log, and that log is opened."""
    import traceback
    os.makedirs(CHECK_LOGS, exist_ok=True)
    path = os.path.join(CHECK_LOGS, time.strftime("%Y-%m-%d_%H%M%S_start_file_error.txt"))
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"The start file hit an error during {where}. Nothing fixes this by itself.\n\n" + traceback.format_exc())
    print(f"\n  The start file hit an error during {where}.")
    print(f"  The log opens now for you to read: {path}")
    open_for_user(path)


def parts_ready(offer=True):
    """The check for missing parts. True when every part an update needs is here."""
    try:
        import start_comfyui_setup as setup
        return setup.check_all(offer=offer)
    except Exception:
        crash_report("the check for missing parts")
        return False


def startup_check():
    """Missing parts, then updates, at every start of this file (user, 2026-11-05). When all is well the menu simply
    follows, and it follows whatever happens here. The .bat sets FREEDOM_PARTS_CHECKED when it has just asked."""
    if not parts_ready(offer=not os.environ.get("FREEDOM_PARTS_CHECKED")):
        print("\n  The update check was skipped, because a part it needs is missing.")
        return
    try:
        import start_comfyui_update as up
        up.update_flow(startup=True)
    except Exception:
        crash_report("the update check at start-up")


def main():
    try:
        startup_check()
        menu()
    except Exception:
        crash_report("the menu")


def menu():
    own = None                          # what start() returned for the ComfyUI this window started
    while True:
        others = [cmd for _, what, cmd in related_processes() if what.startswith("ComfyUI on port")]
        alive = own is not None and own[0].poll() is None
        running = alive or bool(others) or port_answers()
        phone = own[2] if alive else any("--listen" in cmd for cmd in others)
        ts = tailscale_state() == "Running"
        print("\n==================================================")
        print("  FREEDOM SYSTEM - COMFYUI")
        print("==================================================")
        now = ("running" + (", with server and phone access" if phone else ", this PC only")) if running else "not running"
        print(f"  Now:  ComfyUI is {now}.  Tailscale (the server for your phone) is "
              + ("connected." if ts else "not connected."))
        print("  Sign-in: Civitai " + keys.status("civitai")
              + "  Hugging Face " + keys.status("huggingface")
              + "  (choice 10)")
        if running:
            print(f"        ComfyUI (this PC): {URL}")
        print("--------------------------------------------------")
        print("  1. Start ComfyUI only (no server/phone access)")
        print("  2. Start ComfyUI, server and phone access")
        print("  3. Restart ComfyUI  (keeps the same phone access; Tailscale stays as it is)")
        print("  4. Restart Tailscale only  (ComfyUI keeps running)")
        print("  5. Restart ComfyUI and Tailscale")
        print("  6. Quit ComfyUI  (every ComfyUI app, tool and server of this install; Tailscale stays as it is)")
        print("  7. Quit ComfyUI and Tailscale")
        print("  8. Check for updates again  (this also happens each time this window starts; you get a ticked list")
        print("     to proceed or cancel; every update is tested first, and ones that cannot be fixed are skipped)")
        print("  9. Roll back the last update  (puts back the newest backup)")
        print(" 10. Sign in to Civitai (Google, Discord or e-mail) or save a key  (stays on this PC, never in a")
        print("     workflow; the update check and STEP 1c Add model use it to download models)")
        print("  0. Quit everything and CLOSE this window  (ComfyUI and all its tools, Tailscale, this window)")
        try:
            choice = input("Choose [0-10]: ").strip()
        except (EOFError, KeyboardInterrupt):
            choice = "0"
        if choice == "0":
            close_all(own, tailscale=True)
            print("  Everything is closed. This window closes now.")
            time.sleep(2)
            return
        if choice in ("1", "2"):
            own = start(phone_access=(choice == "2"))
        elif choice in ("3", "5"):
            if not running:
                print("\n  ComfyUI is not running, so there is nothing to restart. Choose 1 or 2 to start it.")
                continue
            close_all(own)
            if choice == "5":
                tailscale_restart()
            own = start(phone_access=phone)
        elif choice == "4":
            tailscale_restart()
        elif choice in ("6", "7"):
            close_all(own, tailscale=(choice == "7"))
            own = None
        elif choice in ("8", "9"):
            if not parts_ready():
                print("\n  That was skipped, because a part it needs is missing.")
                continue
            import start_comfyui_update as up
            try:
                up.update_flow() if choice == "8" else up.rollback_menu()
            except Exception:
                crash_report("the update" if choice == "8" else "the roll back")
        elif choice == "10":
            keys.menu()
        else:
            print("  Type a number from 0 to 10.")


if __name__ == "__main__":
    sys.exit(main())
