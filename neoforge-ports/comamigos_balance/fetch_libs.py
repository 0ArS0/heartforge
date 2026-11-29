"""Fills libs/ with the mod jars the Heartforge mod compiles against (they are other people's mods, so they are not
stored in this repository). Each jar named in build.gradle is copied from your Heartforge instance; the few that are no
longer part of the pack are downloaded from Modrinth and checked against a known hash.
usage: python fetch_libs.py
"""
import hashlib, os, re, shutil, sys, urllib.request
from hfpaths import HF_HERE, HF_INSTANCE

# not in the pack any more, still needed to compile: name -> (url, sha1)
EXTRA = {
    'TailsLegacy-4.0.5+1.21.1-neoforge.jar': (
        'https://cdn.modrinth.com/data/MUD8QUkv/versions/rNae6cKS/TailsLegacy-4.0.5%2B1.21.1-neoforge.jar',
        '4c6d1137d70fa51c5e7b7959e1e640a8a93298e9'),
}


def sha1(path):
    h = hashlib.sha1()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


wanted = re.findall(r"'libs/([^']+\.jar)'", open(HF_HERE + 'build.gradle', encoding='utf8').read())
os.makedirs(HF_HERE + 'libs', exist_ok=True)
missing = []
for name in wanted:
    dest = HF_HERE + 'libs/' + name
    if os.path.exists(dest):
        print('ok       ', name)
        continue
    src = HF_INSTANCE + 'mods/' + name
    if os.path.exists(src):
        shutil.copy2(src, dest)
        print('copied   ', name)
    elif name in EXTRA:
        url, want = EXTRA[name]
        tmp = dest + '.part'
        req = urllib.request.Request(url, headers={'User-Agent': 'heartforge-pack-tool'})
        with urllib.request.urlopen(req, timeout=120) as r, open(tmp, 'wb') as f:
            shutil.copyfileobj(r, f)
        if sha1(tmp) != want:
            os.remove(tmp)
            missing.append(name + ' (the download did not match the expected hash)')
            continue
        os.replace(tmp, dest)
        print('downloaded', name)
    else:
        missing.append(name)
if missing:
    print('\nMISSING: these are neither in ' + HF_INSTANCE + 'mods nor known downloads:')
    for m in missing:
        print('  ' + m)
    print('Open the game once so the pack updates itself, or check HEARTFORGE_INSTANCE (see hfpaths.py).')
    sys.exit(1)
print('\nlibs/ is ready: ' + str(len(wanted)) + ' jars')
