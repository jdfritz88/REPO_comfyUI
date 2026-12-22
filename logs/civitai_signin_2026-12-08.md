# Civitai sign-in for the start file — 2026-12-08

The user asked (2026-12-08, after the update run of 23:23): "I need to the ability to login into the civitai website
from the terminal or have my creditials permanently in place so that the comfy start can download models", then
"google login".

The update had found the LoRA `qwen_image_2.1\NSFW_Qwen_Lora_qwen_image_2.1` v1.0 -> v2.0 and could not install it:
"Civitai wants a sign-in key for this download (HTTP 401). Add model's key window in STEP 1c saves one." There was no
saved key (`user/freedom_site_keys.json` did not exist), so the update had nothing to sign in with.

## What was built

- **`start_comfyui_keys.py` (new).** The window's own sign-in:
  - **Browser sign-in (Civitai)** — Civitai's own device login. A short code is shown, Civitai's page opens, the person
    signs in there with Google, Discord or e-mail and approves. Civitai answers with a 1-hour access token and a 30-day
    refresh token; the access token is renewed by itself 2 minutes before it runs out, and the refresh token is saved
    rotated (Civitai rotates it on every refresh, so the 30 days start again - confirmed by test). Flow, fields,
    client (`civitai-cli`), scope (100663297) and the `/api/auth/oauth/device-token` poll endpoint were read from
    `civitai/cli` (`internal/appapi/oauth.go`, 2026-12-08). Tokens land in `user/freedom_civitai_login.json`.
  - **Pasted API key (Civitai and Hugging Face)** — the earlier plan; the key page is `/user/account` (Civitai) and
    `/settings/tokens` (Hugging Face). A key is tested against the website first; a wrong key is refused at once.
    `user/freedom_site_keys.json`, the same file STEP 1c Add model's key window writes.
- **Start menu, choice 10** (`start_comfyui.py`): sign in, paste a key, show a key, remove a sign-in. The menu's top
  block says how the sign-in stands ("signed in as <name>", "a key is saved", "not signed in").
- **The downloader** (`start_comfyui_find.site_key`) sends a saved key first, else the login's token, and only to the
  site it belongs to.
- **The update** (`start_comfyui_update.py`): a Civitai item with no sign-in asks for one before the LoRA downloads
  start; a 401/403 in the middle of a download signs in and finishes that download.

## The redirect problem found by testing

The first real download answered **HTTP 400** from the storage host: `Only one auth mechanism allowed; only the
X-Amz-Algorithm query parameter, Signature...`. Civitai answers a download with a redirect to already-signed storage
(R2); urllib carries our own `Authorization` along to it, and both at once is refused. `start_comfyui_find` and
`start_comfyui_keys` now follow redirects through a handler that drops the header as soon as the address leaves its
website (`_SafeRedirect` / `_DropAuthOnLeave`). Tested after the fix: HTTP 200, 79,744,352 bytes, fingerprint matched.

## Tested

- Signed in as jdfritz88 through the browser flow (the real one the user approved).
- Refresh: set the stored expiry to 0 → a new access token came back, the refresh token rotated, expiry 0.97 h.
- V2.0 of the LoRA downloaded through `install_lora` into a temp folder: accepted, fingerprint checked, LoRA header
  checked, old file kept because `Freedom_SDXL_v05.json` still names it.
- `keys.check` against the real file address: (True, "").
- Menu drawn; the sign-in line and choice 10 shown.

## Files

- new: `start_comfyui_keys.py`
- changed: `start_comfyui.py` (choice 10, sign-in line), `start_comfyui_find.py` (token as the fallback credential,
  redirect handler), `start_comfyui_update.py` (sign in on 401/403, sign-in before LoRA downloads), `CLAUDE.md`
- on the PC only (git ignores `user/*`): `user/freedom_civitai_login.json`
