import json
import os

OUT = os.path.dirname(os.path.abspath(__file__))
OLD = os.path.join(OUT, "old", "scan_record.json")
NEW = os.path.join(os.path.dirname(OUT), "scan_record.json")

o = json.load(open(OLD, encoding="utf-8"))
n = json.load(open(NEW, encoding="utf-8"))


def items(r):
    out = {}
    for name, it in (r.get("items") or {}).items():
        out[name] = (it.get("state"), it.get("why", ""))
    return out


oi, ni = items(o), items(n)
print("== ITEMS ==")
print("old count %d, new count %d" % (len(oi), len(ni)))
for name in sorted(set(oi) | set(ni)):
    if name not in ni:
        print("DROPPED  %-28s old %s" % (name, oi[name][0]))
    elif name not in oi:
        print("NEW      %-28s new %s" % (name, ni[name][0]))
    elif oi[name] != ni[name]:
        print("CHANGED  %-28s old %s -> new %s" % (name, oi[name][0], ni[name][0]))
print("item fields that differ (whole field set):")
od = json.dumps(o.get("items"), sort_keys=True, default=str)
nd = json.dumps(n.get("items"), sort_keys=True, default=str)
print("  identical" if od == nd else "  the item blocks are NOT byte-identical")

print()
print("== ACCESSORIES ==")
def acc(r):
    return [(a.get("name"), a.get("state"), tuple(round(v, 1) for v in (a.get("place") or [])), a.get("how", ""),
             a.get("clause", "")) for a in (r.get("accessories") or [])]
oa, na = acc(o), acc(n)
for row_o, row_n in zip(oa, na):
    print("same " if row_o == row_n else "diff ", row_n)
if len(oa) != len(na):
    print("count differs: old %d new %d" % (len(oa), len(na)))

print()
print("== POSE ==")
op, np_ = o.get("pose") or {}, n.get("pose") or {}
for k in sorted(set(op) | set(np_)):
    if k in ("face_points", "head_box"):
        continue
    if k not in np_:
        print("DROPPED  %s" % k)
    elif k not in op:
        print("NEW      %s" % k)
    elif op[k] != np_[k]:
        print("CHANGED  %s: %r -> %r" % (k, op[k], np_[k]))

print()
print("== JOINTS (q rows that moved) ==")
for i, (a, b) in enumerate(zip(o["q"], n["q"])):
    if a != b:
        print("row %d: %s -> %s" % (i, [round(v, 1) for v in a], [round(v, 1) for v in b]))

print()
print("== STAGE LINES ==")
for r, tag in ((o, "old"), (n, "new")):
    print(tag, [(s["stage"], len(s["lines"])) for s in r.get("say", [])])
print("old lines that the new record no longer holds word for word:")
nl = json.dumps(n.get("say"), default=str)
for s in o.get("say", []):
    for line in s["lines"]:
        if line not in nl:
            print("  %s: %s" % (s["stage"], line))

print()
print("== TOP-LEVEL KEYS ==")
for k in sorted(set(o) | set(n)):
    if k in ("items", "pose", "q", "say", "accessories"):
        continue
    if k not in n:
        print("DROPPED  %s" % k)
    elif k not in o:
        print("NEW      %s" % k)
    elif o[k] != n[k]:
        print("CHANGED  %s" % k)
print("deleted list: old %d, new %d" % (len(o.get("deleted") or []), len(n.get("deleted") or [])))
