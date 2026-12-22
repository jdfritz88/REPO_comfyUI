"""Sign-in for the websites the updates and Add model download from, done in this window.

Two ways, both kept only on this PC (git ignores user\\*), never inside a workflow, and sent only to the website they
belong to:

  - a browser sign-in (Civitai only): this window shows a short code, opens Civitai's own page, and the person signs in
    there with Google, Discord or e-mail and approves. Civitai then hands back a short-lived access token and a 30-day
    refresh token; the access token is renewed by itself before it runs out, so this works for good. This is Civitai's
    own device login (auth.civitai.com, the public "civitai-cli" client, scope UserRead) - the same one its command-line
    tool uses.
  - a pasted API key (Civitai and Hugging Face): the Account settings page has "API Keys". STEP 1c Add model's key window
    writes the same key file, so a key typed there also works here, and the other way round.

The update's own downloader (start_comfyui_find.open_url) asks this file on every request and uses a saved key first,
else the Civitai login, so either one is used at once.

When a download is refused with 401 or 403 in the middle of an update, the update asks for the sign-in here and carries
on by itself (start_comfyui_update.install_lora).
"""
import getpass
import json
import os
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

DATA = os.path.dirname(os.path.abspath(__file__))
KEYS_FILE = os.path.join(DATA, "user", "freedom_site_keys.json")   # the same file as model_adder.KEYS_FILE
LOGIN_FILE = os.path.join(DATA, "user", "freedom_civitai_login.json")
UA = {"User-Agent": "freedom-update-check"}

SITES = {
    "civitai": {
        "name": "Civitai",
        "hosts": ("civitai.com", "civitai.red"),
        "login_page": "https://civitai.com/login",
        "key_page": "https://civitai.com/user/account",
        "check": "https://civitai.com/api/v1/me",
        "how": ["Open civitai.com and log in, in any browser.",
                "Go to your Account settings: civitai.com/user/account",
                "Scroll to \"API Keys\" and press \"Add API key\". Any name will do.",
                "Copy the key right away - Civitai shows it only once - and paste it here."],
    },
    "huggingface": {
        "name": "Hugging Face",
        "hosts": ("huggingface.co",),
        "key_page": "https://huggingface.co/settings/tokens",
        "check": "https://huggingface.co/api/whoami-v2",
        "how": ["Open huggingface.co and log in, in any browser.",
                "For a locked model, open the model's page and press \"Agree\" first.",
                "Go to Settings > Access Tokens (huggingface.co/settings/tokens) and press \"New token\".",
                "Pick the type \"Read\", copy the token, and paste it here."],
    },
}

# Civitai's device login. The fields are the ones its own command-line tool sends (civitai/cli, internal/appapi/oauth.go,
# read 2026-12-08); the auth host wants them as form data with an Origin header of the same host.
OAUTH = {
    "civitai": {
        "issuer": "https://auth.civitai.com",
        "device": "https://auth.civitai.com/api/auth/oauth/device",
        "device_token": "https://auth.civitai.com/api/auth/oauth/device-token",
        "token": "https://auth.civitai.com/api/auth/oauth/token",
        "userinfo": "https://auth.civitai.com/api/auth/oauth/userinfo",
        "client": "civitai-cli",
        "scope": "100663297",          # UserRead | AppBlocksSubmit | AppBlocksDevTunnel - the tool's own default
    },
}



def _ctx():
    try:
        import certifi                   # the Windows store fails Civitai ("certificate has expired", 2026-11-05)
        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        return ssl.create_default_context()


def site_of(url):
    """The website an address belongs to ("civitai" / "huggingface"), or None."""
    host = (urllib.parse.urlparse(url).hostname or "").lower()
    return next((k for k, s in SITES.items() if any(host == h or host.endswith("." + h) for h in s["hosts"])), None)


def _keys():
    try:
        with open(KEYS_FILE, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def saved(site):
    """The saved key of that website, or ""."""
    return _keys().get(site) or ""


def save(site, key):
    os.makedirs(os.path.dirname(KEYS_FILE), exist_ok=True)
    d = _keys()
    d[site] = key
    tmp = KEYS_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, indent=2)
    os.replace(tmp, KEYS_FILE)


def forget(site):
    d = _keys()
    if d.pop(site, None) is not None:
        tmp = KEYS_FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(d, f, indent=2)
        os.replace(tmp, KEYS_FILE)


def masked(key):
    return "not shown, ends " + key[-4:] if len(key) > 8 else "too short"


class _DropAuthOnLeave(urllib.request.HTTPRedirectHandler):
    """Drop the Authorization header once a redirect leaves the website (presigned storage refuses both at once:
    "Only one auth mechanism allowed"). The same rule start_comfyui_find uses for every request."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        new = super().redirect_request(req, fp, code, msg, headers, newurl)
        if new is not None and site_of(new.full_url) != site_of(req.full_url):
            for where in (new.headers, new.unredirected_hdrs):
                for name in ("Authorization", "authorization"):
                    where.pop(name, None)
        return new


_openers = {}


def _opener():
    if "o" not in _openers:
        _openers["o"] = urllib.request.build_opener(_DropAuthOnLeave, urllib.request.HTTPSHandler(context=_ctx()))
    return _openers["o"]


def check(site, key, test_url=""):
    """(True, who) when the website accepts the key, else (False, why). test_url: try that exact file instead of the
    website's own account page, so the test is the same request the download will make."""
    url = test_url or SITES[site]["check"]
    headers = dict(UA)
    headers["Authorization"] = "Bearer " + key
    if test_url:
        headers["Range"] = "bytes=0-2047"           # only the first 2 KB, so a model file is not fetched whole
    try:
        with _opener().open(urllib.request.Request(url, headers=headers), timeout=60) as r:
            body = r.read(8192)
    except urllib.error.HTTPError as e:
        if e.code == 401:
            return False, "the website says the key is wrong or was cancelled (HTTP 401)"
        if e.code == 403:
            return False, ("the website refuses this key for that page or file (HTTP 403) - the page's own "
                           "\"Agree\" button, a fresh key, or logging in on the website first may be needed")
        return False, f"the website answered HTTP {e.code}"
    except Exception as e:
        return False, f"the website could not be reached: {e}"
    if test_url:
        return True, ""
    try:
        d = json.loads(body)
    except Exception:
        return True, ""
    who = d.get("username") or (d.get("name") if isinstance(d.get("name"), str) else "")
    return True, (f"it belongs to {who}" if who else "")


def _read_key():
    """The typed key. Hidden while typing in a window; read plainly when the input comes from a pipe (tests)."""
    prompt = "  Paste the key and press Enter (Enter alone = skip): "
    if sys.stdin is not None and sys.stdin.isatty():
        return getpass.getpass(prompt)
    print(prompt, end="", flush=True)
    return input()


# --------------------------------------------------------------------------- #
# Civitai browser sign-in (its device login) and the token it leaves behind
# --------------------------------------------------------------------------- #
def _login():
    try:
        with open(LOGIN_FILE, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def _save_login(d):
    os.makedirs(os.path.dirname(LOGIN_FILE), exist_ok=True)
    tmp = LOGIN_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, indent=2)
    os.replace(tmp, LOGIN_FILE)


def login_saved():
    d = _login()
    return bool(d.get("access") or d.get("refresh"))


def sign_out(site="civitai"):
    if site == "civitai":
        try:
            os.remove(LOGIN_FILE)
        except OSError:
            pass


def _post(url, form, origin=""):
    """(status, body as dict). Never raises for an HTTP error - the body carries the OAuth error code."""
    data = urllib.parse.urlencode(form).encode()
    headers = dict(UA)
    headers["Content-Type"] = "application/x-www-form-urlencoded"
    headers["Accept"] = "application/json"
    if origin:
        headers["Origin"] = origin
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60, context=_ctx()) as r:
            return r.status, _json_or_empty(r.read())
    except urllib.error.HTTPError as e:
        return e.code, _json_or_empty(e.read())


def _json_or_empty(body):
    try:
        d = json.loads(body)
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def _token_from(body):
    """Store an OAuth answer (access + refresh). False when it carries no access token."""
    if not body.get("access_token"):
        return False
    d = _login()
    d["access"] = body["access_token"]
    if body.get("refresh_token"):
        d["refresh"] = body["refresh_token"]
    d["expires"] = time.time() + int(body.get("expires_in") or 3600) - 120
    d["who"] = d.get("who", "")
    _save_login(d)
    who = who_token(d["access"])
    if who:
        d["who"] = who
        _save_login(d)
    return True


def refresh_login(site="civitai"):
    """Renew the access token from the refresh token. False (and a refused login is dropped) when Civitai says no."""
    o = OAUTH.get(site)
    d = _login()
    if not o or not d.get("refresh"):
        return False
    status, body = _post(o["token"], {"grant_type": "refresh_token", "refresh_token": d["refresh"],
                                      "client_id": o["client"]}, o["issuer"])
    if status != 200 or not _token_from(body):
        if status in (400, 401):          # the refresh token is dead (cancelled, or 30 days old)
            sign_out(site)
        return False
    return True


_who_cache = {}


def who_token(token, site="civitai"):
    """The name behind an access token, or "". Cached for 5 minutes so the menu stays quick."""
    o = OAUTH.get(site)
    if not o or not token:
        return ""
    hit = _who_cache.get(site)
    if hit and hit[1] > time.time():
        return hit[0]
    try:
        req = urllib.request.Request(o["userinfo"], headers=dict(UA, Authorization="Bearer " + token))
        with urllib.request.urlopen(req, timeout=6, context=_ctx()) as r:
            who = _json_or_empty(r.read()).get("username") or ""
    except Exception:
        who = ""
    if who:
        _who_cache[site] = (who, time.time() + 300)
    return who


def oauth_token(site="civitai"):
    """A usable Civitai browser-login access token, renewed first when it is about to run out. "" when there is none."""
    if site not in OAUTH:
        return ""
    d = _login()
    if d.get("access") and float(d.get("expires") or 0) > time.time() + 30:
        return d["access"]
    if d.get("refresh") and refresh_login(site):
        return _login().get("access") or ""
    return ""


def authorization(url):
    """The Authorization header value for this address, or "": a saved key first, else the Civitai browser login."""
    site = site_of(url)
    if not site:
        return ""
    key = saved(site)
    if key:
        return "Bearer " + key
    token = oauth_token(site)
    return "Bearer " + token if token else ""


def status(site):
    """A short, plain sentence for the menu about how the sign-in for that website stands."""
    if site == "civitai" and login_saved():
        who = _login().get("who") or ""
        if not who:
            token = oauth_token(site)
            who = who_token(token) if token else ""
        return f"signed in as {who}." if who else "signed in."
    if saved(site):
        return "a key is saved."
    return "not signed in."


def browser_login(site="civitai", say=print):
    """Civitai's device login: shows a code, opens the page, waits for the approval, saves the tokens. True when signed in."""
    o = OAUTH.get(site)
    if not o:
        return False
    say("")
    say("  Civitai sign-in in the browser: Google, Discord or e-mail all work there.")
    status_code, body = _post(o["device"], {"client_id": o["client"], "scope": o["scope"]}, o["issuer"])
    if status_code != 200 or not body.get("device_code"):
        say(f"  Civitai did not start a sign-in (HTTP {status_code}"
            + (f": {body.get('error')} {body.get('error_description') or ''}".rstrip() if body else "") + ").")
        if body.get("error") == "invalid_scope":
            say("  A pasted API key still works - choice 2.")
        return False
    code = body.get("user_code") or ""
    url = body.get("verification_uri_complete") or body.get("verification_uri") or SITES[site]["login_page"]
    interval = max(int(body.get("interval") or 5), 2)
    deadline = time.time() + int(body.get("expires_in") or 900)
    say("")
    say("  A browser page opens now. Sign in there with Google, Discord or e-mail,")
    say(f"  and approve. The code is:  {code}")
    if url == body.get("verification_uri") and code:
        say(f"  The code has to be typed on that page: {url}")
    open_page(url)
    say("  Waiting for the approval ... (Ctrl+C stops, nothing is changed)")
    try:
        while time.time() < deadline:
            time.sleep(interval)
            status_code, answer = _post(o["device_token"], {
                "grant_type": "urn:ietf:params:oauth:grant-type:device_code",
                "device_code": body["device_code"], "client_id": o["client"]}, o["issuer"])
            if status_code == 200 and _token_from(answer):
                who = _login().get("who") or ""
                say(f"  Civitai: signed in{(' as ' + who) if who else ''}. The sign-in renews itself and stays on this PC.")
                return True
            err = answer.get("error") or ""
            if err == "slow_down":
                interval = min(interval + 5, 60)
            elif err in ("expired_token", "access_denied", "invalid_grant", "invalid_client", "unauthorized_client"):
                say(f"  Civitai did not finish the sign-in ({err}). Nothing was changed.")
                return False
    except KeyboardInterrupt:
        say("")
        say("  Stopped. Nothing was changed.")
        return False
    say("  The code ran out before it was approved. Nothing was changed; try again.")
    return False


def open_page(url):
    """Show a page in the PC's own browser. No error when the browser cannot be started."""
    try:
        os.startfile(url)
    except OSError:
        pass



def sign_in(site, test_url="", say=print):
    """Civitai: the browser sign-in first, a pasted key when that is refused or skipped. Hugging Face: only a key."""
    if site in OAUTH and browser_login(site, say=say):
        return True
    return ask(site, test_url=test_url, say=say)


def ask(site, test_url="", say=print):
    """Ask for a key until the website accepts it, then save it. True when a working key is saved; False when skipped."""
    info = SITES[site]
    say("")
    say(f"  {info['name']} needs a sign-in key for this.")
    for line in info["how"]:
        say("    - " + line)
    say(f"  The page is: {info['key_page']}")
    say("  The key is not echoed while you paste it, and it is saved only on this PC.")
    say("  (The page opens in the browser now.)")
    open_page(info["key_page"])
    while True:
        try:
            key = _read_key().strip()
        except (EOFError, KeyboardInterrupt):
            key = ""
        if key.lower().startswith("bearer "):
            key = key[7:].strip()
        if not key:
            say("  Nothing typed, nothing changed.")
            return False
        ok, why = check(site, key, test_url)
        if ok:
            save(site, key)
            say(f"  {info['name']}: the key works{(' (' + why + ')') if why else ''}. Saved in {KEYS_FILE}")
            return True
        say(f"  That key does not work: {why}")
        say("  Try again, or leave it empty to skip.")


def menu(say=print):
    """The sign-in screen behind choice 10 of the start menu."""
    while True:
        civ, hf = saved("civitai"), saved("huggingface")
        say("")
        say("  Signing in lets the update check and STEP 1c Add model download models from these websites.")
        say("  The sign-in stays on this PC only (user\\freedom_site_keys.json, user\\freedom_civitai_login.json)")
        say("  and is sent only to its own website.")
        say("  Civitai: " + status("civitai") + ("  (a key is saved too, ends " + civ[-4:] + ")" if civ else ""))
        say("  Hugging Face: " + status("huggingface") + ("  (ends " + hf[-4:] + ")" if hf else ""))
        say("    1. Sign in to Civitai in the browser  (Google, Discord or e-mail; the sign-in renews itself)")
        say("    2. Paste a Civitai API key instead")
        say("    3. Paste a Hugging Face access token")
        say("    4. Show the saved key of a website")
        say("    5. Remove a sign-in")
        say("    6. Back")
        try:
            ans = input("  Choose [1-6]: ").strip()
        except (EOFError, KeyboardInterrupt):
            return
        if ans == "1":
            browser_login("civitai", say=say)
        elif ans == "2":
            ask("civitai", say=say)
        elif ans == "3":
            ask("huggingface", say=say)
        elif ans == "4":
            for s in ("civitai", "huggingface"):
                if saved(s):
                    say(f"  {SITES[s]['name']}: {saved(s)}")
                else:
                    say(f"  {SITES[s]['name']}: no key saved")
        elif ans == "5":
            here = [s for s in ("civitai", "huggingface") if saved(s) or (s == "civitai" and login_saved())]
            if not here:
                say("  Nothing is signed in, so there is nothing to remove.")
                continue
            for i, s in enumerate(here, 1):
                say(f"    {i}. {SITES[s]['name']}" + ("  (sign-in and key)" if s == "civitai" and
                                                    (saved(s) and login_saved()) else ""))
            say(f"    {len(here) + 1}. Cancel")
            try:
                pick = input(f"  Choose [1-{len(here) + 1}]: ").strip()
            except (EOFError, KeyboardInterrupt):
                continue
            if pick.isdigit() and 1 <= int(pick) <= len(here):
                s = here[int(pick) - 1]
                forget(s)
                if s == "civitai":
                    sign_out(s)
                say(f"  {SITES[s]['name']}: removed.")
        elif ans == "6" or ans == "":
            return
        else:
            say("  Type a number from 1 to 6.")
