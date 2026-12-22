"""Freedom_SDXL_v05, STEP 12 new fashion set: adds box 12dx "Nude add-on" (LoraLoaderModelOnly with the nude add-on
for Qwen-Image 2.1, f23gg/NSFW-LORA-Qwen-Image-2.1, strength 1.0) between the editor 12dw (UNETLoader) and its cache,
and puts the add-on's trigger word "nsfw_qwen_lora." at the start of the shared ending in 12dv's words (user,
2026-11-27, Q195 = 1: Qwen 2.1 with the nude add-on; the short test held every pose and gave each woman her own
body). The cache, word reader and VAE move down to make room; the boxes after the new one are re-lettered in order
(12dx-12ed become 12dy-12ee). Run once with ComfyUI's Python while no tab saves the workflow; back the file up first
(_backups/step12_nude_redo_2026-11-26/Freedom_SDXL_v05_before_nude_addon.json)."""
import json, re
P = 'F:/Apps/freedom_system/REPO_comfyUI/user/default/workflows/Freedom_SDXL_v05.json'
LORA = 'qwen_image_2.1' + chr(92) + 'NSFW_Qwen_Lora_qwen_image_2.1.safetensors'
TRIGGER = 'nsfw_qwen_lora. '
w = json.load(open(P, encoding='utf-8'))
N = {n['id']: n for n in w['nodes']}
unet, cache = N[270], N[271]
assert unet['type'] == 'UNETLoader' and cache['type'] == 'QwenImage21Cache'
assert not any(n['type'] == 'LoraLoaderModelOnly' and n.get('properties', {}).get('freedom_ddlc_role') == 'spring_addon'
               for n in w['nodes'])
# re-letter: every box of the new fashion set from 12dx on moves one letter on
ORDER = ['dx', 'dy', 'dz', 'ea', 'eb', 'ec', 'ed', 'ee']
for n in w['nodes']:
    t = n.get('title') or ''
    m = re.match(r'STEP 12(d[x-z]|e[a-d])  ', t)
    if m and n['pos'][1] >= 20000:
        n['title'] = 'STEP 12' + ORDER[ORDER.index(m.group(1)) + 1] + t[len('STEP 12') + 2:]
# room under the editor: the cache, word reader and VAE move down 350
for i in (271, 272, 273):
    N[i]['pos'] = [N[i]['pos'][0], N[i]['pos'][1] + 350]
nid = w['last_node_id'] + 1
link = [l for l in w['links'] if l[1] == 270 and l[3] == 271][0]       # editor -> cache
w['last_link_id'] += 1
new_link = w['last_link_id']
link[3], link[4] = nid, 0                                              # editor -> add-on
w['links'].append([new_link, nid, 0, 271, 0, 'MODEL'])                 # add-on -> cache
cache['inputs'][0]['link'] = new_link
box = {'id': nid, 'type': 'LoraLoaderModelOnly', 'pos': [3850, 22600], 'size': [700, 300], 'flags': {},
       'order': unet['order'], 'mode': 0,
       'inputs': [{'localized_name': 'model', 'name': 'model', 'type': 'MODEL', 'link': link[0]},
                  {'localized_name': 'lora_name', 'name': 'lora_name', 'type': 'COMBO', 'widget': {'name': 'lora_name'},
                   'link': None},
                  {'localized_name': 'strength_model', 'name': 'strength_model', 'type': 'FLOAT',
                   'widget': {'name': 'strength_model'}, 'link': None}],
       'outputs': [{'localized_name': 'MODEL', 'name': 'MODEL', 'type': 'MODEL', 'links': [new_link]}],
       'title': 'STEP 12dx  -  LoraLoaderModelOnly  -  Nude add-on for the editor (lets Qwen 2.1 paint bare bodies; '
                'trigger word nsfw_qwen_lora)',
       'properties': {'Node name for S&R': 'LoraLoaderModelOnly', 'freedom_ddlc_role': 'spring_addon'},
       'widgets_values': [LORA, 1.0], 'widgets_values_named': {'lora_name': LORA, 'strength_model': 1.0},
       'color': unet.get('color'), 'bgcolor': unet.get('bgcolor')}
box = {k: v for k, v in box.items() if v is not None}
w['nodes'].append(box)
w['last_node_id'] = nid
words = N[287]['widgets_values']
if not words[4].startswith(TRIGGER):
    words[4] = TRIGGER + words[4]
raw = open(P, encoding='utf-8', newline='').read()
out = json.dumps(w, ensure_ascii=False, separators=(',', ':')) if '\n' not in raw.strip() else json.dumps(w, indent=2, ensure_ascii=False)
open(P, 'w', encoding='utf-8', newline='').write(out)
print('box', nid, 'links', link[0], new_link)
for n in sorted(w['nodes'], key=lambda n: n['pos'][1] * 10 + n['pos'][0]):
    if n['pos'][1] >= 20000 and 3800 <= n['pos'][0] <= 7000: print(n['id'], n['pos'], n['title'][:60])
