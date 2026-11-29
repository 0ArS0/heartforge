"""Builds the client resource pack "Heartforge - Ajustes.zip" (compatibility fixes between packs + Portuguese texts).

Contents:
 - Visual Effects+: its Polytone "clouds_shader" option defaults to VANILLA (its fake post-effect clouds ignored every
   other cloud setting).
 - NeoOrigins and its addons in Portuguese for everyone: the official neoorigins pt_br plus our translation of the
   keys it lacks and of the addons (Classes ISS, Backgrounds, More Backgrounds, Fantasy). Written to BOTH en_us and
   pt_br, so the origin screens match the rest of the pack (quests, items) whatever the game language is.
usage: python make_ajustes_pack.py [output.zip]
"""
from hfpaths import HF_ATL, HF_HERE, HF_INSTANCE, HF_SCRATCH
import json, os, sys, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
LANG = os.path.join(HERE, 'ajustes_pack', 'lang')
VE = (HF_INSTANCE + 'resourcepacks/Visual Effects+.zip')
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'build', 'Heartforge - Ajustes.zip')
os.makedirs(os.path.dirname(out), exist_ok=True)

files = {}
clouds = json.loads(zipfile.ZipFile(VE).read('assets/davidparticles/polytone/config_entries/clouds_shader.json').decode('utf8'))
clouds['default_value'] = '\u00a7cVANILLA'
for k in clouds.get('presets', {}):
    clouds['presets'][k] = '\u00a7cVANILLA'
files['assets/davidparticles/polytone/config_entries/clouds_shader.json'] = clouds

for ns in ('neoorigins', 'origins_backgrounds', 'origins_backgrounds_two', 'origins_classes_iss', 'origins_fantasy',
           'comamigos_balance'):
    merged = {}
    off = os.path.join(LANG, f'{ns}.official_pt.json')
    if os.path.exists(off):
        merged.update(json.load(open(off, encoding='utf8')))
    pt = os.path.join(LANG, f'{ns}.pt.json')
    if os.path.exists(pt):
        merged.update(json.load(open(pt, encoding='utf8')))
    # concise race texts for the origin panels (rewritten 2026-11-12); win over everything above and over the mod's own lang
    concise = os.path.join(LANG, f'{ns}.concise.json')
    if os.path.exists(concise):
        merged.update(json.load(open(concise, encoding='utf8')))
    if not merged:
        continue
    for loc in ('en_us', 'pt_br'):
        files[f'assets/{ns}/lang/{loc}.json'] = merged

# Lootr speaks in the world's voice (and never announces its own conversions).
LOOTR = {
    "lootr.message.emergency_conversion": "",
    "lootr.message.cannot_break": "Uma força antiga protege este baú: ele não pode ser quebrado.",
    "lootr.message.cannot_break_sneak": "Uma força antiga protege este baú: ele não pode ser quebrado.",
    "lootr.message.should_sneak": "Quebrar isto roubaria o saque de quem ainda não passou por aqui.",
    "lootr.message.should_sneak2": "Agache-se se quiser quebrá-lo mesmo assim.",
    "lootr.message.cart_should_sneak": "Destruir isto roubaria o saque de quem ainda não passou por aqui.",
    "lootr.message.cart_should_sneak2": "Agache-se se quiser destruí-lo mesmo assim.",
    "lootr.message.cannot_insert": "Esta moldura guarda o que é dela; não aceita outra coisa.",
    "lootr.message.invalid_table": "",
}
for loc in ('en_us', 'pt_br'):
    files[f'assets/lootr/lang/{loc}.json'] = LOOTR

# 3D item models that set light_emission on every element: with shaders (BSL, Photon...) the held item turns into a
# giant glowing ball in its own colour (bloom). Same models, emission removed. Base assets only (1.21.1 ignores the
# 1.21.5+ overlay folders).
RP = (HF_INSTANCE + 'resourcepacks/')
EMISSIVE_PACKS = ['Just 3D Potions 1.2.zip', 'Fresh Food.zip', 'Fresh Music Discs.zip', 'Fresh Flowers and Plants.zip',
                  '§aBetter Fresher 3D Books v1.5.1.zip', "§6Bray's Bow & Arrows v1.2.2.zip"]
fixed = 0
for pk in EMISSIVE_PACKS:
    path = os.path.join(RP, pk)
    if not os.path.exists(path):
        print('missing pack', pk)
        continue
    pz = zipfile.ZipFile(path)
    for n in pz.namelist():
        if not (n.startswith('assets/') and '/models/item/' in n and n.endswith('.json')):
            continue
        try:
            d = json.loads(pz.read(n).decode('utf8', 'ignore'))
        except Exception:
            continue
        els = d.get('elements', []) if isinstance(d, dict) else []
        if not any(isinstance(e, dict) and e.get('light_emission', 0) for e in els):
            continue
        for e in els:
            if isinstance(e, dict):
                e.pop('light_emission', None)
        files[n] = d
        fixed += 1
print('emissive item models neutralised:', fixed)

# Torches: Resprited replaces the torch MODELS (3D templates) while Brush & Juice, higher in the list, replaces the torch
# TEXTURES with the vanilla layout; the Resprited model then samples transparent pixels and placed torches vanish.
# Ship the Resprited models together with the Resprited textures they were drawn for, so they always match.
raw = {}
RS = os.path.join(RP, 'Resprited.zip')
if os.path.exists(RS):
    rz = zipfile.ZipFile(RS)
    for n in rz.namelist():
        if n.startswith('assets/minecraft/models/block/template_') and 'torch' in n:
            raw[n] = rz.read(n)
        if n.startswith('assets/minecraft/textures/block/') and n.split('/')[-1] in (
                'torch.png', 'soul_torch.png', 'redstone_torch.png', 'redstone_torch_off.png'):
            raw[n] = rz.read(n)
    files['assets/minecraft/models/block/redstone_wall_torch_off.json'] = {
        "parent": "minecraft:block/template_redstone_torch_wall", "textures": {"torch": "minecraft:block/redstone_torch_off"}}
    print('torch fix files:', len(raw) + 1)

with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('pack.mcmeta', json.dumps({"pack": {"pack_format": 34, "supported_formats": [34, 34],
                                                    "description": "\u00a76Heartforge\u00a77: ajustes de compatibilidade e textos em português"}},
                                         ensure_ascii=False, indent=2))
    for path, data in files.items():
        z.writestr(path, json.dumps(data, ensure_ascii=False, indent=1))
    for path, data in raw.items():
        z.writestr(path, data)
print(out, len(files), 'files')
