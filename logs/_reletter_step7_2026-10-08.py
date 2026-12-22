# One-off: re-letter STEP 7's on-screen names after 7c Poses and Positions / 7d Other words were added (user,
# 2026-10-08, answer 1). Old -> new: 7c->7e, 7d->7f, 7e->7g, 7f->7h, 7g->7i. Only the listed user-visible strings
# change; internal storage keys ("7c".."7f" in the hints files and HINT_PARTS) stay as they are.
import re, os
R = r"F:\Apps\freedom_system\REPO_comfyUI\custom_nodes"
MAP = {"7c": "7e", "7d": "7f", "7e": "7g", "7f": "7h", "7g": "7i"}
def m(s):
    return re.sub(r"\b7[c-g]\b", lambda x: MAP[x.group(0)], s)

def fix(path, olds):
    p = os.path.join(R, path); s = open(p, encoding="utf-8").read()
    for o in olds:
        n = s.count(o)
        assert n >= 1, (path, o[:60])
        s = s.replace(o, m(o))
    open(p, "w", encoding="utf-8").write(s)
    print("ok", path, len(olds))

fix(r"freedom_checkpoint_prefix\model_adder.py", [
    '"""Put one preset on the STEP 7f shelf - never over one of the same name."""',
    '"7f don\'t-want preset: not written - the 7f shelf file could not be read"',
    '"7f don\'t-want preset: kept the existing %s (nothing overwritten)"',
    '"7f don\'t-want preset: wrote %s on the 7f shelf"',
    '"7c starting words: not written - the maker recommends no score words"'])
fix(r"freedom_checkpoint_prefix\web\checkpoint_picker.js", [
    'starting words and hints (7c, 7d, 7e)', '8b, 7c and the shelves follow it now.'])
fix(r"freedom_checkpoint_prefix\web\checkpoint_prefix.js", ['STEP 7c SUMMARY SIGNAL - page 1 of the prompt'])
fix(r"freedom_checkpoint_prefix\__init__.py", [
    'DESCRIPTION = ("STEP 7c Summary Signal.', '"[Freedom] STEP 7c Summary Signal: %s for %s"',
    '"[Freedom] STEP 7c Summary Signal: could not count (%s)"'])
# the hints log line shows the old internal key; show the new STEP letter instead
p = os.path.join(R, r"freedom_checkpoint_prefix\__init__.py"); s = open(p, encoding="utf-8").read()
a = 'log.info("[Freedom] STEP %s hints: saved for %s -> %s", part, ckpt, p)'
assert s.count(a) == 1
s = s.replace(a, 'log.info("[Freedom] STEP %s hints: saved for %s -> %s", HINT_SHOWN_AS.get(part, part), ckpt, p)')
a = 'HINT_PARTS = ("7c", "7d", "7e", "7f")   # 7f = Don\'t-want Prompt (2026-10-03)'
assert s.count(a) == 1
s = s.replace(a, a + '\n    # The keys are the old STEP letters; on screen these boxes are now 7e-7h (user, 2026-10-08: 7c / 7d added).\n'
              '    HINT_SHOWN_AS = {"7c": "7e", "7d": "7f", "7e": "7g", "7f": "7h"}')
open(p, "w", encoding="utf-8").write(s)
fix(r"freedom_portrait_control\__init__.py", ['"""STEP 7e: exactly the Portrait Master words the next Run would send (pm_preview.py)."""'])
fix(r"freedom_prompt_slots\nodes.py", [
    '"tooltip": "Page 1 text, wired from STEP 7c Summary Signal "', '"prompt in this order: STEP 7c Summary Signal, her trigger word, "',
    '"""STEP 7d - Scene Prompt: pose, action, scene, camera, light, style."""',
    'DESCRIPTION = "STEP 7d Scene Prompt - pose, action, scene, camera, light, style, with its own shelf."',
    '"""STEP 7e - Physical Description Prompt: body, face, hair, skin, clothing."""',
    'DESCRIPTION = "STEP 7e Physical Description Prompt - how she looks, with its own shelf."',
    '"""STEP 7f - Don\'t-want Prompt: what the picture must NOT have, with its own shelf',
    'DESCRIPTION = "STEP 7f Don\'t-want Prompt - what the picture must not have, with its own shelf."',
    '"""STEP 7g - FINAL COMBINED PROMPT: read-only, filled by the green buttons (was 7f)."""',
    '"tooltip": "From STEP 7c Summary Signal (only checked, not used)."}',
    '"tooltip": "From STEP 7e (only checked, not used)."}', '"tooltip": "From STEP 7d (only checked, not used)."}',
    '"tooltip": "From STEP 7f Don\'t-want Prompt (only checked, not used)."}',
    'DESCRIPTION = ("STEP 7g FINAL COMBINED PROMPT.', '"[Freedom] STEP 7g FINAL COMBINED PROMPT sent (%d characters)%s"'])
# the nationality-mix log line named the wrong step (it happens in the final prompt)
p = os.path.join(R, r"freedom_prompt_slots\nodes.py"); s = open(p, encoding="utf-8").read()
a = '"[Freedom] STEP 7d: Portrait Master\'s nationality mix written in plain words"'
assert s.count(a) == 1
s = s.replace(a, '"[Freedom] STEP 7i: Portrait Master\'s nationality mix written in plain words"'); open(p, "w", encoding="utf-8").write(s)
fix(r"freedom_prompt_slots\web\pm_display.js", ['the FINAL COMBINED PROMPT (7g) by themselves'])
fix(r"freedom_prompt_slots\web\prompt_slots.js", [
    'err: ok ? null : "7g did not take the new trigger words" };', 'err: err || (landed ? null : "7g did not take the new text") };',
    'return { text: `7g: PROBLEM - after ${last.what} at ${last.when}: ${last.err}.`, err: true };',
    "return { text: `7g: PROBLEM - 7g is still set for ${has} but STEP 2 is on ${want}; press 7e's button.`, err: true };",
    "return { text: \"7g: PROBLEM - 7g's Physical spot does not hold Portrait Master's words; press 7e's yellow button.\", err: true };",
    "return { text: `7g: PROBLEM - the trigger words in 7g ('${parts.trig || \"none\"}') are not the ones shown in 7c ('${live.trig || \"none\"}'); press 7c's green button.`, err: true };",
    "const pmNote = mode === \"random_face\" ? \" Portrait Master's words are in 7g's Physical spot.\" : \"\";",
    "return { text: (last ? `7g: updated by itself after ${last.what} at ${last.when}. Checked.`",
    ": `7g: matches STEP 2 (${want}). Checked.`) + pmNote, err: false };",
    "(from STEP 7f's green button)</div>", "(empty - press the green button on STEP 7f Don't-want Prompt)"])
