p = "steps.md"
s = open(p, "rb").read().decode("utf-8")

a1 = "with no code of its own. **Whatever body finder 2a picked reads this result before it starts**"
n1 = ("with no code of its own. **It also drops the far eye and the far ear here**, as its own answers "
      "(`drop, far eye`, `drop, far ear`): the far side of her head is behind the turn, so each answer carries its "
      "place in words and the joint numbers it takes off the map (the far eye's dot and the two head corners on that "
      "side), and no later step works them out again. **Whatever body finder 2a picked reads this result before it "
      "starts**")
assert a1 in s
s = s.replace(a1, n1, 1)

a2 = ("   on the arm whose wrist it sits nearest, so a hand does not need a straight line to the shoulder and a hand "
      "far from\n   every wrist is dropped.\n")
n2 = a2 + ("   **It also drops the far arm's joints**, one answer per part - `drop, far shoulder`, `drop, far elbow`,\n"
           "   `drop, far wrist`, `drop, far hand` - each carrying its place in words and the joints it takes off the "
           "map\n   (or, for the hand, the note that a hand has no dot of its own). Only the parts that are not seen "
           "are\n   dropped, so a shown part keeps its dot even when the bone beyond it is gone.\n")
assert a2 in s
s = s.replace(a2, n2, 1)

a3 = ("The recorded places go in as they are - no push, no stretch, no hip clamp - and a joint marked as not showing "
      "comes off the map and keeps no dot.")
n3 = ("The recorded places go in as they are - no push, no stretch, no hip clamp. **It draws from the drop answers it "
      "received (2b and 2e) and never works a drop out again:** a dropped joint keeps no dot, and no bone is drawn to "
      "it; every dropped part stands in an OFF THE MAP block and an own record line, one per part, with its place and "
      "its joints.")
assert a3 in s
s = s.replace(a3, n3, 1)

a4 = ("Each dropped joint gets one compensation sentence, its place from an answer then nothing of it comes past her "
      "outline; a shoulder pair narrower than 0.6 of her hip width is a side view and opens the words edge-on.")
n4 = ("**Every dropped joint the record hands on gets a compensation sentence of its own** - the place from that "
      "drop's own answer, then \"nothing of it comes past her outline\" - said in the words, printed in an OFF THE MAP "
      "block and written as its own record line; a shoulder pair narrower than 0.6 of her hip width is a side view and "
      "opens the words edge-on.")
assert a4 in s
s = s.replace(a4, n4, 1)

a5 = "and forces no spec line on one; a spec whose part is tagged says so in place.**"
n5 = ("and forces no spec line on one; a spec whose part is tagged says so in place. It acknowledges every dropped "
      "joint too, each with its own line, and forces no spec on one.**")
assert a5 in s
s = s.replace(a5, n5, 1)

a6 = ("**The job is built from the record and her saved points only - no finder runs at 4a, her FROM picture is "
      "never scanned**")
n6 = ("**The job is built from the record and her saved points only - no finder runs at 4a, her FROM picture is never "
      "scanned - and the map it hands the paint is drawn from the record with every dropped joint left off it, dot and "
      "bone, its card naming each drop**")
assert a6 in s
s = s.replace(a6, n6, 1)

open(p, "wb").write(s.encode("utf-8"))
print("ok steps.md overwritten in six places")
