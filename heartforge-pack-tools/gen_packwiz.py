"""Builds the packwiz pack (auto-update for the friends' ATLauncher instances) from the ATLauncher instance.

- mods found on Modrinth (by sha1) become mods/<name>.pw.toml pointing at the Modrinth CDN (nothing re-hosted);
- every other jar (our Heartforge jar, CurseForge-only mods) is stored in the repo as a plain file;
- config/, defaultconfigs/, resourcepacks/, shaderpacks/ are plain files;
- personal files (options, video settings, keybinds) are "preserve": installed once, never overwritten.
PACK_NAME names the pack (publish-lite.sh builds the light pack with this same script, from the light zip's files).
usage: python gen_packwiz.py <repo dir>
"""
import hashlib, json, os, shutil, sys, urllib.request

# the instance this pack is built from: HEARTFORGE_INSTANCE, else the usual ATLauncher place
I = (os.environ.get('HEARTFORGE_INSTANCE') or os.path.join(os.environ.get('APPDATA', ''), 'ATLauncher', 'instances', 'HeartForge1121')).replace(chr(92), '/').rstrip('/') + '/'
OUT = sys.argv[1]
UA = {'User-Agent': 'heartforge-pack-tool', 'Content-Type': 'application/json'}
SKIP_MODS = ('Voxy World Gen', 'better_modlist')            # single-player LOD generator: the server streams LODs
SKIP_FILES = {'teclas_aplicadas.txt', 'lembranca.txt', 'medidor.txt', 'coracoes.txt', 'resourceful-config-web.json', 'sodium-fingerprint.json'}
SKIP_DIRS = {'cache', 'search_index', 'backups'}
PRESERVE = {'options.txt', 'config/sodium-options.json', 'config/sodium-extra-options.json', 'config/iris.properties',
            'config/voicechat/voicechat-client.properties', 'config/voxy-config.json', 'config/controlling.toml'}
TOP_FILES = ['options.txt', 'emi.json']


def sha(path, algo):
    h = hashlib.new(algo)
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def tq(s):
    return json.dumps(s, ensure_ascii=False)   # TOML basic string == JSON string for our content


# ---- clean output (keep .git, README, tools)
for name in ('mods', 'config', 'defaultconfigs', 'resourcepacks', 'shaderpacks', 'index.toml', 'pack.toml') + tuple(TOP_FILES):
    p = os.path.join(OUT, name)
    if os.path.isdir(p):
        shutil.rmtree(p)
    elif os.path.exists(p):
        os.remove(p)
os.makedirs(os.path.join(OUT, 'mods'), exist_ok=True)

# ---- mods: Modrinth lookup by sha1
jars = sorted(f for f in os.listdir(I + 'mods') if f.endswith('.jar') and not f.startswith(SKIP_MODS))
sha1 = {f: sha(I + 'mods/' + f, 'sha1') for f in jars}
found = {}
hashes = list(sha1.values())
for k in range(0, len(hashes), 100):
    req = urllib.request.Request('https://api.modrinth.com/v2/version_files', method='POST', headers=UA,
                                 data=json.dumps({'hashes': hashes[k:k + 100], 'algorithm': 'sha1'}).encode())
    found.update(json.load(urllib.request.urlopen(req, timeout=60)))

CF_URLS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cf_urls.json'), encoding='utf8'))
entries = []   # (path, sha256, is_meta, preserve)
hosted = []
for f in jars:
    v = found.get(sha1[f])
    file = None
    if v:
        file = next((x for x in v['files'] if x['hashes'].get('sha1') == sha1[f]), None)
    if file:
        meta = os.path.join('mods', f[:-4] + '.pw.toml')
        with open(os.path.join(OUT, meta), 'w', encoding='utf8', newline='\n') as fh:
            fh.write(f'name = {tq(f[:-4])}\nfilename = {tq(f)}\nside = "both"\n\n[download]\nurl = {tq(file["url"])}\n'
                     f'hash-format = "sha1"\nhash = {tq(sha1[f])}\n\n[update]\n[update.modrinth]\n'
                     f'mod-id = {tq(v["project_id"])}\nversion = {tq(v["id"])}\n')
        entries.append((meta.replace(os.sep, '/'), sha(os.path.join(OUT, meta), 'sha256'), True, False))
    elif f in CF_URLS:   # CurseForge-only and too big for GitHub (100 MB): point at the CurseForge CDN
        meta = os.path.join('mods', f[:-4] + '.pw.toml')
        with open(os.path.join(OUT, meta), 'w', encoding='utf8', newline='\n') as fh:
            fh.write(f'name = {tq(f[:-4])}\nfilename = {tq(f)}\nside = "both"\n\n[download]\nurl = {tq(CF_URLS[f])}\n'
                     f'hash-format = "sha1"\nhash = {tq(sha1[f])}\n')
        entries.append((meta.replace(os.sep, '/'), sha(os.path.join(OUT, meta), 'sha256'), True, False))
    else:
        shutil.copy2(I + 'mods/' + f, os.path.join(OUT, 'mods', f))
        entries.append(('mods/' + f, sha(I + 'mods/' + f, 'sha256'), False, False))
        hosted.append(f)

# ---- plain files
def add_tree(rel):
    src = I + rel
    if not os.path.isdir(src):
        return
    for root, dirs, files in os.walk(src):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for fn in files:
            if fn in SKIP_FILES or '.bak' in fn or fn.endswith('.log'):
                continue
            p = os.path.join(root, fn)
            r = (rel + '/' + os.path.relpath(p, src)).replace(os.sep, '/')
            dst = os.path.join(OUT, r)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(p, dst)
            entries.append((r, sha(p, 'sha256'), False, r in PRESERVE))


for d in ('config', 'defaultconfigs', 'resourcepacks', 'shaderpacks'):
    add_tree(d)
for fn in TOP_FILES:
    if os.path.exists(I + fn):
        shutil.copy2(I + fn, os.path.join(OUT, fn))
        entries.append((fn, sha(I + fn, 'sha256'), False, fn in PRESERVE))

# ---- index + pack
with open(os.path.join(OUT, 'index.toml'), 'w', encoding='utf8', newline='\n') as fh:
    fh.write('hash-format = "sha256"\n')
    for path, h, meta, keep in sorted(entries):
        fh.write(f'\n[[files]]\nfile = {tq(path)}\nhash = {tq(h)}\n')
        if meta:
            fh.write('metafile = true\n')
        if keep:
            fh.write('preserve = true\n')
version = os.environ.get('PACK_VERSION', '1.0.0')
with open(os.path.join(OUT, 'pack.toml'), 'w', encoding='utf8', newline='\n') as fh:
    fh.write(f'name = {tq(os.environ.get("PACK_NAME", "Heartforge"))}\nauthor = "Heartforge"\nversion = {tq(version)}\npack-format = "packwiz:1.1.0"\n\n'
             f'[index]\nfile = "index.toml"\nhash-format = "sha256"\nhash = {tq(sha(os.path.join(OUT, "index.toml"), "sha256"))}\n\n'
             '[versions]\nminecraft = "1.21.1"\nneoforge = "21.1.265"\n')

print(f'{len(jars)} mods: {len(jars) - len(hosted)} via Modrinth, {len(hosted)} stored in the repo')
print('stored:', ', '.join(hosted))
print(len(entries), 'files in index')
