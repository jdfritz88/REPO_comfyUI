R = r"F:\Apps\freedom_system\REPO_comfyUI\codex\Fashion_Nude_Rulebook.md"
s = open(R, "rb").read().decode("cp1252")
start = s.index("B20. **Every part tagged as not showing")
end = s.index("B21. **Her hair is captured once")
new = """B20. **Every part tagged as not showing is stated by stage 3 itself, with no exceptions, and its joints come off the
  map.** A body part for which stage 2 wrote `unseen`, `not seen` or `hidden` (and the crop, the posture and the accessory
  with the same tags) is listed by 3a, 3b and 3c in their own words, their own record lines and a MUST NOT BE PAINTED
  block on the card, each part with its tag and its reason, prefixed with the step that tagged it. The carried block
  (every earlier line kept word for word) is not enough on its own: a part that shows nowhere but in the carried lines
  counts as left out, and the step fails. 3a and 3b say each part as a sentence of what must stay hidden. 3c only
  acknowledges the set: it names the part, its tag and its reason and forces no spec line on it, and a spec sentence
  whose part is tagged says so in place instead of presenting the part as visible. 3b and 3c also acknowledge the
  skeleton: 3a keeps its bones as marks, each of 3b and 3c draws them in 3a's own places and says so - the count, that
  they are 3a's and unchanged, and that the step never rescans her - in its own words and its own record line. One copy
  of the list is built by `nodes.noshows()` and nothing else builds it (user, 2026-12-21).
  **A tagged part also comes off the stick map.** The stage that finds the part writes its drop as its own answer -
  `drop, <part>`, the state `dropped`, the joints it takes off the map kept as data on that answer, and the part's place
  in words (2b the far eye and the far ear, 2e the far arm) - and every later step carries it, so no step works a drop
  out again. 3a draws from the drop answers it received: a dropped joint keeps no dot and no bone is drawn to it, each
  drop being named in an OFF THE MAP block and its own record line. 3b gives every dropped part one compensation
  sentence - that part's place, then "nothing of it comes past her outline" - in its words, that block and its own
  record lines. 3c and 4a acknowledge the drops, and the map 4a hands the paint is drawn from the record with every
  dropped joint left off it, dot and bone. One copy is built by `nodes.drops()` and nothing else builds it (user,
  2026-12-22).

"""
s = s[:start] + new + s[end:]
open(R, "wb").write(s.encode("cp1252"))
print("ok B20 overwritten")

P = r"F:\Apps\freedom_system\REPO_comfyUI\codex\Claudes_Fashion_Nude_Playbook.md"
t = open(P, "rb").read().decode("cp1252")
m = t.index("**upto50e is upto50d")
head, block = t[:m], t[m:]
b = block

pairs = [
    ("the skeleton moves the face dots by it and stage 4 sends it like any other stage 2 answer, with no code of its own,",
     "the skeleton moves the face dots by it and stage 4 sends it like any other stage 2 answer, with no code of its own, "
     "and it drops the far eye and the far ear here as its own answers, joint numbers and place kept on the answer, so no "
     "later step works them out,"),
    ("2e both arms joint by joint,",
     "2e both arms joint by joint, dropping the far arm's joints there as its own answers, a place and its joints each,"),
    ("their own record lines and a MUST NOT BE PAINTED block on the card, no exceptions (B20);",
     "their own record lines and a MUST NOT BE PAINTED block on the card, no exceptions (B20), and it draws the map from "
     "the drop answers it received: a dropped joint keeps no dot, no bone is drawn to it, and every drop stands in an OFF "
     "THE MAP block and its own record line;"),
    ("stage 4 - 4a the first pass, the feet pass, the output's own scan and the checks,",
     "stage 4 - 4a the first pass, the feet pass, the output's own scan and the checks, handing the paint the map drawn "
     "from the record with every dropped joint left off,"),
]
for a, n in pairs:
    assert a in b, a[:50]
    b = b.replace(a, n, 1)

a5 = "her pose is written as four clauses only - head, shoulders, hips, feet - each built from the answers that own it,"
n5 = ("her pose is written as four clauses only - head, shoulders, hips, feet - each built from the answers that own it, "
      "and every dropped joint gets one compensation sentence of its own, its place from that drop's answer then nothing "
      "of it coming past her outline,")
assert a5 in b
b = b.replace(a5, n5, 1)

a6 = "3c acknowledges the set without forcing a spec line on a tagged part;"
n6 = "3c acknowledges the set and every drop without forcing a spec line on a tagged part;"
assert a6 in b
b = b.replace(a6, n6, 1)

open(P, "wb").write((head + b).encode("cp1252"))
print("ok upto50e overwritten in six places")
