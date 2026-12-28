"""Builds Heartforge-Jogadores.zip (CurseForge-format modpack, everything in overrides) and Heartforge-Servidor.zip."""
import json, os, zipfile

HERE = os.path.dirname(os.path.abspath(__file__)).replace(chr(92), '/') + '/'
ROOT = os.path.abspath(HERE + '../..').replace(chr(92), '/') + '/'
ATL = (os.environ.get('HEARTFORGE_ATLAUNCHER') or os.path.join(os.environ.get('APPDATA', ''), 'ATLauncher')).replace(chr(92), '/').rstrip('/') + '/'
I = (os.environ.get('HEARTFORGE_INSTANCE') or ATL + 'instances/HeartForge1121').replace(chr(92), '/').rstrip('/') + '/'
OUT = ROOT + 'Heartforge-export/'
SERVER_LIST = ROOT + 'servidor-1.21.1-mods.txt'
SKIP_FILES = {'resourceful-config-web.json', 'teclas_aplicadas.txt', 'lembranca.txt', 'medidor.txt'}  # holds a web-editor password
SKIP_DIRS = {'cache', 'search_index'}
# single-player LOD generator (and its dependency): on the server, LOD Server Support streams the far terrain instead
CLIENT_SKIP_PREFIX = ('Voxy World Gen', 'better_modlist')
# jars downloaded for the pack but not yet copied into the instance (the game may be running): taken from here
EXTRA_DIR = HERE + 'extras/jars/'
EXTRA = {f: EXTRA_DIR + f for f in os.listdir(EXTRA_DIR) if f.endswith('.jar')} if os.path.isdir(EXTRA_DIR) else {}
os.makedirs(OUT, exist_ok=True)


def add_tree(z, src, arc):
    for root, dirs, files in os.walk(src):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            if f in SKIP_FILES or '.bak' in f:
                continue
            p = os.path.join(root, f)
            z.write(p, arc + '/' + os.path.relpath(p, src).replace(os.sep, '/'))


def store(z, path, arc):
    z.write(path, arc, compress_type=zipfile.ZIP_STORED if path.endswith(('.jar', '.zip', '.png')) else zipfile.ZIP_DEFLATED)


# ---------- players ----------
RAM = 8192
manifest = {
    'minecraft': {'version': '1.21.1', 'modLoaders': [{'id': 'neoforge-21.1.265', 'primary': True}], 'recommendedRam': RAM},
    'manifestType': 'minecraftModpack', 'manifestVersion': 1,
    'name': 'Heartforge', 'version': '1.0.0', 'author': 'Heartforge', 'files': [], 'overrides': 'overrides',
}
with zipfile.ZipFile(OUT + 'Heartforge-Jogadores.zip', 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    z.writestr('manifest.json', json.dumps(manifest, indent=2))
    for f in sorted(os.listdir(I + 'mods')):
        if f.endswith('.jar') and not f.startswith(CLIENT_SKIP_PREFIX):
            store(z, I + 'mods/' + f, 'overrides/mods/' + f)
    for f, path in sorted(EXTRA.items()):
        if not os.path.exists(I + 'mods/' + f):
            store(z, path, 'overrides/mods/' + f)
    for d in ('resourcepacks', 'shaderpacks'):
        for f in sorted(os.listdir(I + d)):
            p = I + d + '/' + f
            if os.path.isfile(p):
                store(z, p, f'overrides/{d}/{f}')
    add_tree(z, I + 'config', 'overrides/config')
    add_tree(z, I + 'defaultconfigs', 'overrides/defaultconfigs')
    for f in ('options.txt', 'emi.json', 'packwiz-installer-bootstrap.jar'):
        if os.path.exists(I + f):
            z.write(I + f, 'overrides/' + f)

# ---------- server ----------
names, _sec = [], None          # the server section of servidor-1.21.1-mods.txt is the one list of server mods
for _l in open(SERVER_LIST, encoding='utf8'):
    _l = _l.strip()
    if _l.startswith('Mods do SERVIDOR'):
        _sec = 'server'
    elif _l.startswith('NAO colocar'):
        _sec = 'client'
    elif _sec == 'server' and _l.endswith('.jar'):
        names.append(_l)
names.sort()
missing = [n for n in names if not os.path.exists(I + 'mods/' + n) and n not in EXTRA]
props = r"""motd=\u00A76\u00A7l\u2726 HEARTFORGE \u2726 \u00A7r\u00A77RPG medieval e steampunk\n\u00A7eForjem os Cora\u00E7\u00F5es\u00A77, ven\u00E7am os 8 tiers
online-mode=true
difficulty=normal
allow-flight=true
spawn-protection=0
view-distance=8
simulation-distance=8
max-players=10
level-seed=__SEED__
enable-command-block=false
"""
# the world seed stays out of the repository: extras/seed.txt (ignored by git), empty = random seed
_seed = open(HERE + 'extras/seed.txt').read().strip() if os.path.exists(HERE + 'extras/seed.txt') else ''
props = props.replace('__SEED__', _seed)
with zipfile.ZipFile(OUT + 'Heartforge-Servidor.zip', 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for n in names:
        if n not in missing:
            store(z, I + 'mods/' + n if os.path.exists(I + 'mods/' + n) else EXTRA[n], 'mods/' + n)
    add_tree(z, I + 'config', 'config')
    add_tree(z, I + 'defaultconfigs', 'defaultconfigs')
    LSS_CFG = HERE + 'extras/lss-server-config.yaml'
    if not os.path.exists(I + 'config/lss-server-config.yaml') and os.path.exists(LSS_CFG):
        z.write(LSS_CFG, 'config/lss-server-config.yaml')
    z.writestr('server.properties', props)
    ICON = HERE + 'extras/server-icon.png'
    if os.path.exists(ICON):
        z.write(ICON, 'server-icon.png')

for f in os.listdir(OUT):
    print(f, round(os.path.getsize(OUT + f) / 1e6), 'MB')
print('server jars', len(names) - len(missing), 'missing', missing)
