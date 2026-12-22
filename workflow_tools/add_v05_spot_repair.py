"""Freedom_SDXL_v05, STEP 12: gives the save box (12ee, FreedomSpringSave) the painter and its word reader, so it can
repair a small place by repainting it before a picture is made again (user, 2026-11-25/26: "Try repairs first before
regeneration"). Links: STEP 12dy editor cache (MODEL) -> repair_model, STEP 12dz word reader (CLIP) -> repair_clip.
Backup: _backups/step12_nude_redo_2026-11-26/Freedom_SDXL_v05_before_spot_repair.json"""
import json
P = 'F:/Apps/freedom_system/REPO_comfyUI/user/default/workflows/Freedom_SDXL_v05.json'
raw = open(P, encoding='utf-8', newline='').read()
w = json.loads(raw)
N = {n['id']: n for n in w['nodes']}
save, cache, clip = N[282], N[271], N[272]
assert save['type'] == 'FreedomSpringSave' and cache['type'] == 'QwenImage21Cache' and clip['type'] == 'CLIPLoader'
assert not any(i['name'] in ('repair_model', 'repair_clip') for i in save['inputs']), 'already wired'
nxt = w['last_link_id']
for name, typ, src in (('repair_model', 'MODEL', cache), ('repair_clip', 'CLIP', clip)):
    nxt += 1
    slot = len(save['inputs'])
    save['inputs'].append({'localized_name': name, 'name': name, 'type': typ, 'shape': 7, 'link': nxt})
    src['outputs'][0]['links'].append(nxt)
    w['links'].append([nxt, src['id'], 0, save['id'], slot, typ])
w['last_link_id'] = nxt
out = json.dumps(w, ensure_ascii=False, separators=(',', ':')) if '\n' not in raw.strip() else json.dumps(w, indent=2, ensure_ascii=False)
open(P, 'w', encoding='utf-8', newline='').write(out)
print('wired: links', nxt - 1, nxt)
