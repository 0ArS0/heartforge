"""Wrap every worldgen / biome-modifier override in comamigos_balance with neoforge:mod_loaded conditions,
so the world still loads if a referenced mod is removed from the pack."""
from hfpaths import HF_ATL, HF_HERE, HF_INSTANCE, HF_SCRATCH
import zipfile, glob, re, os, json

M = (HF_INSTANCE + 'mods/')
BASE = (HF_HERE + 'src/main/resources/resourcepacks/balance/data/')

nsmod = {}
for j in glob.glob(M + '*.jar'):
    try:
        z = zipfile.ZipFile(j)
        t = z.read('META-INF/neoforge.mods.toml').decode('utf8', 'ignore')
    except Exception:
        continue
    mid = re.search(r'\[\[mods\]\][^\[]*?modId\s*=\s*"([^"]+)"', t, re.S)
    if not mid:
        continue
    for n in z.namelist():
        m = re.match(r'data/([^/]+)/(worldgen|neoforge)/', n)
        if m:
            nsmod.setdefault(m.group(1), set()).add(mid.group(1))

# placement types like integrated_api:advanced_random_spread come from Integrated API itself
nsmod.setdefault('integrated_api', set()).add('integrated_api')

changed = 0
for root, _, files in os.walk(BASE):
    for f in files:
        p = os.path.join(root, f)
        rel = os.path.relpath(p, BASE).replace(os.sep, '/')
        if not re.match(r'[^/]+/(worldgen|neoforge)/', rel):
            continue
        ns = rel.split('/')[0]
        with open(p, encoding='utf8') as fh:
            d = json.load(fh)
        d.pop('neoforge:conditions', None)
        s = json.dumps(d)
        nss = set(re.findall(r'"([a-z0-9_]+):[a-z0-9_/.]+"', s)) | {ns}
        nss -= {'minecraft', 'neoforge', 'c'}
        mods = set()
        for x in nss:
            if x in nsmod:
                mods |= nsmod[x]
            else:
                print('?? unknown namespace', x, 'in', rel)
        if not mods:
            continue
        d = {"neoforge:conditions": [{"type": "neoforge:mod_loaded", "modid": m} for m in sorted(mods)], **d}
        with open(p, 'w', encoding='utf8') as fh:
            json.dump(d, fh, indent=2)
        changed += 1
print('conditioned files:', changed)
