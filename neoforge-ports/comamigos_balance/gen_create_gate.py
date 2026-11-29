"""Phase B: Create is mandatory for advanced gear and alloys.
 1. Advanced alloys (netherite, ignitium, infernum, cursium, ancient metal): their crafting-table recipe is disabled and
    replaced by a Create mixing recipe (heated / superheated) with the same ingredients.
 2. Gear of tier III+ (item tags comamigos_balance:tier_3..8) made on the crafting table: the original recipe is
    disabled and an equivalent create:mechanical_crafting recipe (same shape + one precision mechanism) is added.
Disabling = an override with the same id in the built-in TOP datapack carrying {"neoforge:conditions":[neoforge:false]}.
usage: python gen_create_gate.py   (writes report create_gate_report.txt)"""
from hfpaths import HF_ATL, HF_HERE, HF_INSTANCE, HF_SCRATCH
import glob, json, os, re, shutil, zipfile

M = (HF_INSTANCE + 'mods/')
CL = (HF_ATL + 'libraries/net/minecraft/client/1.21.1/client-1.21.1.jar')
HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, 'src/main/resources')
TAGD = os.path.join(RES, 'data/comamigos_balance/tags/item')
OFF = os.path.join(RES, 'resourcepacks/balance/data')              # overrides that disable original recipes
NEW = os.path.join(RES, 'data/comamigos_balance/recipe/create_gate')  # replacements
MOD = 'comamigos_balance'

# alloy recipe id -> heat requirement of the Create mixing replacement
ALLOYS = {
    'minecraft:netherite_ingot': 'superheated',
    'cataclysm:ignitium_ingot': 'superheated',
    'mythsandlegends:infernum_ingot': 'superheated',
    'cataclysm:cursium_ingot': 'heated',
    'cataclysm:ancient_metal_ingot': 'heated',
}
# shortcuts that would bypass Create (disabled, no replacement)
DISABLE_ONLY = ['occultism:smelting/netherite_ingot_from_dust', 'occultism:blasting/netherite_ingot_from_dust']

tier = {}
for t in range(2, 9):
    for v in json.load(open(os.path.join(TAGD, f'tier_{t}.json'), encoding='utf8'))['values']:
        tier[v['id']] = max(t, tier.get(v['id'], 0))

recs = {}
for j in [CL] + sorted(glob.glob(M + '*.jar')):
    try:
        z = zipfile.ZipFile(j)
    except Exception:
        continue
    for n in z.namelist():
        m = re.match(r'data/([^/]+)/recipe/(.+)\.json$', n)
        if not m or n.startswith('resourcepacks/'):
            continue
        try:
            d = json.loads(z.read(n))
        except Exception:
            continue
        if isinstance(d, dict):
            recs[m.group(1) + ':' + m.group(2)] = d


def result_id(d):
    r = d.get('result')
    if isinstance(r, dict):
        v = r.get('id') or r.get('item')
        return v if isinstance(v, str) else None
    return r if isinstance(r, str) else None


def result_count(d):
    r = d.get('result')
    return r.get('count', 1) if isinstance(r, dict) else 1


def ids_in(x):
    return set(re.findall(r'"(?:item|id)"\s*:\s*"([a-z0-9_.-]+:[a-z0-9_/.-]+)"', json.dumps(x)))


def namespaces(x):
    ns = set(re.findall(r'"#?([a-z0-9_]+):[a-z0-9_/.-]+"', json.dumps(x)))
    return sorted(ns - {'minecraft', 'c', 'neoforge', MOD, 'create'})


def with_conditions(obj, original):
    conds = [c for c in original.get('neoforge:conditions', [])] if isinstance(original.get('neoforge:conditions'), list) else []
    conds = conds + [{"type": "neoforge:mod_loaded", "modid": m} for m in ['create'] + namespaces(obj) if m != 'born_in_chaos_v1'] \
        + ([{"type": "neoforge:mod_loaded", "modid": "born_in_chaos_v1"}] if 'born_in_chaos_v1' in namespaces(obj) else [])
    seen, out = set(), []
    for c in conds:
        k = json.dumps(c, sort_keys=True)
        if k not in seen:
            seen.add(k); out.append(c)
    return {"neoforge:conditions": out, **{k: v for k, v in obj.items() if k != 'neoforge:conditions'}}


def disable(rid):
    ns, path = rid.split(':', 1)
    p = os.path.join(OFF, ns, 'recipe', path + '.json')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf8') as f:
        json.dump({"neoforge:conditions": [{"type": "neoforge:false"}]}, f, indent=2)


def write_new(rid, obj):
    ns, path = rid.split(':', 1)
    p = os.path.join(NEW, ns, path + '.json')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf8') as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)


def flat_ingredients(d):
    """Ingredients of a shaped/shapeless recipe as a list (one entry per slot)."""
    if d['type'] == 'minecraft:crafting_shapeless':
        return list(d['ingredients'])
    out = []
    for row in d['pattern']:
        for ch in row:
            if ch != ' ':
                out.append(d['key'][ch])
    return out


# start clean (generated content only)
shutil.rmtree(NEW, ignore_errors=True)
report = []

# 1. alloys
for rid, heat in ALLOYS.items():
    d = recs.get(rid)
    if not d or d.get('type') not in ('minecraft:crafting_shapeless', 'minecraft:crafting_shaped'):
        report.append(f'?? alloy {rid}: not found or not a crafting recipe'); continue
    mix = {"type": "create:mixing", "heat_requirement": heat, "ingredients": flat_ingredients(d),
           "results": [{"id": result_id(d), "count": result_count(d)}]}
    write_new(rid, with_conditions(mix, d))
    disable(rid)
    report.append(f'ALLOY {rid}: crafting -> create:mixing ({heat})')
for rid in DISABLE_ONLY:
    if rid in recs:
        disable(rid); report.append(f'OFF   {rid}')

# 2. gear tier III+
n = 0
for rid, d in sorted(recs.items()):
    t = d.get('type')
    if t not in ('minecraft:crafting_shaped', 'minecraft:crafting_shapeless'):
        continue
    res = result_id(d)
    if not res or tier.get(res, 1) < 3 or rid in ALLOYS:
        continue
    if res in ids_in(d.get('ingredients', d.get('key', {}))):
        report.append(f'skip  {rid} (recolor/reset: uses its own result)'); continue
    if t == 'minecraft:crafting_shaped':
        pattern = list(d['pattern']); key = dict(d['key'])
    else:
        ings = d['ingredients']
        letters, key, row = {}, {}, ''
        for ing in ings:
            k = json.dumps(ing, sort_keys=True)
            if k not in letters:
                letters[k] = chr(ord('A') + len(letters)); key[letters[k]] = ing
            row += letters[k]
        pattern = [row[i:i + 3] for i in range(0, len(row), 3)]
        w = max(len(r) for r in pattern); pattern = [r.ljust(w) for r in pattern]
    w = max(len(r) for r in pattern)
    pattern = [r.ljust(w) for r in pattern]
    key['$'] = {"item": "create:precision_mechanism"}
    pattern.append(' ' * (w // 2) + '$' + ' ' * (w - w // 2 - 1))
    mech = {"type": "create:mechanical_crafting", "accept_mirrored": False, "category": "equipment",
            "key": key, "pattern": pattern, "result": {"id": res, "count": result_count(d)}, "show_notification": False}
    write_new(rid, with_conditions(mech, d))
    disable(rid)
    n += 1
    report.append(f'MECH  T{tier[res]} {rid} -> {res}')

open(os.path.join(HERE, 'create_gate_report.txt'), 'w', encoding='utf8').write('\n'.join(report))
print('mechanical crafting recipes:', n, '| alloys:', sum(1 for r in report if r.startswith('ALLOY')),
      '| skipped:', sum(1 for r in report if r.startswith('skip')), '| problems:', sum(1 for r in report if r.startswith('??')))
