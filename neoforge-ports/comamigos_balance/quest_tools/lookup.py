"""Quest-writing lookups (read-only). Run from anywhere:

  python quest_tools/lookup.py items botania            # every botania item: id | English name | Heartforge tier
  python quest_tools/lookup.py items botania mana       # ... filtered by a word in the id or name
  python quest_tools/lookup.py advs vampirism           # progression advancements: id | title | description
  python quest_tools/lookup.py entities iceandfire      # entity ids
  python quest_tools/lookup.py bosses                   # bosses.json (tier, entity, trophy heart item)

Names come from the mod jars' en_us lang files; ids from quests_ids/ (dumped from the real pack with /heartforge dumpids);
tiers from src/main/resources/data/comamigos_balance/tags/item/tier_N.json (items not tagged = tier 1).
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from hfpaths import HF_ATL, HF_HERE, HF_INSTANCE, HF_SCRATCH
import glob, json, os, re, sys, zipfile

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODS = (HF_INSTANCE + 'mods/')
IDS = os.path.join(HERE, 'quests_ids')
_cache = {}


def ids(kind):
    return open(os.path.join(IDS, f'ids_{kind}.txt'), encoding='utf8').read().split()


def tiers():
    out = {}
    for t in range(2, 9):
        p = os.path.join(HERE, 'src/main/resources/data/comamigos_balance/tags/item', f'tier_{t}.json')
        for v in json.load(open(p, encoding='utf8'))['values']:
            out[v['id'] if isinstance(v, dict) else v] = t
    return out


def lang():
    if 'lang' in _cache:
        return _cache['lang']
    L = {}
    jars = glob.glob(MODS + '*.jar')
    for j in jars:
        try:
            z = zipfile.ZipFile(j)
        except Exception:
            continue
        for n in z.namelist():
            if re.match(r'assets/[^/]+/lang/en_us\.json$', n):
                try:
                    L.update(json.loads(z.read(n).decode('utf8', 'ignore')))
                except Exception:
                    pass
    _cache['lang'] = L
    return L


def name_of(iid, L):
    ns, p = iid.split(':', 1)
    for k in (f'item.{ns}.{p}', f'block.{ns}.{p}', f'item.{ns}.{p.replace("/", ".")}'):
        if k in L:
            return L[k]
    return ''


def adv_info(ns):
    out = []
    for j in glob.glob(MODS + '*.jar'):
        try:
            z = zipfile.ZipFile(j)
        except Exception:
            continue
        names = z.namelist()
        if not any(n.startswith(f'data/{ns}/advancement') for n in names):
            continue
        L = lang()
        for n in sorted(names):
            m = re.match(rf'data/{ns}/advancements?/(.+)\.json$', n)
            if not m or 'recipes/' in n:
                continue
            try:
                d = json.loads(z.read(n).decode('utf8', 'ignore'))
            except Exception:
                continue
            disp = d.get('display') or {}

            def tx(v):
                return L.get(v.get('translate'), v.get('translate')) if isinstance(v, dict) else (v or '')
            out.append(f"{ns}:{m.group(1)} | {tx(disp.get('title'))} | {tx(disp.get('description'))}")
    return out


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    cmd = sys.argv[1]
    sys.stdout.reconfigure(encoding='utf-8')
    if cmd == 'items':
        ns = sys.argv[2]
        flt = sys.argv[3].lower() if len(sys.argv) > 3 else None
        L, T = lang(), tiers()
        for i in ids('items'):
            if i.split(':')[0] != ns:
                continue
            nm = name_of(i, L)
            if flt and flt not in i.lower() and flt not in nm.lower():
                continue
            print(f'{i} | {nm} | tier {T.get(i, 1)}')
    elif cmd == 'advs':
        for line in adv_info(sys.argv[2]):
            print(line)
    elif cmd == 'entities':
        for e in ids('entities'):
            if e.split(':')[0] == sys.argv[2]:
                print(e)
    elif cmd == 'bosses':
        for b in json.load(open(os.path.join(HERE, 'bosses.json'), encoding='utf8'))['bosses']:
            ent = b['entity'] if isinstance(b['entity'], list) else [b['entity']]
            print(f"tier {b['tier']} | {ent[0]} | {b['boss_pt']} | heart: {b.get('existing') or 'comamigos_balance:' + b['id']}"
                  + (' | KEY BOSS' if b.get('key') else ''))
    else:
        print(__doc__)


if __name__ == '__main__':
    main()
