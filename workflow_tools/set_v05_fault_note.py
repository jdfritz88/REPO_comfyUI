"""Writes the words of the note "Picture faults" into box 12b of Freedom_SDXL_v05 (Fashion Nude Rulebook rules A7 and
E7: the note says what the save box does, and it is changed in the same step as the code).

The words are not typed here: they come from sansclothes.py fault_note(), which is built from the lists REPAIRS and
CHECKS beside the save box. Run it with ComfyUI's own Python after those lists change, while v05 is not open with
unsaved changes in a browser tab (a later Save in that tab would write the tab's older copy over this file). Back the
workflow file up first.

    python set_v05_fault_note.py          writes the words into the note
    python set_v05_fault_note.py check    only says whether the note in the file already has these words

Only the note's words change. The box keeps its place, size, title and colours, and every other byte of the file stays
as it is: the words are swapped inside the file's own text, and the result is read back and compared."""
import importlib.util
import json
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WF = os.path.join(REPO, "user", "default", "workflows", "Freedom_SDXL_v05.json")
_sp = importlib.util.spec_from_file_location("spring", os.path.join(REPO, "custom_nodes", "freedom_picture_conversion",
                                                                    "sansclothes.py"))
S = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(S)


def as_json(words):
    """The words the way the workflow file holds them."""
    return json.dumps(words, ensure_ascii=False)


with open(WF, encoding="utf-8", newline="") as f:
    raw = f.read()
w = json.loads(raw)
notes = [n for n in w["nodes"] if (n.get("properties") or {}).get("freedom_ddlc_role") == "fault_note"]
assert len(notes) == 1, "expected one box with the role fault_note, found %d" % len(notes)
note, words = notes[0], S.fault_note()
assert not any(ord(c) < 32 and c != "\n" for c in words), "a stray control character in the note's words"
label = "box %d (%s)" % (note["id"], note["title"].split("  -  ")[0])
shown, named = note["widgets_values"], note["widgets_values_named"]
assert len(shown) == 1 and list(named) == ["text"], "the note does not hold its words the way this script expects"
same = shown[0] == words and named["text"] == words
if sys.argv[1:] == ["check"]:
    print("the note in %s %s the words of fault_note()" % (label, "already has" if same else "does NOT have"))
    sys.exit(0 if same else 1)
if same:
    print("nothing to do: the note in %s already has the words of fault_note()" % label)
    sys.exit(0)
# the file holds the words twice: the list ComfyUI shows, and the copy by name that the build scripts keep beside it.
# The file is laid out with line breaks (a save in ComfyUI's page), so the gap after each key is whitespace of any kind.
new_raw = raw
for pattern, new_piece in (
        (r'"widgets_values":\s*\[\s*' + re.escape(as_json(shown[0])) + r'\s*\]',
         '"widgets_values":' + json.dumps([words], ensure_ascii=False)),
        (r'"widgets_values_named":\s*\{\s*"text":\s*' + re.escape(as_json(named["text"])) + r'\s*\}',
         '"widgets_values_named":{"text":' + as_json(words) + "}")):
    new_raw, n = re.subn(pattern, lambda m: new_piece, new_raw, flags=re.S)
    assert n == 1, "the note's old words were found %d times in the file" % n
note["widgets_values"], note["widgets_values_named"] = [words], {"text": words}
assert json.loads(new_raw) == w, "the changed file would not read back as the old file with the new words"
with open(WF, "w", encoding="utf-8", newline="") as f:
    f.write(new_raw)
with open(WF, encoding="utf-8", newline="") as f:
    assert f.read() == new_raw, "the file on disk is not what was written"
print("ok: the note in %s now has the words of fault_note() (%d letters, %d repairs, %d checks); %d boxes and %d wires "
      "as before" % (label, len(words), len(S.REPAIRS), len(S.CHECKS), len(w["nodes"]), len(w["links"])))
