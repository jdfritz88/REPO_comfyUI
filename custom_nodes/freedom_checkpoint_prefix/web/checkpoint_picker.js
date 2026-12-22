// web/checkpoint_picker.js
//
// STEP 1c - pick the art model with - / + (user, 2026-10-03), instead of the dropdown.
// Top to bottom inside the 1c box (order changed by the user, 2026-11-06): "Loaded now", a space, the model name,
// the "6 of 9" line with Load and Remove to its right, the "Checkpoint/model description" title line with the message
// line and EDIT | SAVE flush right, the chart, Add checkpoint/model and its text box.
// The chart's four rows and the Add text box each have a grip under them that changes their height; the heights
// are kept in the box's own properties, so they are saved with the workflow.
//   1. the model name between a - and a + button. These only BROWSE - nothing changes yet.
//   2. a small chart describing the model shown: based on / what it is / made for adult content?
//      (maker's own words) / preferred prompt language (2026-10-06, replaced "most explicit pictures"). Locked until EDIT; SAVE keeps it for the
//      model shown (one file per model in user/default/checkpoint_description/, routes in
//      __init__.py). Nothing saves by itself.
//   3. small EDIT | SAVE buttons, and a message line.
//   4. a small "Load this checkpoint" button - puts the model shown into 1c's real setting
//      (ComfyUI's own ckpt_name), which is what the next Run uses. 7c, the face shelf and
//      the LoRA list already follow that setting, so they switch on Load, not while browsing.
//      Load also puts the model's "default/preferred/commonly used" picture size into STEP 8b
//      (canvas_presets.js; user, 2026-11-08, Q127 = 1); 8b's menu then lists all its sizes.
//   5. a read-only "Loaded now" field - 1c's real setting.
// ComfyUI's own dropdown stays on the node (saved with the workflow, sent at Run), only hidden.
// Only a CheckpointLoaderSimple whose title starts "STEP 1" and a letter (STEP 1c in v05) gets this; other workflows
// keep their dropdown.
// Buttons are never disabled: a refused click says why and blinks the field it is about.
import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";

const PANEL = "freedom_ckpt_picker";
const ROWS = [["based", "Based on"],
              ["what", "What it is"],
              ["adult", "Made for adult content? (maker's own words)"],
              ["language", "Preferred prompt language"]];
const short = (n) => String(n || "").replace(/\.safetensors$/i, "");

// What Add model does and every thing it looks for (user, 2026-11-04: "listing the data points the add model
// button will search for"). Checked line by line against model_adder.py (run_job, gather, facts_from,
// version_pictures, canvas_step), ks_from_text.py and canvas_sizes.py. When any changes, change this text too.
const ADD_HELP = `
<p><b>What the Add checkpoint/model button does, step by step.</b> Nothing that is already saved for a model is ever written over.</p>
<p><b>1. Picking the file.</b> The button opens a Windows file box on this PC. It may open behind this window.
Only a .safetensors file is accepted.</p>
<p><b>2. Checking the file.</b> The app reads the list of parts at the start of the file, without loading the whole
file. It only accepts a complete SDXL-family model: the picture-making part must be SDXL's size, both of SDXL's word
readers must be there, and the built-in picture decoder must be there. A LoRA, a Flux, SD3 or SD 1.5 file, or the
SDXL refiner is refused and is not moved.</p>
<p><b>3. Moving the file.</b> The file is moved into your models folder (Stable-diffusion), the folder STEP 1c lists.
If a model with the same name is already there, nothing is moved.</p>
<p><b>4. The fingerprint.</b> The app works out the file's fingerprint (SHA256). It is a code made from every byte of
the file, so two files with the same fingerprint are the exact same file. This finds the right model even when the
file was renamed.</p>
<p><b>5. Civitai.</b> The app asks Civitai which model has this fingerprint. From that version of the model it reads
the model's name, the version's name, Civitai's number for the version, the day the version was published, the base
model it was built on (for example SDXL, Pony or Illustrious), its trigger words, and the maker's notes for this
version. From the model's main page it reads Civitai's number for the model, the maker's notes, Civitai's tags for the
model, and the maker's name.</p>
<p><b>6. Hugging Face.</b> The app searches Hugging Face by the file's name and by the model's name from Civitai, and
looks at up to five pages for each. A page is used only when it holds a file with the exact same fingerprint. From
that page it reads the maker's model card, leaving out the block of file settings at its top.</p>
<p><b>7. The maker's own documents.</b> The app follows up to six links in the maker's Civitai notes that lead to
more documents: Hugging Face pages and collections (up to 20 models in a collection are checked), GitHub pages,
GitHub gists, Civitai articles and rentry pages. A page is used when it names this model at least three times, when it
holds the exact same file, or when it is a Civitai article written by the model's own maker (even when it is about the
whole family, like a family prompting guide). From a Civitai article, only the sentences that tell you what to do are
kept, unless its title says it is a guide, prompting, tips, a tutorial or a how-to: then all of its lines are kept,
except the ones about how the model was trained.</p>
<p><b>8. Other people's pictures.</b> The app reads up to 200 of other people's pictures of this exact version on
Civitai, the most-liked first, leaving out the maker's own. When the maker gives a range or a choice for the steps,
the CFG, the method or the schedule, it takes the most-used value in their saved settings that lies inside the
maker's range. It also reads the size each picture started at, for STEP 8b.</p>
<p><b>9. The maker's own example pictures.</b> The app reads up to 100 of the pictures the maker posted of this exact
version on Civitai. It uses them three ways. For STEP 9b: a setting the maker's words do not name is taken from what
most of these pictures used. For STEP 8b: the size each one started at. And each picture is kept with its link
(civitai.com/images/...): its prompt goes in the STEP 7e hints, its don't-want words go in the STEP 7j hints, and its
seed, its clip skip and the LoRAs it lists go in 9b's MAKER'S SETTINGS chart, one row per picture. The links are also
on that chart's Sources line. Only what the picture's saved settings list is shown. Civitai gives some pictures no
settings at all; such a picture is still listed, and its row says it has no saved settings. If the pictures could not
be read, nothing is kept, so the boxes never say "no pictures" by mistake.</p>
<p><b>10. Picture sizes for STEP 8b.</b> The app collects every picture size it finds in three places: the sizes the
maker writes on the pages above (a list with training counts, like bigASP's, is ranked by its counts); the maker's
own example pictures of this version (step 9); and other people's pictures from step 8. For each picture it uses the
size saved in its settings, or else the starting size in its saved ComfyUI workflow, or else the posted size, as it
is or worked back to its starting size when the picture was enlarged by an exact amount (1.25, 1.3, 1.5, 2, 2.5, 3 or
4 times). Only sizes ComfyUI can set are kept: both sides a multiple of 8, between 0.55 and 1.7 million pixels, the
shorter side at least 512 pixels and the longer side at most 2048 pixels. A size worked out from a posted picture must
also come to between 0.75 and 1.3 million pixels. One size becomes the "default/preferred/commonly used" size: the
maker's most-trained size, or else the first size the maker names, or else the size the maker's own pictures use most,
or else the size other people use most. Its first sentence says which of these it was, with the facts: the number of
training pictures and the page, or the page where the maker writes it first, or how many pictures used it and how
their sizes were read. A size the maker writes that ComfyUI cannot set, or that is outside the range above, is left
out, and the sentence names it and says why. If no size is found anywhere, and no look-up failed or was skipped,
ComfyUI's own default size (1024 x 1024, read from ComfyUI's Empty Latent Image box) stands in, and the sentence says
the model's size could not be determined; a later Add checkpoint/model that finds real sizes replaces it. Every size
found becomes a STEP 8b preset for this model, saying where it came from, and 8b's sentences end with the pages and
pictures the sizes were looked for in. Load this checkpoint/model puts the default into 8b. In 8b, "Make ... the
default" and "Add ... to the menu" save the size now in 8b for the loaded model; Add checkpoint/model never writes over
that.</p>
<p><b>Split model parts.</b> A file that is not a whole SDXL model, but one part of a newer kind of model (the main
model alone, its word-reader, or its picture decoder - for example Qwen-Image 2.1's three files), is not refused. It goes
into ComfyUI's own folder for that part (diffusion_models, text_encoders or vae), its fingerprint is looked up on Civitai
and on Hugging Face (a Hugging Face project counts only when it holds a file with the same fingerprint), and a record is
kept in user/default/model_info. When that record holds a description, the box that loads the file shows it as a
read-only chart under the file name; adding the same file again keeps the description. The SDXL steps (starting words, hints, picture sizes, 9b preset) do not apply to a part
and are skipped.</p>
<p><b>Older and newer versions.</b> After the look-up, the app checks whether another version of the same model is
already installed. That is decided only by the makers' own pages, never by the file name: on Civitai the same model
number with a different version number, on Hugging Face the same file in the same project with a different fingerprint.
The release dates say which one is older. If a NEWER version is already installed, the steps say so and nothing is
removed. If an OLDER version is installed, a popup asks: remove the older version, or keep both (no answer in 15 minutes
= keep both). Removing it: your own words, edits and saved sizes move to the new version; the maker's newer facts replace
the old ones; a fact that only the old version had is kept, unless the maker's update notes between the two versions say
it was removed, and then it is left out and named in the steps; saved presets and workflows that name the old file are
pointed at the new one, with backups in _backups; then the old file and its records go to the Windows Recycle Bin. Add
LoRA does the same for LoRAs.</p>
<p><b>11. Logins.</b> If a website says you must log in, the job pauses and a popup asks you. You can give a key
(it is kept on this PC and only sent to that website), take a less accurate way where there is one, or skip that
step.</p>
<p><b>What it looks for in the makers' words.</b> Sentences are copied word for word, with the page they came from;
nothing is reworded. Sentences about how the model was trained are left out. A sentence that warns you is marked
WARNING. The makers' words are the model's Civitai pages (the version's notes and the model's notes, read together),
its Hugging Face page and the pages the maker links: Hugging Face, GitHub, gists, rentry, and Civitai articles on either
of Civitai's addresses (civitai.com or civitai.red). The numbers below are how many quotes are taken from the Civitai
pages; the Hugging Face page and each linked page can each add up to 3 more of every kind. In the hints and in this
box's chart, a quote longer than 220 letters is cut short and ends with "...".</p>
<ul>
<li><b>Adult content:</b> what the maker says about nude, explicit or adult pictures (up to 3). It goes in this box's
"Made for adult content?" row.</li>
<li><b>Prompt language:</b> what the maker says about plain sentences, Danbooru tags or how to write the prompt (up
to 3). It goes in the "Preferred prompt language" row and in the STEP 7f hints.</li>
<li><b>Starting words:</b> score words, quality words, trigger words or a recommended prompt (up to 4). They go in
the STEP 7e hints. A score word the maker recommends, like "score_9, score_8_up", becomes the model's own front
words in 7e Positive Summary Signal, and the 7e hints say which page and which of the maker's sentences they came
from.</li>
<li><b>Settings:</b> what the maker says about the method, steps, CFG, clip skip, picture size, hires fix or denoise,
and settings of a face-repair tool such as ADetailer (up to 5). They go in the STEP 7f hints.</li>
<li><b>Camera, framing, light and scene:</b> what the maker says about the camera, the angle, the framing (close-up,
full body), the light, the background or the scene (up to 4; a sentence that tells you what to do comes before the
maker's example prompts). They go in the STEP 7f hints, and are kept out of the body and face rows.</li>
<li><b>Actions and poses:</b> what the maker says about poses, positions, actions, gestures, movement, or two or
more people in one picture (up to 4). They go in the STEP 7g Actions and poses hints. When the makers say nothing
about these, the 7g hints say so.</li>
<li><b>Body and face:</b> what the maker says about the body, face, hair, skin or eyes (up to 3). They go in the
STEP 7h hints.</li>
<li><b>Don't-want words:</b> the maker's lists of words to keep out of the picture (up to 2), and sentences about
the negative prompt (up to 3). They go in the STEP 7j hints. The first list found, kept whole (or else the words
after "negative prompt:" in a sentence) also becomes the model's own words in 7i Negative Summary Signal, and the 7j
hints say which page and which of the maker's lines they came from. It also becomes a preset on the 7j Don't-want
shelf that starts with your people words, when the model's family (plain SDXL, Pony or Illustrious) is known. Words
that are the same or nearly the same are only kept once, and the old one loses.</li>
<li><b>The words the model learned:</b> a list of words with how many training pictures used each, linked from
the maker's pages (like bigASP's). For a merged model it also looks on the parent models' Civitai pages the maker
links. For a Pony, Illustrious or NoobAI model without such a list it uses Danbooru's own tag list instead, marked as
Danbooru picture counts (read from the copy of Danbooru's list published on GitHub, as of 2024-12-22). The words are
sorted into 7c (poses and positions, then expressions and body) and 7d (camera and framing, and light). When there is
no list, both boxes say so.</li>
<li><b>Danbooru tags:</b> when the base model is Pony, Illustrious or NoobAI, the hints in 7f, 7g and 7h say the model
learned from Danbooru tags, which are short standard words like "1girl" or "long hair".</li>
</ul>
<p><b>What it fills in.</b> This box's chart: "Based on" (the base model Civitai lists), "What it is" (the base model
and Civitai's tags, and under them the maker's name, the version's name, Civitai's numbers for the model and the
version, and the day the version was published), "Made for adult content?" and "Preferred prompt language". Every row
ends with a line saying where it came from. The hints in STEP 7e, 7f, 7g, 7h and 7j; the trigger words Civitai lists
go in the 7e hints, or the hints say the model needs none; each hints chart ends with a row saying where its hints
came from. 7e's front words and 7i's don't-want words, when the maker gives them. The STEP 9b preset (steps, CFG,
method and schedule) and 9b's MAKER'S SETTINGS chart; the same 9b explanations also go in the 7f hints. The 7c and 7d
word lists. For each 9b setting it uses the maker's own value. For a range or a choice it uses the most-used value in
other people's pictures, or else the maker's first number or the first method named. If the maker's words say nothing
about a setting, it uses what most of the maker's own example pictures of this version on Civitai used, and says so.
Only if those pictures show nothing either does it keep the old 9b setting (Euler a, normal, 30 steps, CFG 5). The
maker's example pictures, one by one (see 9). STEP 8b's picture-size presets for this model, with its
default/preferred/commonly used size marked.</p>
<p><b>Three answers.</b> Each look-up gives one of three answers: found; not there (the website says it has no such
file); or failed (no internet, the website busy, a time-out). A failed look-up is named as FAILED in the steps,
because it is not the same as "not there". If nothing is found anywhere, nothing is written except STEP 8b's
stand-in size (see 10), and you can press Add checkpoint/model again later and pick the same file to try again.</p>`;

async function jget(url) { return (await api.fetchApi(url)).json(); }
async function jpost(url, body) {
  return (await api.fetchApi(url, { method: "POST", headers: { "Content-Type": "application/json" },
                                    body: JSON.stringify(body) })).json();
}

function css() {
  if (document.getElementById("freedom-ckpt-picker-css")) return;
  const s = document.createElement("style");
  s.id = "freedom-ckpt-picker-css";
  s.textContent = `
    /* no panel behind the sections: the box's own background shows between them as a natural border, the same
       as 3b's HER RECIPES card (#1c1c1c, 1px #444, rounded 6px) (user, 2026-11-06) */
    .f1c { font: 13px/1.4 sans-serif; color: #ccc; padding: 6px 8px; margin: 0 4px;
           display: flex; flex-direction: column; gap: 6px; box-sizing: border-box; }
    .f1c .pick { display: flex; align-items: stretch; gap: 4px; }
    .f1c .pick button { font: bold 16px sans-serif; width: 34px; padding: 0; }
    .f1c .name { flex: 1; text-align: center; background: #222; border: 1px solid #555; border-radius: 3px;
                 padding: 4px 6px; color: #f0c060; overflow-wrap: anywhere; }
    .f1c .posrow { display: flex; align-items: center; gap: 6px; border: 1px solid #444; border-radius: 6px;
                   background: #1c1c1c; padding: 0 6px; }
    .f1c .pos { flex: 1; text-align: center; font-size: 11px; color: #888; }
    .f1c table { width: 100%; border-collapse: separate; border-spacing: 0; table-layout: fixed; }
    .f1c th, .f1c td { border: 1px solid #444; padding: 4px 6px; vertical-align: top; text-align: left; }
    .f1c th { width: 34%; color: #cde3ff; font-weight: normal; background: #232a33; border-right: none;
              border-radius: 6px 0 0 6px; }
    .f1c td { background: #1c1c1c; border-radius: 0 6px 6px 0; }
    /* fixed row heights so the buttons below never jump while browsing (long text scrolls) */
    .f1c td div, .f1c td textarea { height: var(--h); overflow-y: auto; }
    .f1c tr[data-k="what"] { --h: 2.9em; }
    .f1c tr[data-k="adult"] { --h: 7.2em; }
    .f1c tr[data-k="based"] { --h: 2.9em; }
    .f1c tr[data-k="language"] { --h: 2.9em; }
    .f1c td div { white-space: pre-wrap; overflow-wrap: anywhere; }
    /* the read-only lines under a row's own text: the Civitai facts in "What it is" and every row's source (user,
       2026-11-10: "If there is data, it's supposed to go somewhere!"); they scroll with the row's text */
    .f1c td div.src { height: auto; overflow: visible; margin-top: 4px; font-size: 12px; color: #aab6b6; }
    /* the space between the rows is also the grip that changes the height of the box above it */
    .f1c tr.gripr td { border: none; padding: 0; background: none; border-radius: 0; }
    .f1c .grip { height: 16px; overflow: hidden; cursor: ns-resize; touch-action: none; display: flex;
                 align-items: center; justify-content: center; }
    .f1c .grip::before { content: ""; width: 44px; height: 3px; border-radius: 2px; background: #aaa; }
    .f1c .grip:hover::before { background: #fff; }
    .f1c td textarea { width: 100%; box-sizing: border-box; resize: none; display: block;
                       font: 13px/1.4 sans-serif; background: #111; color: #eee; border: 1px solid #4a86c8; }
    .f1c .row { display: flex; gap: 6px; }
    .f1c button { font: 12px sans-serif; padding: 2px 10px; background: #333; color: #eee;
                  border: 1px solid #666; border-radius: 3px; cursor: pointer; }
    .f1c button:hover { background: #444; }
    .f1c button.on { background: #2b5f9e; border-color: #4a86c8; }
    /* the title line above the chart: four line spaces above it, EDIT | SAVE flush right, the same line as the chart borders (user, 2026-11-06) */
    .f1c .titlerow { position: relative; display: flex; align-items: center; gap: 10px; margin-top: 66px; border: 1px solid #444; border-radius: 6px;
                     background: #1c1c1c; padding: 0 6px; }
    .f1c .title { flex: none; font: 12px sans-serif; color: #eee; }   /* the same as the Load button (user, 2026-11-06) */
    .f1c .titlerow .row { flex: none; margin-left: auto; }
    /* in the empty space above the title line, so it adds no height and nothing jumps */
    .f1c .msg { position: absolute; right: 0; bottom: calc(100% + 4px); width: 70%; text-align: right; color: #9cc4ff; font-size: 12px; height: 2.9em; overflow-y: auto; }
    .f1c .msg.err { color: #f99; }
    .f1c .loadrow { display: flex; gap: 6px; flex: none; }
    .f1c button.remove { color: #f99; border-color: #7a3a3a; }
    /* the same box the other nodes use for Delete / Create new (prompt_slots.js .fpsl-ask) */
    .f1c .confirm { display: flex; flex-direction: column; gap: 5px; border: 1px solid #c66; background: #2a1c1c;
                    border-radius: 5px; padding: 6px; }
    .f1c .confirm[hidden] { display: none; }
    .f1c .f1c-ask-text { color: #fbb; font-size: 12px; font-weight: 600; }
    .f1c .f1c-type { color: #fbb; font-size: 12px; display: flex; flex-direction: column; gap: 3px; }
    .f1c .f1c-type input { background: #111; color: #eee; border: 1px solid #a66; border-radius: 3px; padding: 3px 6px;
                           font: 13px monospace; letter-spacing: 1px; }
    .f1c button.yes { border-color: #a66; color: #fbb; }
    /* always a green frame; the glow comes and goes on top of it (user, 2026-11-06) */
    .f1c .loaded { display: flex; gap: 6px; align-items: center; margin-bottom: 68px; padding: 4px 6px;
                   border: 2px solid #2e8b3d; border-radius: 6px; background: #1c1c1c; animation: f1cglow 2.4s ease-in-out infinite; }
    @keyframes f1cglow { 0%, 100% { box-shadow: 0 0 0 0 rgba(63,185,80,0.15); }
                         50% { box-shadow: 0 0 10px 2px rgba(63,185,80,0.65); border-color: #3fb950; } }
    .f1c .loaded input { flex: 1; background: #181818; color: #aaa; border: 1px solid #444;
                         border-radius: 3px; padding: 3px 6px; font: 13px sans-serif; }
    .f1c .addrow { display: flex; margin-top: 50px; border: 1px solid #444; border-radius: 6px; background: #1c1c1c;
                   padding: 0 6px; }   /* with the grip and the gap, four line spaces below the last box */
    /* 7j's blue "Switch the order ..." button is 44 px tall = 10 px above and below the 19 px letters, plus its 1 px frame
       (prompt_slots.js .fpsl-blue, measured). Load, Remove and Add are that height; Load and
       Add are its blue (#2b5f9e, frame #4a86c8, hover #3a74ba), but not its full width (user, 2026-11-09: "The add model
       and load model should be the same height (not the same width) and shade of blue as the 7j button. The button to
       the right of load model should also have the same height as 7j. This must be the standard height for all
       buttons."). Add keeps the width it was given earlier that day (twice the old button, 458 px) and the letters of
       7j's button (bold, white; user, 2026-11-09: "font should match this format"). The last sentence ("standard height for
       all buttons") was Q137, dropped by the user the same day ("4 override. Drop it."): no other button was changed. */
    .f1c .loadrow button { padding-top: 10px; padding-bottom: 10px; }
    .f1c button.load, .f1c button.add { background: #2b5f9e; border-color: #4a86c8; color: #fff; }
    .f1c button.load:hover, .f1c button.add:hover { background: #3a74ba; }
    .f1c button.add { padding: 10px 126px; font-weight: 700; }
    .f1c .addlog { height: var(--h, 9em); box-sizing: border-box; overflow-y: auto; font-size: 12px; color: #bbb; background: #1c1c1c;
                   border: 1px solid #444; border-radius: 6px; padding: 4px 6px; }
    .f1c .addlog p { margin: 0 0 6px; }
    .f1c .addlog ul { margin: 0 0 6px; padding-left: 16px; }
    .f1c .addlog b { color: #ddd; }
    .f1c .addlog .bad, .f1c .addlog.err { color: #f99; }
    .f1c .addlog .prog { color: #9cc4ff; }
    .f1c .blink { animation: f1cblink 0.35s ease-in-out 3; }
    @keyframes f1cblink { 50% { outline: 2px solid #f0c060; background: #4a3a10; } }`;
  document.head.appendChild(s);
}

class Picker {
  constructor(node, w) {
    this.node = node; this.w = w; this.editing = false; this.shown = null; this.shownKey = null;
    this.el = document.createElement("div");
    this.el.className = "f1c";
    this.el.innerHTML = `
      <div class="loaded">Loaded now: <input class="now" readonly tabindex="-1"></div>
      <div class="pick"><button class="minus" title="Show the previous model">−</button>
        <div class="name">-</div><button class="plus" title="Show the next model">+</button></div>
      <div class="posrow"><div class="pos"></div>
        <div class="loadrow"><button class="load">Load this checkpoint/model</button><button class="remove">Remove checkpoint/model</button></div></div>
      <div class="confirm" hidden>
        <div class="f1c-ask-text"></div>
        <label class="f1c-type"><span>Type <b>DELETE</b> (in capitals) to confirm:</span>
          <input class="typed" type="text" autocomplete="off" spellcheck="false" placeholder="DELETE"></label>
        <div class="row"><button class="yes">Confirm</button><button class="no">Cancel</button></div>
      </div>
      <div class="titlerow"><div class="title">Checkpoint/model description</div><div class="msg"></div>
        <div class="row"><button class="edit">EDIT</button><button class="save">SAVE</button></div></div>
      <table>${ROWS.map(([k, label]) => `<tr data-k="${k}"><th>${label}</th><td data-k="${k}"><div></div></td></tr><tr class="gripr"><td colspan="2"><div class="grip" data-g="${k}" title="Drag up or down to change the height of the box above"></div></td></tr>`).join("")}</table>
      <div class="addrow"><button class="add" title="Pick a model file; the app moves it in, looks it up and fills its boxes">Add checkpoint/model</button></div>
      <div class="addlog">${ADD_HELP}</div>
      <div class="grip" data-g="addlog" title="Drag up or down to change the height of the box above"></div>`;
    this.q = (s) => this.el.querySelector(s);
    this.q(".minus").onclick = () => this.step(-1);
    this.q(".plus").onclick = () => this.step(1);
    this.q(".edit").onclick = () => this.edit();
    this.q(".save").onclick = () => this.save();
    this.q(".load").onclick = () => this.load();
    this.q(".add").onclick = () => this.addModel();
    this.q(".remove").onclick = () => this.askRemove();
    this.q(".no").onclick = () => { this.q(".confirm").hidden = true; this.say("Cancelled - nothing was removed."); };
    this.q(".yes").onclick = () => this.doRemove();
    for (const ev of ["pointerdown", "wheel", "contextmenu", "keydown"])
      this.el.addEventListener(ev, (e) => e.stopPropagation());
    for (const g of this.el.querySelectorAll(".grip")) this.grip(g);
    for (const [k, h] of Object.entries(this.node.properties?.f1c_heights || {})) this.setHeight(k, h);
  }
  // Height grips (user, 2026-11-06). The height sits on the row itself, not on the box inside it, because the box
  // is replaced when you browse models or press EDIT, and the height must stay.
  heightHolder(k) { return k === "addlog" ? this.q(".addlog") : this.q(`tr[data-k="${k}"]`); }
  setHeight(k, h) { this.heightHolder(k)?.style.setProperty("--h", h + "px"); }
  grip(g) {
    const k = g.dataset.g;
    g.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      const box = k === "addlog" ? this.q(".addlog") : this.q(`td[data-k="${k}"]`).firstElementChild;
      // the canvas zoom scales what is on screen, so a mouse move is divided by it
      const zoom = box.getBoundingClientRect().height / box.offsetHeight || 1;
      const y0 = e.clientY, h0 = box.offsetHeight;
      let h = h0;
      g.setPointerCapture(e.pointerId);
      const move = (m) => {
        h = Math.max(24, Math.round(h0 + (m.clientY - y0) / zoom));
        this.setHeight(k, h);
        const need = this.node.computeSize?.()[1] || 0;
        if (this.node.size[1] < need) this.node.setSize([this.node.size[0], need]);
      };
      const up = () => {
        g.removeEventListener("pointermove", move);
        g.removeEventListener("pointerup", up);
        g.removeEventListener("pointercancel", up);
        const p = this.node.properties || (this.node.properties = {});
        p.f1c_heights = { ...(p.f1c_heights || {}), [k]: h };
        this.node.setDirtyCanvas?.(true, true);
      };
      g.addEventListener("pointermove", move);
      g.addEventListener("pointerup", up);
      g.addEventListener("pointercancel", up);
    });
  }
  list() { return (this.w.options?.values || []).slice(); }
  loaded() { return String(this.w.value || ""); }
  say(t, err) { const m = this.q(".msg"); m.textContent = t || ""; m.classList.toggle("err", !!err); }
  blink(sel) { const e = this.q(sel); if (!e) return; e.classList.remove("blink"); void e.offsetWidth; e.classList.add("blink"); }

  // ComfyUI reads its model list once, at page load. Ask for the real list every 5 s so a model
  // that is gone drops out of - / + (and a new one appears) without a reload (user, 2026-10-03).
  async refreshList(force) {
    const now = Date.now();
    if (!force && this.__lastList && now - this.__lastList < 5000) return;
    this.__lastList = now;
    let d;
    try { d = await jget("/freedom/models/list"); } catch (e) { return; }
    if (!d || !d.ok || !Array.isArray(d.models)) return;
    const cur = this.list();
    if (cur.length === d.models.length && cur.every((x, i) => x === d.models[i])) return;
    this.w.options.values = d.models.slice();
    if (this.shown && !d.models.includes(this.shown) && !this.editing) {
      const gone = this.shown;
      const back = d.models.includes(this.loaded()) ? this.loaded() : (d.models[0] || "");
      this.show(back);
      this.say(`${short(gone)} is no longer in the models folder - showing ${short(back)}.`);
    } else if (this.shown) {
      this.show(this.shown);
    }
  }
  askRemove() {
    const name = this.shown;
    if (!name) { this.say("No model shown.", true); return this.blink(".name"); }
    if (name === this.loaded()) { this.say(`${short(name)} is the loaded model - load another one first, then remove this one.`, true); return this.blink(".now"); }
    this.q(".f1c-ask-text").textContent = `Remove ${short(name)}? This also removes all its prompt data from the nodes: `
      + `its description (1c), starting words and hints (7e, 7f, 7g, 7h, 7j), "don't want" words (7i), word lists (7c, 7d) and family record (LoRA bank). `
      + `Everything goes to the Windows Recycle Bin and can be restored from there.`;
    this.q(".typed").value = "";
    this.q(".confirm").hidden = false;
    this.__askAt = performance.now();
    this.__askFor = name;
    this.q(".typed").focus();
  }
  async doRemove() {
    if (performance.now() - (this.__askAt || 0) < 500) return;          // the 2nd half of a double-click
    const name = this.__askFor;
    if (!name || name !== this.shown) { this.q(".confirm").hidden = true; return this.say("The model shown changed - nothing was removed.", true); }
    if (this.q(".typed").value !== "DELETE") {                        // exactly DELETE, in capitals
      this.say('Type DELETE in capitals in the box above, then press Confirm.', true);
      return this.blink(".typed");
    }
    this.q(".confirm").hidden = true;
    let d;
    try { d = await jpost("/freedom/models/remove", { ckpt: name, loaded: this.loaded() }); } catch (e) { d = null; }
    if (!d || !d.ok) { this.say("Not removed: " + (d?.error || "ComfyUI gave no proper answer"), true); return this.blink(".name"); }
    await this.refreshList(true);
    this.say(`Removed ${short(name)} and its prompt data to the Recycle Bin (${(d.removed || []).length} files).`);
  }

  // called every 700 ms: keep "Loaded now" true, and start on the loaded model
  tick() {
    this.refreshList(false);
    const now = this.loaded();
    const f = this.q(".now");
    if (f.value !== now) f.value = now || "(none)";
    if (this.shown === null) this.show(now);
  }
  show(name) {
    this.shown = name;
    const L = this.list(); const i = L.indexOf(name);
    this.q(".name").textContent = name ? short(name) : "(none)";
    this.q(".pos").textContent = i >= 0 ? `${i + 1} of ${L.length}` : `not in ComfyUI's model list (${L.length} models listed)`;
    this.fill(name);
  }
  async fill(name) {
    const key = name; this.shownKey = key;
    for (const [k] of ROWS) this.cell(k, "…");
    let d;
    try { d = await jget(`/freedom/ckptdesc/entry?ckpt=${encodeURIComponent(name)}`); } catch (e) { d = null; }
    if (this.shownKey !== key) return;                    // browsed on meanwhile
    if (!d || !d.ok) { for (const [k] of ROWS) this.cell(k, ""); return this.say("Could not read this model's description" + (d?.error ? ": " + d.error : ""), true); }
    for (const [k] of ROWS) this.cell(k, d[k] || "", d.extra?.[k]);
    // keep any message already showing (e.g. "Removed ..."); only warn when nothing is saved
    if (!d.exists) this.say(`No description saved for ${short(name)} yet - press EDIT, then SAVE.`, true);
  }
  // the row's own text, then its read-only lines (where it came from; the Civitai facts in "What it is") - the
  // read-only lines are never put in the EDIT box, so SAVE never writes them into the text (user, 2026-11-10)
  cell(k, text, extra) {
    const td = this.q(`td[data-k="${k}"]`); td.innerHTML = "<div></div>"; td.firstChild.textContent = text;
    if (extra) { const s = document.createElement("div"); s.className = "src"; s.textContent = extra; td.firstChild.append(s); }
    (this.vals || (this.vals = {}))[k] = text;
  }
  step(dir) {
    if (this.editing) { this.say("SAVE the description first - browsing would lose your edit.", true); return this.blink("table"); }
    const L = this.list(); if (!L.length) return this.say("ComfyUI lists no models.", true);
    let i = L.indexOf(this.shown);
    if (i < 0) i = dir > 0 ? -1 : L.length;
    const j = i + dir;
    if (j < 0) { this.say("This is the first model.", true); return this.blink(".name"); }
    if (j >= L.length) { this.say("This is the last model.", true); return this.blink(".name"); }
    this.say("");                                       // a fresh model: clear the old message
    this.show(L[j]);
  }
  edit() {
    if (!this.shown) { this.say("No model shown.", true); return this.blink(".name"); }
    if (this.editing) return this.say(`Already editing - press SAVE to keep it for ${short(this.shown)}.`);
    this.editing = true;
    for (const [k] of ROWS) {
      const td = this.q(`td[data-k="${k}"]`);
      const v = this.vals?.[k] ?? "";
      const text = v === "…" ? "" : v;
      const ta = document.createElement("textarea"); ta.value = text;
      td.innerHTML = ""; td.appendChild(ta);
    }
    this.q(".edit").classList.add("on");
    this.q("td textarea")?.focus();
    this.say(`Editing ${short(this.shown)}'s description - press SAVE to keep it.`);
  }
  async save() {
    if (!this.editing) { this.say("Nothing to save - press EDIT first.", true); return this.blink("table"); }
    const body = { ckpt: this.shown };
    for (const [k] of ROWS) body[k] = this.q(`td[data-k="${k}"] textarea`)?.value ?? "";
    let d;
    try { d = await jpost("/freedom/ckptdesc/save", body); } catch (e) { d = null; }
    if (!d || !d.ok) { this.say("Not saved: " + (d?.error || "ComfyUI gave no proper answer"), true); return this.blink("table"); }
    this.editing = false; this.q(".edit").classList.remove("on");
    for (const [k] of ROWS) this.cell(k, d[k] || "", d.extra?.[k]);
    this.say(`Saved ${short(this.shown)}'s description.`);
  }
  // "Add model" (user, 2026-10-03): the server does the work (model_adder.py); this shows its steps.
  async addModel() {
    const log = this.q(".addlog");
    if (this.adding) { log.classList.remove("blink"); void log.offsetWidth; log.classList.add("blink"); return; }
    let d;
    try { d = await jpost("/freedom/addmodel/start", {}); } catch (e) { d = null; }
    if (!d || !d.ok) { log.textContent = "Could not start: " + (d?.error || "ComfyUI gave no proper answer"); log.classList.add("err"); return; }
    this.adding = true; log.classList.remove("err");
    log.textContent = "Starting - a Windows file box opens on this PC (it may be behind this window).";
    const tick = async () => {
      let s;
      try { s = await jget("/freedom/addmodel/status"); } catch (e) { s = null; }
      if (s && s.steps) {
        log.innerHTML = "";
        for (const st of s.steps) {
          const line = document.createElement("div");
          line.textContent = (st.ok ? "✓ " : "✗ ") + st.text;
          if (!st.ok) line.className = "bad";
          log.append(line);
        }
        if (s.progress) { const p = document.createElement("div"); p.className = "prog"; p.textContent = "… " + s.progress; log.append(p); }
        log.scrollTop = log.scrollHeight;
      }
      if (s && s.state === "done") {
        this.adding = false;
        try { await app.refreshComboInNodes?.(); } catch (e) { /* the list refreshes on the next page load */ }
        this.show(this.shown);                            // the - / + list may have grown
        return;
      }
      setTimeout(tick, 1000);
    };
    setTimeout(tick, 800);
  }
  async load() {
    const name = this.shown;
    if (!name) { this.say("No model shown.", true); return this.blink(".name"); }
    if (!this.list().includes(name)) { this.say(`${short(name)} is not in ComfyUI's model list - not loaded.`, true); return this.blink(".name"); }
    if (name === this.loaded()) { this.say(`${short(name)} is already the loaded model.`); return this.blink(".now"); }
    this.w.value = name;
    try { this.w.callback?.(name); } catch (e) { /* no callback is fine */ }
    this.node.setDirtyCanvas?.(true, true);
    this.q(".now").value = name;
    this.blink(".now");
    // STEP 8b gets the model's default/preferred/commonly used picture size (user, 2026-11-08, Q127 = 1)
    const c = window.__freedomCanvas;
    const r = c ? await c.loadDefault(name) : { ok: false, problem: "the picture-size code is not loaded" };
    if (this.loaded() !== name) return;                       // another model was loaded meanwhile
    this.say(`Loaded ${short(name)} - the next Run uses it; 7e and the shelves follow it now. ` + (r.ok
      ? (r.substitute ? `${r.label} picture size: ${r.w} x ${r.h}, ComfyUI's own default (${short(name)}'s own size could not be determined).`
                      : `${r.label} picture size: ${r.w} x ${r.h}, its ${c.DEFAULT_WORDS} size.`)
      : `PROBLEM - the picture size was not set: ${r.problem}.`), !r.ok);
  }
}

function attach(node) {
  const w = (node.widgets || []).find((x) => x.name === "ckpt_name");
  if (!w) return;
  const p = new Picker(node, w);
  node.__f1c = p;
  // ComfyUI's own dropdown carries the value (saved, sent at Run) - just not drawn.
  w.type = "hidden"; w.options = w.options || {}; w.options.hidden = true; w.computeSize = () => [0, -4];
  const dw = node.addDOMWidget(PANEL, "div", p.el,
    { serialize: false, hideOnZoom: false, getMinHeight: () => Math.max(300, p.el.scrollHeight + 8) });
  dw.serialize = false;
  p.tick();
  node.setDirtyCanvas?.(true, true);
}

// --------------------------------------------------------------------------- //
// Website login popup (user, 2026-10-04). Shown ONLY when a website has answered "you must log in"
// while Add model runs (the server pauses the job - model_adder.py ask_login). Three ways forward:
// paste a key and go on, the less accurate way (only where one exists), or skip the step. The key is
// saved only on this PC (user/default/freedom_site_keys.json), never in the workflow.
// Written in middle school language for adults (user, 2026-10-04).
// --------------------------------------------------------------------------- //
let loginShown = null;
function loginCss() {
  if (document.getElementById("freedom-login-css")) return;
  const s = document.createElement("style");
  s.id = "freedom-login-css";
  s.textContent = `
    .flog-back { position: fixed; inset: 0; background: rgba(0,0,0,0.6); z-index: 100000;
                 display: flex; align-items: center; justify-content: center; }
    .flog { width: min(560px, 92vw); max-height: 88vh; overflow-y: auto; background: #1d2026; color: #e8e8e8;
            border: 2px solid #e0953a; border-radius: 8px; padding: 16px 18px; font: 14px/1.5 sans-serif; }
    .flog h3 { margin: 0 0 8px; color: #ffd9a8; font-size: 17px; }
    .flog p { margin: 6px 0; }
    .flog ol { margin: 4px 0 8px 20px; padding: 0; }
    .flog a { color: #8cc4ff; }
    .flog input { width: 100%; box-sizing: border-box; margin: 6px 0 2px; padding: 6px; font: 14px monospace;
                  background: #111; color: #eee; border: 1px solid #777; border-radius: 4px; }
    .flog .small { font-size: 12px; color: #aaa; }
    .flog .warn { color: #ffb4b4; }
    .flog .btns { display: flex; flex-direction: column; gap: 6px; margin-top: 12px; }
    .flog button { padding: 8px 10px; font: 14px sans-serif; border-radius: 5px; cursor: pointer;
                   border: 1px solid #666; background: #333; color: #eee; text-align: left; }
    .flog button.go { background: #1f7a33; border-color: #39b35a; color: #fff; font-weight: 700; }
    .flog button:hover { filter: brightness(1.15); }
    .flog .msg { color: #ffb4b4; min-height: 18px; font-size: 13px; }
    .flog .blink { animation: flogblink 0.33s ease-in-out 3; }
    @keyframes flogblink { 50% { outline: 3px solid #ffd479; background: #3a3215; } }`;
  document.head.appendChild(s);
}
function loginPopup(ask) {
  loginCss();
  const esc = (t) => String(t ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const back = document.createElement("div");
  back.className = "flog-back";
  const box = document.createElement("div");
  box.className = "flog";
  const site = esc(ask.site_name);
  box.innerHTML = `
    <h3>${site} login needed</h3>
    <p><b>${site}</b> needs to be accessed in order to <b>${esc(ask.activity)}</b>.</p>
    <p>You will need to log in to ${site} first before going forward. ComfyUI can't use the login in your
      web browser, so it needs a key (a password-like code) from your ${site} account:</p>
    <ol>${(ask.how || []).map((s) => `<li>${esc(s)}</li>`).join("")}</ol>
    <p class="small">Key page: <a href="${esc(ask.key_page)}" target="_blank" rel="noopener">${esc(ask.key_page)}</a></p>
    ${ask.has_key ? `<p class="warn">The ${site} key saved on this computer was not accepted. Paste a new one.</p>` : ""}
    <input class="key" type="password" placeholder="Paste your ${site} key here" autocomplete="off">
    <p class="small">The key is saved only on this computer, never inside the workflow.</p>
    <p>If you can't log in, ${ask.alternative ? `the process will use a less accurate way: <b>${esc(ask.alternative)}</b>, or ` : ""}you can skip this step entirely: ${esc(ask.skip_result)}.</p>
    <p class="small">What ${site} said: "${esc(ask.website_said)}"</p>
    <div class="btns">
      <button class="go">I'm logged in - use this key and go on</button>
      ${ask.alternative ? `<button class="alt">Use the less accurate way</button>` : ""}
      <button class="skip">Skip this step</button>
    </div>
    <div class="msg"></div>`;
  back.append(box);
  for (const ev of ["pointerdown", "wheel", "contextmenu", "keydown"]) back.addEventListener(ev, (e) => e.stopPropagation());
  document.body.append(back);
  const q = (s) => box.querySelector(s);
  const send = async (choice) => {
    const key = q(".key").value.trim();
    if (choice === "key" && !key) {                    // buttons are never disabled: the field blinks
      q(".msg").textContent = "Paste your key in the box first.";
      const k = q(".key"); k.classList.remove("blink"); void k.offsetWidth; k.classList.add("blink"); k.focus();
      return;
    }
    let d;
    try { d = await jpost("/freedom/addmodel/answer", { id: ask.id, choice, key }); } catch (e) { d = null; }
    if (!d || !d.ok) { q(".msg").textContent = d?.error || "ComfyUI gave no proper answer."; return; }
    back.remove();
  };
  q(".go").onclick = () => send("key");
  if (q(".alt")) q(".alt").onclick = () => send("alternative");
  q(".skip").onclick = () => send("skip");
  q(".key").focus();
  return back;
}
// The general choice popup (user, 2026-11-19): an Add job found an older version of the same model or LoRA and
// asks what to do. The server waits (model_versions.py ask_choice); the answer goes to the job's own answer route.
// Also used by Add LoRA (lora_stack.js calls window.freedomChoicePopup).
function choicePopup(ask, answerUrl) {
  loginCss();
  const esc = (t) => String(t ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const back = document.createElement("div");
  back.className = "flog-back";
  const box = document.createElement("div");
  box.className = "flog";
  box.innerHTML = `<h3>${esc(ask.title)}</h3>${(ask.paragraphs || []).map((p) => `<p>${esc(p)}</p>`).join("")}
    <div class="btns">${(ask.options || []).map((o, i) =>
      `<button data-k="${esc(o.key)}" class="${i === 0 ? "go" : ""}">${esc(o.label)}</button>`).join("")}</div>
    <p class="small">With no answer in 15 minutes nothing is removed.</p><div class="msg"></div>`;
  back.append(box);
  for (const ev of ["pointerdown", "wheel", "contextmenu", "keydown"]) back.addEventListener(ev, (e) => e.stopPropagation());
  document.body.append(back);
  for (const b of box.querySelectorAll("button[data-k]")) {
    b.onclick = async () => {
      let d;
      try { d = await jpost(answerUrl, { id: ask.id, choice: b.dataset.k }); } catch (e) { d = null; }
      if (!d || !d.ok) { box.querySelector(".msg").textContent = d?.error || "ComfyUI gave no proper answer."; return; }
      back.remove();
    };
  }
  return back;
}
window.freedomChoicePopup = choicePopup;
async function loginWatch() {
  let s;
  try { s = await jget("/freedom/addmodel/status"); } catch (e) { return; }
  const ask = s && s.state === "waiting" ? s.ask : null;
  if (ask && (!loginShown || loginShown.id !== ask.id)) {
    loginShown?.el?.remove();
    loginShown = { id: ask.id, el: ask.kind === "choice" ? choicePopup(ask, "/freedom/addmodel/answer") : loginPopup(ask) };
  } else if (!ask && loginShown) {                    // answered elsewhere, or the wait ran out
    loginShown.el?.remove();
    loginShown = null;
  }
}

app.registerExtension({
  name: "freedom.checkpoint_picker",
  async setup() {
    css();
    setInterval(loginWatch, 2000);
    setInterval(() => {
      for (const n of app.graph?._nodes || []) {
        if (n.comfyClass !== "CheckpointLoaderSimple" || !/^(?:STEP )?1[a-z]\b/.test(String(n.title || ""))) continue;
        if (!n.__f1c) attach(n);
        else n.__f1c.tick();
      }
    }, 700);
  },
});
