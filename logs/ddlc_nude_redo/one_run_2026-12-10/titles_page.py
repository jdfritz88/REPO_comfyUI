"""Every stage and every step of the run, with its title, on one page that keeps itself up to date.

The list is read from steps.md on every refresh, so a step added, relettered or retitled shows here without touching this
file. A program column and a card column say what exists on disk. Served at http://127.0.0.1:8193/.
"""
import datetime
import glob
import html
import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

RUN = os.path.dirname(os.path.abspath(__file__))
STEPS = os.path.join(RUN, "steps.md")
PORT = 8193
ORDER_CARDS = {"4b": ["step04b_first_pass.jpg"] + sorted(os.path.basename(p) for p in glob.glob(os.path.join(RUN, "keep_run*.png")))}


def parse():
    """[(stage, title, [(letter, title, program, card, changed)])] in file order."""
    stages, cur = [], None
    for line in open(STEPS, encoding="utf-8").read().splitlines():
        m = re.match(r"^(\d+)\. \*\*(.+?)\*\*", line)
        if m:
            title = re.sub(r"^\d+\s*-\s*", "", m.group(2)).strip()
            cur = {"stage": m.group(1), "title": title, "steps": []}
            stages.append(cur)
            continue
        m = re.match(r"^\s*-\s*\*\*(\d+[a-z]) - ([^:]+):\*\*", line)
        if not m:
            m = re.match(r"^(\d+[a-z])\. (.+)$", line)
        if m:
            letter = m.group(1)
            title = re.sub(r"[*_`]", "", m.group(2)).strip()            # drop markdown bold first
            title = re.sub(r"^\d+[a-z]\s*-\s*", "", title)               # then a repeated "2a - "
            title = re.split(r"\.\s", title)[0].rstrip(".").strip()      # keep the first sentence
            title = title[:1].upper() + title[1:]
            if cur is None or letter[:1] != cur["stage"]:
                cur = {"stage": letter[:1], "title": "the FROM" if letter.startswith("1") else "stage " + letter[:1],
                       "steps": []}
                stages.append(cur)
            prog = os.path.join(RUN, "step0%s.py" % letter)
            cards = ORDER_CARDS.get(letter) or [
                os.path.basename(p) for p in sorted(glob.glob(os.path.join(RUN, "step0%s_*" % letter)))
                if os.path.splitext(p)[1] in (".jpg", ".png")]
            cards.sort(key=lambda c: os.path.getmtime(os.path.join(RUN, c)) if os.path.isfile(os.path.join(RUN, c)) else 0,
                       reverse=True)                  # the newest card wins, so a leftover never stands in for the step
            card = cards[0] if cards else ""
            when = ""
            if card and os.path.isfile(os.path.join(RUN, card)):
                when = datetime.datetime.fromtimestamp(os.path.getmtime(os.path.join(RUN, card))).strftime("%Y-%m-%d %H:%M")
            cur["steps"].append({"letter": letter, "title": title, "program": os.path.isfile(prog),
                                 "card": card, "changed": when})
            continue
        if re.match(r"^\d+[a-z]?\.", line):
            continue
    return [s for s in stages if s["steps"]]


def body():
    rows = []
    for st in parse():
        rows.append("<tr class='st'><td>%s</td><td colspan='3'>%s</td></tr>"
                    % (html.escape(st["stage"]), html.escape(st["title"])))
        for s in st["steps"]:
            rows.append(
                "<tr><td class='l'>%s</td><td>%s</td><td class='%s'>%s</td><td>%s</td></tr>"
                % (html.escape(s["letter"]), html.escape(s["title"]),
                   "yes" if s["program"] else "no", "yes" if s["program"] else "no",
                   (html.escape(s["card"]) + ("<br><span class='t'>%s</span>" % html.escape(s["changed"])
                                             if s["changed"] else "")) if s["card"] else "-"))
    return {"count": sum(len(s["steps"]) for s in parse()),
            "html": "\n".join(rows),
            "at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}


PAGE = """<!doctype html><meta charset="utf-8"><title>upto50d stages and steps</title>
<style>
 body{font:14px/1.45 system-ui,sans-serif;margin:16px;background:#fff;color:#111}
 h1{font-size:18px;margin:0 0 4px} p.sub{margin:0 0 12px;color:#555}
 table{border-collapse:collapse;width:100%;table-layout:auto}
 td{border-bottom:1px solid #e6e6e6;padding:5px 8px;vertical-align:top}
 tr.st td{background:#eef1f4;font-weight:600}
 td.l{font-family:ui-monospace,Consolas,monospace;width:5em;color:#333}
 td.yes{width:5em;color:#0a6} td.no{width:5em;color:#a33}
 span.t{color:#777;font-size:12px}
</style>
<h1>upto50d — every stage and every step, in run order</h1>
<p class="sub"><span id="n">…</span> steps · refreshed <span id="at">…</span> · read from <code>steps.md</code> every 5
seconds, so an added, moved or retitled step appears here by itself · “program” yes/no and the card file with the time it
was last written come from the folder</p>
<table><thead><tr><td>step</td><td>title</td><td>program</td><td>card (last written)</td></tr></thead>
<tbody id="b"></tbody></table>
<script>
async function tick(){
  try{
    const d = await (await fetch("/rows", {cache:"no-store"})).json();
    document.getElementById("b").innerHTML = d.html;
    document.getElementById("n").textContent = d.count;
    document.getElementById("at").textContent = d.at;
  }catch(e){}
}
tick(); setInterval(tick, 5000);
</script>"""


class H(BaseHTTPRequestHandler):
    def _send(self, text, kind="text/html; charset=utf-8"):
        b = text.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        if self.path.startswith("/rows"):
            import json
            self._send(json.dumps(body()), "application/json; charset=utf-8")
        else:
            d = body()
            page = PAGE.replace('<span id="n">…</span>', str(d["count"])).replace('<span id="at">…</span>', d["at"])
            page = page.replace('<tbody id="b"></tbody>', '<tbody id="b">%s</tbody>' % d["html"])
            self._send(page)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    print("titles on http://127.0.0.1:%d/  (%d steps)" % (PORT, len(body()["html"].splitlines())))
    ThreadingHTTPServer(("0.0.0.0", PORT), H).serve_forever()          # the phone reaches it over Tailscale too
