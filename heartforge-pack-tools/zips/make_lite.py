"""Builds Heartforge-Jogadores-LITE.zip: same gameplay, shaders (on, Complementary) + Voxy, no other heavy visual mods, light graphics defaults."""
import json, os, re, zipfile

HERE = os.path.dirname(os.path.abspath(__file__)).replace(chr(92), '/') + '/'
ROOT = os.path.abspath(HERE + '../..').replace(chr(92), '/') + '/'
ATL = (os.environ.get('HEARTFORGE_ATLAUNCHER') or os.path.join(os.environ.get('APPDATA', ''), 'ATLauncher')).replace(chr(92), '/').rstrip('/') + '/'
I = (os.environ.get('HEARTFORGE_INSTANCE') or ATL + 'instances/HeartForge1121').replace(chr(92), '/').rstrip('/') + '/'
OUT = ROOT + 'Heartforge-export/'
L = ATL + 'instances/HeartforgeLite/'   # the user's tuned LITE: configs/options/shaders come from here
if not os.path.isdir(L):                  # no such instance on this machine: the light pack as published holds the same files
    L = ROOT + 'heartforge-pack-lite/'
KEPT = list(dict.fromkeys(open(os.path.join(HERE, 'lite_kept.txt')).read().split('\n')))   # a name listed twice went twice into the zip
SKIP_FILES = {'resourceful-config-web.json', 'sodium-fingerprint.json', 'teclas_aplicadas.txt', 'lembranca.txt', 'medidor.txt'}
SKIP_DIRS = {'cache', 'search_index'}
PACKS = ['FA+Player-v1.1.zip', 'FA+Player_Expressions-v1.2.zip', 'Heartforge Racas.zip', 'Icons v.1.14.zip', 'Refined Buckets 3.0.zip', 'Shiny Hearts.zip', 'Tears & Cheers 1.3 - Panorama.zip',
         'Gentler Weather Sounds 2.3.0.zip', 'Heartforge - Ajustes.zip']
# light shader packs (Iris is in the kept mods); ON by default, Complementary preselected - turn on in Video Settings
SHADERS = ['ComplementaryReimagined_r5.9.3.zip', "Sildur's Enhanced Default v1.171 Fast.zip", 'I Like Vanilla v1.5.0b.zip',
           'VanillaPlus_v3.3.zip', 'BSLClassic_v10.0.zip', 'BSLClassic_v10.0.zip.txt']
OPTIONS = {
    'renderDistance': '8', 'simulationDistance': '6', 'graphicsMode': '0', 'particles': '1', 'biomeBlendRadius': '0',
    'mipmapLevels': '2', 'entityDistanceScaling': '0.75', 'maxFps': '120', 'entityShadows': 'false',
    'renderClouds': '"false"',
    'resourcePacks': json.dumps(['vanilla', 'mod_resources', 'fabric', 'moonlight:merged_pack', 'generated/fragmentum_layer',
                                 'obscure_tooltips/packs/vibrant_tooltips', 'black_icons'] + ['file/' + p for p in PACKS],
                                ensure_ascii=True, separators=(',', ':')),
    'incompatibleResourcePacks': '[]',
}


def options_txt():
    out = []
    for line in open(I + 'options.txt', encoding='utf8').read().splitlines():
        k = line.split(':', 1)[0]
        out.append(f'{k}:{OPTIONS[k]}' if k in OPTIONS else line)
    return '\n'.join(out) + '\n'


def sodium_json():
    d = json.load(open(I + 'config/sodium-options.json', encoding='utf8'))
    d['quality']['weather_quality'] = 'FAST'
    d['quality']['leaves_quality'] = 'FAST'
    return json.dumps(d, indent=2)


def iris_props():
    out = []
    for line in open(I + 'config/iris.properties', encoding='utf8').read().splitlines():
        if line.startswith('enableShaders='):
            line = 'enableShaders=true'
        elif line.startswith('shaderPack='):
            line = 'shaderPack=ComplementaryReimagined_r5.9.3.zip'
        out.append(line)
    return chr(10).join(out) + chr(10)


def user_options():
    """The user's LITE options.txt, with the player-animation packs added if missing (above the vanilla base)."""
    out = []
    for line in open(L + 'options.txt', encoding='utf8').read().splitlines():
        if line.startswith('resourcePacks:'):
            packs = json.loads(line.split(':', 1)[1])
            for p in ('file/FA+Player-v1.1.zip', 'file/FA+Player_Expressions-v1.2.zip', 'file/Heartforge Racas.zip'):
                if p not in packs:
                    packs.insert(packs.index('file/Icons v.1.14.zip') if 'file/Icons v.1.14.zip' in packs else len(packs), p)
            line = 'resourcePacks:' + json.dumps(packs, ensure_ascii=True, separators=(',', ':'))
        out.append(line)
    return chr(10).join(out) + chr(10)


MAIN_ONLY = {'bettervillage_1.properties', 'biomeswevegone/world_generation.json', 'libraryferret_1.properties',
             'map_atlases-client.toml', 'map_atlases-common.toml', 'detailarmorbar.json',            # atlas without minimap/coords (pack rule)
             'heartforge/teclas.txt'}                                                               # the pack's default controls (KeyDefaults)
RAM = 8192
manifest = {
    'minecraft': {'version': '1.21.1', 'modLoaders': [{'id': 'neoforge-21.1.265', 'primary': True}], 'recommendedRam': RAM},
    'manifestType': 'minecraftModpack', 'manifestVersion': 1,
    'name': 'Heartforge Lite', 'version': '1.0.0', 'author': 'Heartforge', 'files': [], 'overrides': 'overrides',
}
with zipfile.ZipFile(OUT + 'Heartforge-Jogadores-LITE.zip', 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    z.writestr('manifest.json', json.dumps(manifest, indent=2))
    EXTRA_DIR = os.path.join(HERE, 'extras', 'jars')   # jars not yet copied into the instance (game running)
    for f in KEPT:
        src = I + 'mods/' + f if os.path.exists(I + 'mods/' + f) else os.path.join(EXTRA_DIR, f)
        z.write(src, 'overrides/mods/' + f, compress_type=zipfile.ZIP_STORED)
    for p in PACKS:
        z.write(I + 'resourcepacks/' + p, 'overrides/resourcepacks/' + p, compress_type=zipfile.ZIP_STORED)
    for p in sorted(os.listdir(L + 'shaderpacks')):
        if os.path.isfile(L + 'shaderpacks/' + p):
            z.write(L + 'shaderpacks/' + p, 'overrides/shaderpacks/' + p, compress_type=zipfile.ZIP_STORED)
    for root, dirs, files in os.walk(L + 'config'):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            if f in SKIP_FILES or '.bak' in f:
                continue
            p = os.path.join(root, f)
            rel = os.path.relpath(p, L + 'config').replace(os.sep, '/')
            if rel in MAIN_ONLY and os.path.exists(I + 'config/' + rel):
                p = I + 'config/' + rel                 # gameplay / worldgen: always the pack's own values
            z.write(p, 'overrides/config/' + rel)
    for rel in sorted(MAIN_ONLY):                                    # the ones the light pack did not have yet
        if os.path.exists(I + 'config/' + rel) and 'overrides/config/' + rel not in z.namelist():
            z.write(I + 'config/' + rel, 'overrides/config/' + rel)
    for root, dirs, files in os.walk(I + 'defaultconfigs'):
        for f in files:
            p = os.path.join(root, f)
            z.write(p, 'overrides/defaultconfigs/' + os.path.relpath(p, I + 'defaultconfigs').replace(os.sep, '/'))
    z.writestr('overrides/options.txt', user_options())
    z.write(I + 'emi.json', 'overrides/emi.json')
    # the updater: publish-lite.sh publishes these same files as the light pack (ramo lite)
    z.write(I + 'packwiz-installer-bootstrap.jar', 'overrides/packwiz-installer-bootstrap.jar', compress_type=zipfile.ZIP_STORED)

print(round(os.path.getsize(OUT + 'Heartforge-Jogadores-LITE.zip') / 1e6), 'MB,', len(KEPT), 'mods')
