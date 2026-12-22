import json
import os

OUT = os.path.dirname(os.path.abspath(__file__))
REC = os.path.join(OUT, "scan_record.json")
SKIP = ("state", "name")

r = json.load(open(REC, encoding="utf-8"))
items = list(r.get("items", {}).values()) + list(r.get("accessories") or [])
fields = sum(1 for it in items for k, v in it.items() if k not in SKIP and v)
stages = [s["stage"] for s in r.get("say", [])]
print("items on the record:", len(items))
print("fields those items carry:", fields)
print("stage lines in the record:", stages)
print("clips with a clause:", sum(1 for it in r.get("accessories") or [] if it.get("clause")))
print("clips with evidence:", sum(1 for it in r.get("accessories") or [] if it.get("how")))
print("2a finders present:", sorted((r.get("finders") or {}).keys()))
