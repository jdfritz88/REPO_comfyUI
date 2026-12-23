"""The record rule, as code: every step from 2d on carries everything the step before it handed on - its answer
lines word for word and its picture markings - and only then adds its own. 2b starts the chain.

Lines live on the record (scan_record.json) as one block per step: {"stage", "lines", "marks"}. A step's lines are
the step before it's lines, unchanged, followed by its own lines, each starting with its own letter. Its marks are
the step before it's marks, unchanged, followed by its own. Marks are kept in the starting picture's own pixels, so
any card can draw them at its own zoom.

The step list lives in ONE place: steps.md, the list the books match. It is read from there, never kept here, so a
step can exist only when steps.md lists it. A stage that is not on the list cannot take or write a block, and no
stage runs while a step program for a letter the list does not hold sits in this folder.
"""
import json
import os
import re

from PIL import ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
REC = os.path.join(HERE, "scan_record.json")
STEPS_MD = os.path.join(HERE, "steps.md")


def listed_steps(path=STEPS_MD):
    """Every stage-2 letter steps.md lists, in its order: the lines that start '2x. '."""
    return tuple(re.findall(r"^(2[a-z])\. ", open(path, encoding="utf-8").read(), re.M))


def listed_all(path=STEPS_MD):
    """Every step steps.md lists, in its order: its numbered lines ('3. ') and its bold bullets ('- **3b - ...')."""
    steps = []
    for line in open(path, encoding="utf-8").read().splitlines():
        m = re.match(r"^(\d+[a-z]?)\. ", line) or re.match(r"^\s*- \*\*(\d+[a-z]) - ", line)
        if m:
            steps.append(m.group(1))
    return steps


def chain(path=STEPS_MD, folder=HERE):
    """The carrying chain: the list from 2b forward, for as long as every step of it has its program in this folder.
    The first listed step without a program ends the chain, so a listed step that is not built yet is not a gap."""
    steps = listed_all(path)
    rest = steps[steps.index("2b"):]
    out = []
    for i, s in enumerate(rest):
        if os.path.isfile(os.path.join(folder, "step0%s.py" % s)):
            out.append(s)
            continue
        if re.match(r"\d+", s).group(0) in out:      # a part with no program of its own, its stage's program carries it
            continue
        ahead = rest[i + 1:]
        if re.fullmatch(r"\d+", s) and ahead and ahead[0].startswith(s):
            continue                                  # a stage line with no program, while its parts carry it
        break
    return tuple(out)


LISTED = listed_steps()
ORDER = chain()      # 2b on, the first step that writes a block, up to the last step built


def stray_programs(folder=HERE):
    """Step programs in this folder whose letter steps.md does not list (step02x.py, the program name of step 2x)."""
    found = []
    for name in sorted(os.listdir(folder)):
        m = re.fullmatch(r"step0(2[a-z])\.py", name)
        if m and m.group(1) not in LISTED:
            found.append(name)
    return found


def check(stage):
    """Stop by name when the stage, or any step program here, is not on the step list."""
    if stage not in ORDER:
        raise SystemExit("STOP: %s is not a step - steps.md lists %s. A step is added to steps.md (and the books) "
                         "first, with the user's permission, and only then given a program." % (stage, ", ".join(ORDER)))
    stray = stray_programs()
    if stray:
        raise SystemExit("STOP: %s cannot run - %s %s no step on the list in steps.md (%s). Nothing was written."
                         % (stage, ", ".join(stray), "is" if len(stray) == 1 else "are", ", ".join(ORDER)))


def load(path=REC):
    try:
        return json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def block(rec, stage):
    for b in rec.get("say", []):
        if b.get("stage") == stage:
            return b
    return None


def before(stage):
    i = ORDER.index(stage)
    return ORDER[i - 1] if i else None


def earlier(stage, path=REC):
    """The lines and marks the step before this one handed on. A missing earlier step stops the run by name."""
    check(stage)
    prev = before(stage)
    if prev is None:
        return [], []
    b = block(load(path), prev)
    if b is None or not b.get("lines"):
        raise SystemExit("STOP: %s cannot run - %s has written nothing to the record. Run %s first."
                         % (stage, prev, prev))
    return list(b["lines"]), list(b.get("marks") or [])


def write(stage, own_lines, own_marks, path=REC):
    """Write this step's block: everything handed on, word for word, then its own lines and marks."""
    lines, marks = earlier(stage, path)
    lines = lines + ["%s %s" % (stage, l) for l in own_lines]
    marks = marks + list(own_marks)
    rec = load(path)
    say = rec.get("say", [])
    new = {"stage": stage, "lines": lines, "marks": marks}
    for i, b in enumerate(say):
        if b.get("stage") == stage:
            say[i] = new                       # one block per step: a re-run replaces its own, never doubles it
            break
    else:
        say.append(new)
    rec["say"] = say
    json.dump(rec, open(path, "w", encoding="utf-8"), default=str)
    return lines, marks


def _c(v):
    return tuple(v) if isinstance(v, list) else v


def draw_marks(draw, marks, z, dx=0, dy=0):
    """Draw marks (kept in the starting picture's pixels) onto a picture shown at zoom z, offset by dx, dy."""
    for m in marks:
        k = m["kind"]
        if k in ("ellipse", "rectangle"):
            x0, y0, x1, y1 = m["box"]
            box = [x0 * z + dx, y0 * z + dy, x1 * z + dx, y1 * z + dy]
            getattr(draw, k)(box, outline=_c(m.get("outline")), fill=_c(m.get("fill")), width=m.get("width", 1))
        elif k == "line":
            pts = [(px * z + dx, py * z + dy) for px, py in m["points"]]
            draw.line(pts, fill=_c(m.get("fill")), width=m.get("width", 1))
        elif k == "text":
            font = ImageFont.truetype(m.get("font") or "arial.ttf", m.get("size") or 14)
            draw.text((m["at"][0] * z + dx, m["at"][1] * z + dy), m["text"], fill=_c(m.get("fill")), font=font)


def _pts(xy):
    """PIL accepts [x0, y0, x1, y1] or [(x0, y0), (x1, y1), ...]; give a flat list of (x, y) pairs."""
    flat = []
    for v in xy:
        if isinstance(v, (list, tuple)):
            flat.extend(v)
        else:
            flat.append(v)
    return [(float(flat[i]), float(flat[i + 1])) for i in range(0, len(flat) - 1, 2)]


class Recorder:
    """Stands in for ImageDraw.Draw on a picture shown at zoom z. On creation it draws every mark the earlier steps
    handed on; after that every shape this step draws is drawn and also kept, in the starting picture's pixels."""

    def __init__(self, draw, z, stage, carried_marks=None, dx=0, dy=0, marks=None):
        check(stage)
        self._d, self._z, self._dx, self._dy, self.stage = draw, float(z), dx, dy, stage
        self.marks = marks if marks is not None else []
        if carried_marks:
            draw_marks(draw, carried_marks, z, dx, dy)

    def _src(self, x, y):
        return [(x - self._dx) / self._z, (y - self._dy) / self._z]

    def ellipse(self, xy, fill=None, outline=None, width=1):
        self._d.ellipse(xy, fill=fill, outline=outline, width=width)
        (x0, y0), (x1, y1) = _pts(xy)[:2]
        self.marks.append({"stage": self.stage, "kind": "ellipse",
                           "box": self._src(x0, y0) + self._src(x1, y1),
                           "outline": outline, "fill": fill, "width": width})

    def rectangle(self, xy, fill=None, outline=None, width=1):
        self._d.rectangle(xy, fill=fill, outline=outline, width=width)
        (x0, y0), (x1, y1) = _pts(xy)[:2]
        self.marks.append({"stage": self.stage, "kind": "rectangle",
                           "box": self._src(x0, y0) + self._src(x1, y1),
                           "outline": outline, "fill": fill, "width": width})

    def line(self, xy, fill=None, width=0, joint=None):
        self._d.line(xy, fill=fill, width=width)
        self.marks.append({"stage": self.stage, "kind": "line",
                           "points": [self._src(px, py) for px, py in _pts(xy)], "fill": fill, "width": width})

    def text(self, xy, text, fill=None, font=None, **kw):
        self._d.text(xy, text, fill=fill, font=font, **kw)
        self.marks.append({"stage": self.stage, "kind": "text", "at": self._src(xy[0], xy[1]), "text": text,
                           "fill": fill, "font": getattr(font, "path", None), "size": getattr(font, "size", None)})

    def __getattr__(self, name):                 # textbbox, textlength and the rest are only measured, not kept
        return getattr(self._d, name)


def wrap(draw, text, font, width):
    """Break text into lines that fit `width` pixels, word by word; a word wider than the width gets its own line."""
    out, cur = [], ""
    for word in str(text).split():
        trial = (cur + " " + word).strip()
        if not cur or draw.textlength(trial, font=font) <= width:
            cur = trial
        else:
            out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out or [""]


def print_carried(draw, x, y, lines, title_font, font, width, colour=(40, 60, 120), gap=18):
    """The CARRIED block on a card: every line handed on, word for word, wrapped inside the panel."""
    draw.text((x, y), "CARRIED - every line before this step, word for word", fill=(0, 0, 0), font=title_font)
    y += title_font.size + 8
    if not lines:
        draw.text((x, y), "- nothing: this is the first step", fill=colour, font=font)
        return y + gap + 8
    for ln in lines:
        for part in wrap(draw, ln, font, width):
            draw.text((x, y), part, fill=colour, font=font)
            y += gap
    return y + 8


def print_clauses(draw, x, y, clauses, title_font, font, width):
    """The CLAUSES block: head, shoulders, hips, feet, each built from its own answers, acknowledged as binding (B21)."""
    draw.text((x, y), "CLAUSES - acknowledged and binding, one per group of answers", fill=(0, 0, 0), font=title_font)
    y += title_font.size + 6
    draw.text((x, y), "head / shoulders / hips / feet: the words carry these and no step may contradict them",
              fill=(90, 60, 0), font=font)
    y += 20
    for cl in clauses:
        for part in wrap(draw, cl, font, width):
            draw.text((x, y), part, fill=(0, 90, 60), font=font)
            y += 18
    return y + 10


def print_skeleton_note(draw, x, y, bones, title_font, font, width):
    """The SKELETON block: says the skeleton above is 3b's own data, in 3b's places, and that this step never rescans
    her. B20's close makes 3c and 3d acknowledge it here and in their record lines."""
    draw.text((x, y), "SKELETON - 3b's own data, acknowledged", fill=(0, 0, 0), font=title_font)
    y += title_font.size + 6
    for part in wrap(draw, "%d bones, drawn above in 3b's own places and unchanged; this step does not rescan her"
                            % bones, font, width):
        draw.text((x, y), part, fill=(150, 40, 40), font=font)
        y += 18
    return y + 10


def print_noshows(draw, x, y, lines, title_font, font, width, gap=18):
    """The MUST NOT BE PAINTED block: every part tagged as not showing, with its tag and reason, wrapped in the
    panel. B20 makes 3b and 3c list the whole set here, no exceptions."""
    draw.text((x, y), "MUST NOT BE PAINTED - every no-show answer from 2b to 2k, no exceptions",
              fill=(0, 0, 0), font=title_font)
    y += title_font.size + 8
    draw.text((x, y), "%d parts, each with the step that tagged it" % len(lines), fill=(90, 60, 0), font=font)
    y += gap + 4
    for ln in lines:
        colour = (170, 0, 0) if " not seen" in ln or " hidden" in ln else (90, 60, 0)
        for part in wrap(draw, ln, font, width):
            draw.text((x, y), part, fill=colour, font=font)
            y += gap
    return y + 10


def print_dropped(draw, x, y, lines, title_font, font, width, gap=18):
    """The OFF THE MAP block: every part whose joints a drop answer took off the stick map, the joints it took, and the
    place that stands in for it - or, on 3c, the compensation sentence itself. No dropped part is drawn."""
    draw.text((x, y), "OFF THE MAP - every dropped joint, no dot and no bone", fill=(0, 0, 0), font=title_font)
    y += title_font.size + 8
    draw.text((x, y), "%d parts, each kept and carried from the step that dropped it" % len(lines), fill=(90, 60, 0),
              font=font)
    y += gap + 4
    for ln in lines:
        for part in wrap(draw, ln, font, width):
            draw.text((x, y), part, fill=(150, 40, 40), font=font)
            y += gap
    return y + 10


def item_lines(items, names):
    """A step's own item answers as lines: "name state - why", for the items the step owns."""
    out = []
    for n in names:
        info = (items or {}).get(n)
        if info:
            why = (info.get("why") or "").strip()
            out.append("%s %s" % (n, info.get("state", "not read")) + (" - " + why if why and why != "-" else ""))
    return out
