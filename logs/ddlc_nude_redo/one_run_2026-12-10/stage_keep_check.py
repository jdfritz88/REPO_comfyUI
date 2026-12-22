import json
import os
import subprocess
import sys

OUT = os.path.dirname(os.path.abspath(__file__))
REC = os.path.join(OUT, "scan_record.json")
PY = sys.executable
MARK = "SENTINEL-"

sys.path.insert(0, OUT)
import carry  # noqa: E402  - the step list, read from steps.md

# every pair of neighbouring steps on the list: the earlier step's letter, then the next step's program
PAIRS = tuple((carry.ORDER[i], "step0%s.py" % carry.ORDER[i + 1]) for i in range(len(carry.ORDER) - 1))


def load():
    return json.load(open(REC, encoding="utf-8"))


def save(r):
    json.dump(r, open(REC, "w", encoding="utf-8"), default=str)


def stage_line(r, stage):
    for blk in r.get("say", []):
        if blk["stage"] == stage and blk["lines"]:
            return blk
    return None


results = []
for stage, script in PAIRS:
    nxt = carry.ORDER[carry.ORDER.index(stage) + 1]
    r = load()
    blk = stage_line(r, stage)
    if blk is None:
        results.append((stage, script, "NO LINE", "the stage wrote no line to mark"))
        continue
    before_stages = [b["stage"] for b in r.get("say", [])]
    blk["lines"][0] = MARK + blk["lines"][0]
    if blk.get("marks"):
        blk["marks"][0]["sentinel"] = MARK
    save(r)
    handed_lines, handed_marks = list(blk["lines"]), list(blk.get("marks") or [])

    run = subprocess.run([PY, os.path.join(OUT, script)], cwd=OUT, capture_output=True, text=True)

    r = load()
    got = stage_line(r, nxt) or {"lines": [], "marks": []}
    stages_after = [b["stage"] for b in r.get("say", [])]
    lost_stages = [s for s in before_stages if s not in stages_after]
    lines_ok = got["lines"][:len(handed_lines)] == handed_lines
    marks_ok = (got.get("marks") or [])[:len(handed_marks)] == handed_marks
    if run.returncode != 0:
        verdict, why = "FAIL", "%s stopped: %s" % (script, (run.stderr or run.stdout).strip().splitlines()[-1:])
    elif not lines_ok:
        verdict, why = "FAIL", "%s did not start with %s's %d lines word for word" % (nxt, stage, len(handed_lines))
    elif not marks_ok:
        verdict, why = "FAIL", "%s did not carry %s's %d picture marks" % (nxt, stage, len(handed_marks))
    elif lost_stages:
        verdict, why = "FAIL", "stage lines lost: " + ",".join(lost_stages)
    else:
        verdict, why = "PASS", "%s carried all %d lines and %d marks of %s, and every earlier stage was kept" % (
            nxt, len(handed_lines), len(handed_marks), stage)
    results.append((stage, script, verdict, why))

    # take this pair's markers out and run the step again, so its card and its line are clean for the next pair
    r = load()
    for b in r.get("say", []):
        b["lines"] = [l.replace(MARK, "") for l in b["lines"]]
        for m in b.get("marks") or []:
            m.pop("sentinel", None)
    save(r)
    subprocess.run([PY, os.path.join(OUT, script)], cwd=OUT, capture_output=True)

# strip the markers again
r = load()
for blk in r.get("say", []):
    blk["lines"] = [l.replace(MARK, "") for l in blk["lines"]]
    for m in blk.get("marks") or []:
        m.pop("sentinel", None)
save(r)

lines = ["stage kept check, %s" % __import__("datetime").datetime.now().isoformat(timespec="seconds")]
for stage, script, verdict, why in results:
    lines.append("%-3s before %-14s %s - %s" % (stage, script, verdict, why))
lines.append("pairs checked: %d of %d" % (len(results), len(PAIRS)))
lines.append("overall: %s" % ("PASS" if all(x[2] == "PASS" for x in results) else "FAIL"))
open(os.path.join(OUT, "stage_keep_check.txt"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
print("\n".join(lines))
