// web/watcher_popup.js
//
// The STEP 7e WATCHER's pop-up box (user, 2026-11-09, Q135 = 4, Q136 = 1): when a WATCHER check finds a problem, a
// box over the page shows the WATCHER's exact sentence plus an explanation written here in advance, in plain words
// and complete sentences: what happened, why it matters, what to do. It works on its own - no internet and no AI,
// because the person using the workflow may have neither.
//   - checkpoint_prefix.js (showWatcher) calls window.__freedomWatcherPopup.report(kind, problems, panelNodeId) every
//     time the WATCHER line is written. problems = every part that is a PROBLEM: [{ key, text }], key = starting
//     (the model's own words, 7e or 7h), auto (new-model words look-up), ks (9b), canvas (8b), lora, 7j, kw (7c/7d).
//   - A problem must last 3 seconds before it pops up, so a passing state while the workflow opens is not shown.
//     It pops up once; it pops up again only after it went away and came back, or after the page is loaded again.
//     Several problems share one box. A problem that is fixed while the box is open is marked "fixed now".
//   - Buttons: "Go to the box" (moves the canvas to the box the problem is in, and closes the pop-up) and "Close".
//   - It is a part of the page, not the browser's own pop-up (that would freeze the whole page until answered).
//   - A problem the list below does not know still pops up, with a general explanation and the exact sentence.
import { app } from "../../scripts/app.js";

const WAIT_MS = 3000;
const LOADERS = ["CheckpointLoaderSimple", "CheckpointLoader", "CheckpointLoaderNF4",
                 "ImageOnlyCheckpointLoader", "unCLIPCheckpointLoader"];
const RESTART = "restart ComfyUI: in the ComfyUI start window (start_comfyui), type c and press Enter. If you started "
  + "ComfyUI another way, close it and start it again";
const RELOAD = "save the workflow, then reload the page (press F5) and open the workflow again";

// ---- the boxes a problem can be in --------------------------------------------------------------------------------
const nodes = () => app.graph?._nodes || [];
const on = (n) => n && n.mode !== 4 && n.mode !== 2;
const firstOf = (cls) => nodes().find((n) => n.comfyClass === cls && on(n)) || nodes().find((n) => n.comfyClass === cls);
function makePicture() {
  return nodes().find((n) => n.comfyClass === "KSampler" && /Make the picture/i.test(String(n.title || "")) && on(n));
}
const TARGETS = {
  picker: () => nodes().find((n) => LOADERS.includes(n.comfyClass) && on(n)) || nodes().find((n) => LOADERS.includes(n.comfyClass)),
  panel: (id) => (id != null ? app.graph?.getNodeById(id) : null),
  start: () => firstOf("FreedomCheckpointStartingWords"),
  ks: makePicture,
  canvas: () => {
    const k = makePicture(), g = app.graph;
    const inp = (k?.inputs || []).find((i) => i.name === "latent_image");
    const link = inp?.link != null ? (g.links?.get?.(inp.link) || g.links?.[inp.link]) : null;
    const from = link ? g.getNodeById(link.origin_id) : null;
    return from && from.comfyClass === "EmptyLatentImage" ? from : firstOf("EmptyLatentImage");
  },
  lora: () => firstOf("FreedomLoraStack"),
  final: () => firstOf("FreedomFinalPrompt"),
  physical: () => firstOf("FreedomPhysicalPrompt"),
  kw: () => firstOf("FreedomKeywordsPoses") || firstOf("FreedomKeywordsOther"),
};

// ---- every box named in full (user, 2026-11-11, Q171 = 1, after "You cant just say 7f or 9b") ---------------------
// The WATCHER line and this pop-up name a box by its step letter AND its name, read from the box's own title, so the
// names follow the workflow: "STEP 9b  -  KSampler  -  Make the picture" -> "STEP 9b Make the picture". The checks
// themselves keep their short sentences (the explanations below are matched against those); only what is shown changes.
function nameOf(n) {
  const segs = String(n?.title || "").split(/\s+-\s+/).map((s) => s.trim()).filter(Boolean).slice(1);
  const own = new Set([n?.comfyClass, n?.type].filter(Boolean));          // skip the box's type name ("KSampler")
  return (segs.find((x) => !own.has(x)) || "").replace(/\s*\(.*$/, "").trim();   // without its "( ... )" part
}
function boxesByCode() {
  const map = new Map();
  for (const n of nodes()) {
    const m = String(n.title || "").match(/^(?:STEP\s+)?(\d{1,2}[a-z])\b/);
    if (!m || n.comfyClass === "MarkdownNote" || map.has(m[1])) continue;
    const name = nameOf(n);
    if (name) map.set(m[1], name);
  }
  return map;
}
const escRe = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
function fullNames(text) {
  let t = String(text ?? "");
  const map = boxesByCode();
  if (!map.size) return t;
  // "7c/7d" -> "7c and 7d"; "STEP 2" (a step with one box) -> "STEP 2a"
  t = t.replace(/\b(\d{1,2}[a-z])\/(\d{1,2}[a-z])\b/g, (all, a, b) => (map.has(a) && map.has(b) ? `${a} and ${b}` : all));
  const steps = new Map();
  for (const code of map.keys()) { const s = code.slice(0, -1); steps.set(s, steps.has(s) ? null : code); }
  t = t.replace(/\bSTEP\s+(\d{1,2})\b(?![a-z])/g, (all, s) => (steps.get(s) ? `STEP ${steps.get(s)}` : all));
  // every known code, with or without "STEP" in front, gets "STEP <code> <name>" (once - a name already there stays)
  t = t.replace(/(\bSTEP\s+)?\b(\d{1,2}[a-z])\b/g, (all, step, code, at, whole) => {
    const name = map.get(code);
    if (!name) return all;
    return whole.slice(at + all.length).startsWith(" " + name) ? `STEP ${code}` : `STEP ${code} ${name}`;
  });
  // "STEP 7k FINAL COMBINED PROMPT (the FINAL COMBINED PROMPT)" -> the bracket that only repeats the name goes
  for (const [code, name] of map)
    t = t.replace(new RegExp(`(STEP ${code} ${escRe(name)}) \\((?:the )?([^()]*)\\)`, "gi"),
      (all, head, inner) => (name.toLowerCase().startsWith(inner.trim().toLowerCase()) ? head : all));
  return t;
}
window.__freedomFullNames = fullNames;

// ---- the explanations, written in advance (no AI) -----------------------------------------------------------------
// key: which WATCHER part; test: matched against the WATCHER's own sentence; go: which box "Go to the box" shows.
const NOT_STARTED = (what, box) => ({
  title: `The part that handles ${what} did not start`,
  what: `A part of this add-on looks after ${what} in ${box}. That part did not start on this page.`,
  why: `${box} keeps whatever it has now, instead of what is saved for this model.`,
  todo: `First ${RELOAD}. If this message comes back, ${RESTART}.`,
});
const CATALOG = [
  { key: "*", test: /model picker/i, go: "picker",
    title: "The WATCHER cannot tell which art model you picked",
    what: "The WATCHER looks for the box where you pick the art model, STEP 1c. It found no such box that is switched on, "
      + "or it found more than one, so it does not know which model you are using.",
    why: "The model's own words (7e and 7i), its saved settings (9b), its picture size (8b) and its word lists (7c and "
      + "7d) are all chosen by the model. When the model is not known, none of them can be put in or checked.",
    todo: "Make sure the workflow has exactly one STEP 1c box for picking the art model, and that it is switched on (not "
      + "bypassed or muted). If you added a second model box, remove it or switch it off." },
  // 7e's three boxes (user, 2026-11-11, Q170): the WATCHER checks that the model has Summary Signal words, and that
  // they sit in the Summary Signal box (page 1, 75 places) and the Overflow Box, cut at a whole phrase.
  { key: "starting", test: /has no Summary Signal words saved/i, go: "panel",
    title: "This art model has no Summary Signal words",
    what: "Box 7e starts with the art model's own words, the words its makers recommend putting first, such as "
      + "\"masterpiece, best quality\". No such words are saved for the model you picked in STEP 1c, so the Summary "
      + "Signal box has none of them.",
    why: "The model sums up the first 75 places of the prompt and keeps that summary in mind for the whole picture. "
      + "The makers' words there usually help it make good pictures. Without them, pictures can come out worse.",
    todo: "Press EDIT on the Summary Signal box in 7e, type the model's words, and press SAVE. Or press Add "
      + "checkpoint/model in STEP 1c and pick this model's file: it looks up the makers' words and only adds what is "
      + "missing." },
  { key: "starting", test: /do not hold .* in order|not cut at 75 places|too long for the Overflow Box|could not count the Summary Signal/i, go: "panel",
    title: "The Summary Signal words are not in the right boxes",
    what: "Box 7e puts the model's own words, then the trigger words, in the Summary Signal box up to 75 places, and "
      + "the rest in the Overflow Box beneath it (75 more places). The WATCHER read both boxes and they do not match "
      + "that, or the words are longer than both boxes together, or it could not count them.",
    why: "The green button sends what the boxes are meant to hold. When the boxes show something else, you cannot "
      + "trust what you see, and words past both boxes land on page 3, where they count for less.",
    todo: `If the words are too long, press EDIT on the Overflow Box, shorten them and press SAVE. Otherwise pick `
      + `another model in STEP 1c, then pick this model again, so the boxes are filled again. If this message comes `
      + `back, ${RELOAD}.` },
  { key: "starting", test: /does not start with/i, go: "panel",
    title: "A Summary Signal box does not start with the model's own words",
    what: "Boxes 7e (Positive Summary Signal) and 7i (Negative Summary Signal) start with the art model's own words, the "
      + "words its makers recommend. After the model changed, this box did not start with those words.",
    why: "Those words help the model make good pictures. The words in 7e are things to put in the picture, and the words "
      + "in 7i are things to keep out. Without them, pictures can come out worse.",
    todo: `Pick another model in STEP 1c, then pick this model again, so the box is filled again. If this message comes `
      + `back, ${RELOAD}, and pick the model once more.` },
  { key: "starting", test: /still starts with the old model/i, go: "panel",
    title: "A Summary Signal box still has the old model's words",
    what: "You changed the art model, but this box still starts with the words of the model you used before.",
    why: "Those words were picked for the other model. They may not suit this one and can make the pictures worse.",
    todo: `Pick another model in STEP 1c, then pick this model again, so the box is filled again. If this message comes `
      + `back, ${RELOAD}, and pick the model once more.` },
  { key: "auto", test: /could not ask the server/i, go: "start",
    title: "The look-up of the new model's words got no answer",
    what: "When a model has no starting words or don't-want words saved yet, the WATCHER asks ComfyUI to look them up on "
      + "the pages of the model's makers. This time ComfyUI did not answer the question.",
    why: "Until the look-up works, boxes 7e and 7i have no words from the model's makers. You can still make pictures.",
    todo: "Check that ComfyUI is still running: its start window is open, and the page does not say \"Reconnecting\". "
      + "The look-up is tried again by itself when you open the workflow or change the model." },
  { key: "auto", test: /Words look-up for/i, go: "start",
    title: "The look-up of the new model's words failed",
    what: "The WATCHER asked ComfyUI to look up this model's starting words and don't-want words on the pages of its "
      + "makers, on Civitai and Hugging Face (websites where art models are shared). The look-up failed, for example "
      + "because the internet was down or a website was busy. A failed look-up is not the same as \"nothing found\".",
    why: "Nothing was saved, so boxes 7e and 7i have no words from the model's makers yet. You can still make pictures.",
    todo: "Check your internet connection. The look-up is tried again by itself when you open the workflow or change the "
      + "model." },
  { key: "ks", test: /presets code is not loaded/i, go: "ks", ...NOT_STARTED("each model's saved settings", "STEP 9b") },
  { key: "ks", test: /Make-the-picture box/i, go: "ks",
    title: "The WATCHER cannot find STEP 9b",
    what: "The WATCHER looks for the box whose title says \"Make the picture\" (STEP 9b), the box that makes the picture. "
      + "It found none that is switched on, or it found more than one.",
    why: "The model's saved settings cannot be put into the box that makes the picture, and they cannot be checked.",
    todo: "Make sure there is exactly one box whose title contains \"Make the picture\", and that it is switched on." },
  { key: "ks", test: /no preset saved for/i, go: "ks",
    title: "This model has no saved settings for STEP 9b",
    what: "Each model can have its own saved settings for STEP 9b, the box that makes the picture: the method, the "
      + "schedule, the number of steps and the CFG. This model has none saved yet, so STEP 9b kept the settings it "
      + "already had.",
    why: "Those settings were chosen for a different model. They may give this model blurry, noisy or strange pictures.",
    todo: "Press Add checkpoint/model in STEP 1c and pick this model's file. It looks up the maker's settings and saves "
      + "them. You can also set STEP 9b's dials yourself and press \"Save as\" in 9b's presets box, using the name "
      + "shown after \"This model's preset\"." },
  { key: "ks", test: /cannot read its dials/i, go: "ks",
    title: "The WATCHER cannot read STEP 9b's dials",
    what: "The WATCHER reads STEP 9b's steps, CFG, method and schedule to check that the model's saved settings were put "
      + "in. It could not read them.",
    why: "It cannot tell whether STEP 9b has the right settings for this model.",
    todo: `Check that STEP 9b's steps, cfg, sampler_name and scheduler are set in the box itself, and are not brought in `
      + `by a wire from another box. If they are set in the box, ${RELOAD}.` },
  { key: "ks", test: / is .+, the preset says /i, go: "ks",
    title: "STEP 9b does not have this model's saved settings",
    what: "Each model has its own saved settings for STEP 9b, the box that makes the picture. When you loaded this model, "
      + "at least one of 9b's dials did not get its saved setting. The sentence above names the dial, what it is now, "
      + "and what the saved setting says.",
    why: "The saved settings are the ones this model's makers recommend. Other settings can give blurry, noisy or "
      + "strange pictures.",
    todo: "In 9b's presets box, pick this model's preset and press Load. If you changed the dial on purpose, you can "
      + "close this message." },
  { key: "canvas", test: /picture-size code is not loaded/i, go: "canvas", ...NOT_STARTED("picture sizes", "STEP 8b") },
  { key: "canvas", test: /does not know the picture-size code|answered 404/i, go: "canvas",
    title: "ComfyUI does not know the picture-size part yet",
    what: "STEP 8b asked ComfyUI for this model's picture sizes, and ComfyUI did not understand the question. This "
      + "happens when ComfyUI was started before this part of the add-on was put in, or when this part did not load.",
    why: "Load cannot put this model's best picture size into STEP 8b, and 8b's menu stays empty. Pictures are still "
      + "made, at whatever size is in the box now.",
    todo: `${RESTART[0].toUpperCase() + RESTART.slice(1)}. Then press Load checkpoint/model in STEP 1c.` },
  { key: "canvas", test: /could not read the saved sizes/i, go: "canvas",
    title: "STEP 8b could not read this model's picture sizes",
    what: "STEP 8b asked ComfyUI for this model's saved picture sizes, but the answer could not be read. The sentence "
      + "above gives the answer it got.",
    why: "Load cannot put this model's best picture size into STEP 8b. Pictures are still made, at whatever size is in "
      + "the box now.",
    todo: `First ${RELOAD}. If this message comes back, ${RESTART}.` },
  { key: "canvas", test: /picture-size box/i, go: "ks",
    title: "The WATCHER cannot find STEP 8b",
    what: "The WATCHER looks for the picture-size box (an Empty Latent Image box) that is wired into STEP 9b, the box "
      + "that makes the picture. It found none, or it found more than one.",
    why: "The model's picture size cannot be put in or checked.",
    todo: "Make sure exactly one Empty Latent Image box is wired into the latent_image input of the \"Make the picture\" "
      + "box (STEP 9b)." },
  { key: "canvas", test: /no picture sizes saved for/i, go: "canvas",
    title: "This model has no saved picture sizes",
    what: "Each model has a list of picture sizes for STEP 8b, with one marked as its default/preferred/commonly used "
      + "size. Add checkpoint/model finds them. This model has no list saved yet.",
    why: "Load cannot put this model's best size into STEP 8b. A size the model was not made for can give cut-off or "
      + "doubled bodies and strange pictures.",
    todo: "Press Add checkpoint/model in STEP 1c and pick this model's file. It only adds what is missing. You can also "
      + "type a size into 8b's width and height and press \"Make ... the default\" in STEP 8b." },
  { key: "canvas", test: /no default size is set for/i, go: "canvas",
    title: "This model has picture sizes but no default",
    what: "This model's list of picture sizes has no size marked as its default/preferred/commonly used size.",
    why: "Load does not know which size to put into STEP 8b.",
    todo: "Pick a size in STEP 8b's menu and press its \"Make ... the default\" button." },
  { key: "canvas", test: /Load did not put in/i, go: "canvas",
    title: "Load could not put the model's picture size into STEP 8b",
    what: "When you press Load checkpoint/model, it puts the model's default/preferred/commonly used size into STEP 8b's "
      + "width and height. This time it could not. The sentence above says why.",
    why: "STEP 8b keeps the size it had, which may not suit this model.",
    todo: "Fix what the sentence above names, then press Load checkpoint/model in STEP 1c again. If the width or height "
      + "comes in by a wire from another box, the size has to be set in that other box." },
  { key: "canvas", test: /cannot read its width and height/i, go: "canvas",
    title: "The WATCHER cannot read STEP 8b's width and height",
    what: "The WATCHER reads STEP 8b's width and height to check that the model's picture size was put in. It could not "
      + "read them.",
    why: "It cannot tell whether the picture will be made at a size that suits this model.",
    todo: `Check that STEP 8b's width and height are set in the box itself, and are not brought in by a wire. If they `
      + `are set in the box, ${RELOAD}.` },
  { key: "canvas", test: /Load put in .+ but it shows/i, go: "canvas",
    title: "STEP 8b's size changed right after Load",
    what: "Load put the model's default size into STEP 8b, but the box now shows a different size.",
    why: "The picture will be made at the size shown, not at the model's default size.",
    todo: "If you changed the size on purpose, you can close this message. If not, press Load checkpoint/model in "
      + "STEP 1c again." },
  { key: "lora", test: /is not made for/i, go: "lora",
    title: "A LoRA in the LoRA bank does not fit this model",
    what: "A LoRA is a small add-on file that changes the art model's style, or adds a person or a thing. Each LoRA is "
      + "made for one family of art models: plain SDXL, Pony or Illustrious. A row that is switched on in the LoRA bank "
      + "(STEP 6c) holds a LoRA made for a different family than the model you loaded. The sentence above names the row.",
    why: "A LoRA from another family usually makes pictures worse. When you press Run, the bank skips that row.",
    todo: "In STEP 6c, switch that row off, or pick a LoRA made for this model's family. You can also load a model "
      + "from the LoRA's family." },
  { key: "lora", test: /look-up FAILED/i, go: "lora",
    title: "The family of a new LoRA could not be looked up",
    what: "For each new LoRA, the WATCHER asks Civitai (a website where art models and LoRAs are shared) which family of "
      + "art models it was made for. That question failed, for example because the internet was down or Civitai was "
      + "busy. A failed look-up is not the same as \"not found\".",
    why: "Until the answer comes, that LoRA is treated as not fitting, so it stays out of the LoRA bank's menu.",
    todo: "Check your internet connection. The look-up is tried again by itself when you open the workflow or change "
      + "the model." },
  { key: "lora", test: /could not check the LoRA bank/i, go: "lora",
    title: "The WATCHER could not check the LoRA bank",
    what: "The WATCHER checks that every LoRA switched on in STEP 6c fits the family of the loaded model. This time the "
      + "check itself broke. The sentence above gives the reason.",
    why: "A LoRA that does not fit could be in use without a warning here. When you press Run, the bank still skips a "
      + "LoRA from another family.",
    todo: `Check that ComfyUI is still running. If this message comes back, ${RELOAD}.` },
  { key: "7j", test: /after .+ at .+:/i, go: "final",
    title: "The FINAL COMBINED PROMPT did not update",
    what: "When you switch STEP 2's face choice, Portrait Master's pair or a LoRA row, 7k (the FINAL COMBINED PROMPT) "
      + "updates itself. This time the update failed. The sentence above says what was switched and what went wrong.",
    why: "7k is exactly what goes to the art model when you press Run. If it did not update, the picture may not match "
      + "your choices.",
    todo: "Press the green \"Update the FINAL COMBINED PROMPT\" button in 7h (Physical Description). Then check that 7k "
      + "shows what you expect." },
  { key: "7j", test: /still set for/i, go: "physical",
    title: "7k is still set for the other face choice",
    what: "STEP 2 decides where her face comes from: trained face, random face, or face off. 7k (the FINAL COMBINED "
      + "PROMPT) is still set for a different choice than the one STEP 2 is on now. The sentence above names both.",
    why: "7k is exactly what goes to the art model when you press Run, so the picture would use the wrong face words.",
    todo: "Press the green button in 7h (Physical Description). 7k then follows STEP 2." },
  { key: "7j", test: /Physical spot does not hold/i, go: "physical",
    title: "7k is missing Portrait Master's words",
    what: "In random face, Portrait Master's words describe her face and body, and they belong in 7k's Physical spot. "
      + "Right now that spot holds something else.",
    why: "The picture would not use the face and body that Portrait Master's dials describe.",
    todo: "Press the green button in 7h (Physical Description)." },
  { key: "7j", test: /trigger words in 7k/i, go: "start",
    title: "7k's trigger words do not match 7e",
    what: "A trigger word switches on what a LoRA or her face file was trained for. 7e lists the trigger words in use, "
      + "but 7k (the FINAL COMBINED PROMPT) holds different ones. The sentence above shows both.",
    why: "Without the right trigger word, what the LoRA or her face file adds may not show in the picture.",
    todo: "Press the green \"Update the FINAL COMBINED PROMPT\" button in 7e." },
  { key: "kw", test: /not showing .+ words/i, go: "kw",
    title: "7c or 7d still shows another model's words",
    what: "7c and 7d show word lists for the art model that is loaded: the words it knows best for actions and poses, "
      + "and for camera, framing, lighting and scene. One of them still shows another model's words, or has not caught "
      + "up yet.",
    why: "You might pick words that the loaded model does not know well.",
    todo: "Wait a few seconds; they follow the model by themselves. If this message stays, pick another model in STEP 1c, "
      + "then pick this model again." },
];
const GENERAL = {
  title: "A WATCHER check did not pass",
  what: "The WATCHER checks that the other steps followed the art model you picked in STEP 1c. One check did not pass. "
    + "The sentence above says which box it is about and what is wrong.",
  why: "That box may not be set right for this model, so the picture may come out worse than it should.",
  todo: `Pick another model in STEP 1c, then pick this model again. If the message comes back, ${RELOAD}. If it still `
    + `comes back, ${RESTART}.`,
};
const GO_DEFAULT = { starting: "panel", auto: "start", ks: "ks", canvas: "canvas", lora: "lora", "7j": "final", kw: "kw" };

function explain(p) {
  const hit = CATALOG.find((c) => (c.key === "*" || c.key === p.key) && c.test.test(p.text));
  return hit ? { ...hit, known: true } : { ...GENERAL, go: GO_DEFAULT[p.key] || "start", known: false };
}

// ---- the box ------------------------------------------------------------------------------------------------------
function css() {
  if (document.getElementById("freedom-watcher-popup-css")) return;
  const s = document.createElement("style");
  s.id = "freedom-watcher-popup-css";
  s.textContent = `
    .fwp { position: fixed; top: 64px; left: 50%; transform: translateX(-50%); width: min(700px, 92vw); max-height: 80vh;
           overflow-y: auto; z-index: 10000; background: #1c1c1c; color: #ddd; border: 2px solid #c94444; border-radius: 8px;
           box-shadow: 0 8px 30px rgba(0,0,0,.6); font: 15px/1.5 sans-serif; padding: 12px 16px; box-sizing: border-box; }
    .fwp .head { color: #ff8a8a; font-weight: bold; font-size: 18px; margin-bottom: 6px; }
    .fwp .item { border-top: 1px solid #444; padding: 10px 0 6px; }
    .fwp .item.fixed { opacity: .55; }
    .fwp .item .ttl { color: #ffd0a0; font-weight: bold; font-size: 16px; }
    .fwp .item .said { color: #ffb3b3; background: #2a1818; border: 1px solid #5a2a2a; border-radius: 4px; padding: 4px 8px;
                       margin: 6px 0; overflow-wrap: anywhere; }
    .fwp .item .fixednote { color: #9be29b; font-weight: bold; margin: 4px 0; }
    .fwp .item .h { color: #cde3ff; font-weight: bold; margin-top: 6px; }
    .fwp .item p { margin: 2px 0 4px; }
    .fwp button { font: 14px sans-serif; padding: 4px 12px; background: #333; color: #eee; border: 1px solid #666;
                  border-radius: 4px; cursor: pointer; }
    .fwp button:hover { background: #444; }
    .fwp .item button.go { margin-top: 6px; }
    .fwp .foot { border-top: 1px solid #444; padding-top: 10px; text-align: right; }`;
  document.head.appendChild(s);
}

const state = {
  cur: new Map(),        // id -> { kind, key, text, panel }   problems the WATCHER shows now
  since: new Map(),      // id -> time it first showed (this time round)
  seen: new Set(),       // ids already popped up (cleared when the problem goes away)
  open: [],              // ids in the open box
  gone: new Map(),       // id -> problem that went away while its entry was open (shown as "fixed now")
  sig: "",               // what the box shows now, to redraw only on a change
  el: null,
};
const idOf = (kind, p) => `${kind}|${p.key}|${p.text}`;

// the box's label from the start of its title ("9b  -  ..." -> "STEP 9b"; older workflows wrote "STEP 9b")
function stepOf(node) { const m = String(node?.title || "").match(/^(?:STEP\s+)?(\d{1,2}[a-z]*)(?=\s|$)/); return m ? "STEP " + m[1] : ""; }

function goTo(item) {
  const ex = explain(item);
  const node = ex.go === "panel" ? TARGETS.panel(item.panel) : TARGETS[ex.go]?.();
  if (!node) return false;
  const c = app.canvas;
  try {
    if (typeof c.centerOnNode === "function") c.centerOnNode(node);
    else {
      const s = c.ds.scale || 1, cw = c.canvas.width / (window.devicePixelRatio || 1), ch = c.canvas.height / (window.devicePixelRatio || 1);
      c.ds.offset[0] = -node.pos[0] - node.size[0] / 2 + cw / (2 * s);
      c.ds.offset[1] = -node.pos[1] - node.size[1] / 2 + ch / (2 * s);
    }
    c.selectNode?.(node);
    c.setDirty(true, true);
  } catch (e) { console.warn("[freedom watcher pop-up] go to", e); return false; }
  return true;
}

function close() {
  if (state.el) state.el.remove();
  state.el = null; state.open = []; state.sig = ""; state.gone.clear();
}

// Problems with the same explanation (for example "no model picker" seen by four WATCHER parts at once) share one
// entry in the box, with every WATCHER sentence listed.
function groups() {
  const out = [];
  for (const id of state.open) {
    const item = state.cur.get(id) || state.gone.get(id);
    if (!item) continue;
    const ex = explain(item), fixed = !state.cur.has(id);
    let g = out.find((x) => x.ex.title === ex.title);
    if (!g) { g = { ex, items: [] }; out.push(g); }
    g.items.push({ item, fixed });
  }
  return out;
}

function render() {
  css();
  const gs = groups();
  if (!gs.length) return close();
  if (!state.el) { state.el = document.createElement("div"); state.el.className = "fwp"; document.body.appendChild(state.el); }
  const el = state.el;
  el.innerHTML = "";
  const head = document.createElement("div"); head.className = "head";
  head.textContent = gs.length === 1 ? "The WATCHER found a problem" : `The WATCHER found ${gs.length} problems`;
  el.append(head);
  for (const g of gs) {
    const allFixed = g.items.every((x) => x.fixed);
    const box = document.createElement("div"); box.className = "item" + (allFixed ? " fixed" : "");
    // every box named in full (Q171 = 1)
    const add = (cls, text, tag = "div") => { const d = document.createElement(tag); d.className = cls; d.textContent = fullNames(text); box.append(d); return d; };
    add("ttl", g.ex.title);
    for (const x of g.items) add("said", (x.fixed ? "(fixed now) " : "") + "The WATCHER says: " + x.item.text);
    if (allFixed) add("fixednote", "This is fixed now.");
    add("h", "What happened"); add("", g.ex.what, "p");
    add("h", "Why it matters"); add("", g.ex.why, "p");
    add("h", "What to do"); add("", g.ex.todo, "p");
    const first = g.items[0].item;
    const target = g.ex.go === "panel" ? TARGETS.panel(first.panel) : TARGETS[g.ex.go]?.();
    if (target) {
      const b = document.createElement("button"); b.className = "go";
      b.textContent = "Go to the box" + (stepOf(target) ? ` (${fullNames(stepOf(target))})` : "");
      b.title = "Moves the canvas to the box this problem is about, and closes this message";
      b.onclick = () => { if (goTo(first)) close(); };
      box.append(b);
    }
    el.append(box);
  }
  const foot = document.createElement("div"); foot.className = "foot";
  const x = document.createElement("button"); x.className = "close"; x.textContent = "Close";
  x.title = "Closes this message. The same problem does not pop up again unless it goes away and comes back.";
  x.onclick = close;
  foot.append(x); el.append(foot);
}

function tick() {
  const now = Date.now();
  for (const id of state.cur.keys()) {
    if (state.seen.has(id) || now - (state.since.get(id) || now) < WAIT_MS) continue;
    state.seen.add(id);
    if (!state.open.includes(id)) state.open.push(id);
  }
  // redraw only when the box's content changes (a new problem, or one that is fixed now or came back)
  const sig = state.open.map((id) => id + (state.cur.has(id) ? "" : "#fixed")).join(" || ");
  if (sig !== state.sig) { state.sig = sig; render(); }
}

window.__freedomWatcherPopup = {
  // kind: "pos" (7e) or "neg" (7h); problems: [{ key, text }]; panel: the 7e or 7h box's id
  report(kind, problems, panel) {
    // Box 2a on picture_conversion (2026-11-16) or copy_from_to_illustrations (2026-12-05) locks out the
    // make-a-picture path, the WATCHER's own box and the boxes it watches (1c, 7, 8b, 9b): nothing there is in use,
    // so nothing there is a problem.
    const pc = nodes().some((n) => n.comfyClass === "FreedomFaceSource" && on(n)
      && ["picture_conversion", "copy_from_to_illustrations"]
        .includes((n.widgets || []).find((w) => w.name === "mode")?.value));
    const own = TARGETS.panel(panel);
    if (pc || (own && !on(own))) problems = [];
    const now = Date.now(), fresh = new Set();
    for (const p of problems || []) {
      const id = idOf(kind, p);
      fresh.add(id);
      if (!state.cur.has(id)) { state.cur.set(id, { kind, key: p.key, text: p.text, panel }); state.gone.delete(id); }
      if (!state.since.has(id)) state.since.set(id, now);
    }
    for (const [id, it] of [...state.cur]) {
      if (it.kind !== kind || fresh.has(id)) continue;
      state.cur.delete(id); state.since.delete(id); state.seen.delete(id);     // gone: it may pop up again later
      if (state.open.includes(id)) state.gone.set(id, it);
    }
  },
  explain,                                   // for the tests: which explanation a WATCHER sentence gets
  state,
  close,
};

app.registerExtension({
  name: "freedom.watcher_popup",
  async setup() { setInterval(tick, 1000); },
});
