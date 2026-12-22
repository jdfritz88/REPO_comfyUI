"""Opens Freedom_SDXL_v05.json in a hidden browser on the running ComfyUI (as start_comfyui_update.py's page check
does) and reports: boxes the page doesn't know, page errors, whether STEP 12 turns into a job (graphToPrompt,
nothing is queued), and a picture of STEP 12. Written for the DDLC lifelike build, 2026-11-16.
Run with ComfyUI's Python:  check_v05_opens.py
"""
import json
import os
import sys

from playwright.sync_api import sync_playwright

TOPIC = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_lifelike_2026-11-16"
URL = "http://127.0.0.1:8188"

JS = """async () => {
  const r = await fetch('/api/userdata/' + encodeURIComponent('workflows/Freedom_SDXL_v05.json'));
  if (!r.ok) return {error: 'HTTP ' + r.status};
  await window.app.loadGraphData(await r.json());
  await new Promise(res => setTimeout(res, 5000));
  const reg = window.LiteGraph.registered_node_types || {};
  const nodes = window.app.graph._nodes || [];
  const s12 = nodes.filter(n => /^(?:STEP )?12[a-z]/.test(n.title || ''));
  const p = await window.app.graphToPrompt();
  const out = p.output || {};
  const s12ids = new Set(s12.map(n => String(n.id)));
  const inJob = Object.keys(out).filter(k => s12ids.has(k));
  const grp = (window.app.graph._groups || []).find(g => /^(?:Group|STEP) 12 /.test(g.title));
  if (grp) {
    const c = window.app.canvas;
    c.ds.scale = 0.28;
    c.ds.offset = [-grp._bounding[0] + 20, -grp._bounding[1] + 20];
    c.setDirty(true, true);
  }
  await new Promise(res => setTimeout(res, 1500));
  const save = s12.find(n => n.type === 'SaveImage');
  const enc = s12.find(n => n.type === 'TextEncodeQwenImageEditPlus' && n.inputs.some(i => i.name === 'prompt' && i.link));
  return {nodes: nodes.length, step12: s12.length, missing: [...new Set(nodes.filter(n => !reg[n.type]).map(n => n.type))],
          step12_in_job: inJob.length, step12_bypassed_or_notes: s12.length - inJob.length,
          save_job: save ? out[String(save.id)] : null,
          prompt_input: enc ? JSON.stringify(out[String(enc.id)] && out[String(enc.id)].inputs.prompt) : null};
}"""


def main():
    errs = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_page(viewport={"width": 1800, "height": 1000})
        page.on("pageerror", lambda e: errs.append("page error: " + str(e)))
        page.on("console", lambda m: m.type == "error" and not m.text.startswith("Failed to load resource") and errs.append(m.text))
        page.goto(URL + "/", timeout=180000)
        page.wait_for_function("() => !!(window.app && window.app.graph && window.LiteGraph)", timeout=180000)
        page.wait_for_timeout(4000)
        info = page.evaluate(JS)
        page.screenshot(path=os.path.join(TOPIC, "v05_step12_page.png"))
        b.close()
    info["page_errors"] = errs[:20]
    with open(os.path.join(TOPIC, "v05_opens_check.json"), "w", encoding="utf-8") as f:
        json.dump(info, f, indent=2)
    print(json.dumps(info, indent=2)[:3000])


if __name__ == "__main__":
    main()
