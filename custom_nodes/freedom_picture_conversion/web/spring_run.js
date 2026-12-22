// ==========================================================================
// FREEDOM SYSTEM - Group 13 "Copy-from-to Illustrations": one press of Run makes a picture in the copy-to folder for
// every picture of the copy-from folder (2026-11-23, ../sansclothes.py; first used for the spring set, hence the code
// names).
//
// When Run is pressed while box 2a is on copy_from_to_illustrations (2026-12-05), this asks the server how many pictures are left (/freedom/spring/start) and queues that many jobs at once -
// ComfyUI's own batch count, as if it had been typed next to Run. Each job saves its own picture, so a stopped run
// goes on at the next Run. Some spare jobs are queued too, for pictures whose first try is refused. Before anything is queued the server checks what a person can get wrong: an empty spring
// clothes box, a missing folder. Then nothing is queued and a message says what to do.
// A batch count typed by hand (more than 1) is left as it is. Any other Run is untouched.
// The phone page queues its own way: there one press makes one picture.
// ==========================================================================
import { app } from "../../scripts/app.js";
import { wordBox } from "./word_boxes.js";

function find(type) {
  return (app.graph?._nodes || []).find((n) => n.comfyClass === type || n.type === type);
}
function val(node, name) {
  return node?.widgets?.find((w) => w.name === name)?.value;
}
function say(detail, severity = "info") {
  try {
    app.extensionManager?.toast?.add({ severity, summary: "Copy-from-to Illustrations", detail, life: severity === "info" ? 8000 : 20000 });
  } catch (e) { /* no toast */ }
  console.log(`[Freedom spring] ${detail}`);
}

app.registerExtension({
  name: "freedom.picture_conversion.spring_run",
  setup() {
    const orig = app.queuePrompt.bind(app);
    app.queuePrompt = async function (number, batchCount = 1, ...rest) {
      const src = find("FreedomSpringSource");
      const face = find("FreedomFaceSource");
      const spring = src && src.mode === 0 && val(face, "mode") === "copy_from_to_illustrations";
      if (!spring || batchCount !== 1) return orig(number, batchCount, ...rest);
      let r;
      try {
        const words = {};
        for (const g of ["Monika", "Sayori", "Natsuki", "Yuri"]) words[g.toLowerCase()] = wordBox(`spring_${g}`).get();
        r = await fetch("/freedom/spring/start", {
          method: "POST", headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            source_folder: val(src, "source_folder"), dest_folder: val(src, "dest_folder"),
            copy_from_photo: val(src, "copy_from_photo") || "",
            batch_whole_folder: val(src, "batch_whole_folder"), words,
            words_only_test: !!val(src, "words_only_test"),
            write_over: !!val(src, "write_over"),
          }),
        }).then((x) => x.json());
      } catch (e) {
        console.warn("[Freedom spring] could not count the pictures left; one job is queued", e);
        return orig(number, batchCount, ...rest);
      }
      if (!r.ok) { say(r.error, "error"); return false; }
      if (r.left === 0) {
        say("Nothing to make: every picture is already in the copy to folder. Nothing is written over; to make one again, take it out of that folder first.", "warn");
        return false;
      }
      // spare jobs: a picture whose try is refused (grain, white flecks, an extra hand) is tried again by a later job of
      // this same Run, up to 3 tries. A spare job that finds nothing left does nothing and takes a moment.
      // the words-only test never refuses or makes a picture again, so it needs no spare job: exactly one job
      const wordsOnly = !!val(src, "words_only_test");
      const spare = wordsOnly ? 0 : Math.min(r.left, Math.max(2, Math.round(r.left * 0.1)));
      say(`${r.left} picture${r.left === 1 ? "" : "s"} queued, one job each, plus ${spare} spare job${spare === 1 ? "" : "s"} `
        + `for pictures that have to be tried again. Each picture is saved as soon as it is made. Afterwards, `
        + `logs\\ddlc_spring\\needs_a_look.txt lists any picture you should look at yourself.`);
      return orig(number, r.left + spare, ...rest);
    };
  },
});
