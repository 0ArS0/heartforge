"""Builds adv_help.json: for every advancement a quest of the book asks for, a Portuguese name and one line saying what
has to be done. gen_quests.py puts both in the quest (task name + a "Feitos a cumprir" block in the text).

Sources, in this order: adv_help_manual.json (hand written), the Occultism ritual names, the mod's own pt_br texts,
vanilla pt_br. Whatever is left without a Portuguese line is listed at the end: write it in adv_help_manual.json.
usage: python gen_adv_help.py [--list]      (--list prints every line, to proofread)"""
from hfpaths import HF_ATL, HF_HERE, HF_INSTANCE, HF_SCRATCH
import glob, json, os, re, sys, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
INST = (HF_ATL + '')
MODS = INST + 'instances/HeartForge1121/mods/'

used = set()
for f in glob.glob(os.path.join(HERE, 'quests_src', '[!_]*.py')) + [os.path.join(HERE, n) for n in
                                                                    ('gen_quests.py', 'gen_challenges.py', 'gen_challenges_more.py')]:
    for m in re.finditer(r'''adv\(\s*(['"])([a-z0-9_.\-]+:[a-z0-9_.\-/]+)\1''', open(f, encoding='utf8').read()):
        used.add(m.group(2))

advs, en, pt = {}, {}, {}
jars = sorted(glob.glob(MODS + '*.jar'))
vanilla = glob.glob(INST + 'libraries/net/minecraft/client/1.21.1*/client-1.21.1*.jar') + glob.glob(INST + 'instances/HeartForge1121/bin/*.jar')
for j in vanilla + jars:
    try:
        z = zipfile.ZipFile(j)
    except Exception:
        continue
    for n in z.namelist():
        m = re.match(r'data/([^/]+)/advancements?/(.+)\.json$', n)
        if m:
            advs[f'{m.group(1)}:{m.group(2)}'] = z.read(n)
        for loc, d in (('en_us', en), ('pt_br', pt)):
            if re.match(r'assets/[^/]+/lang/%s\.json$' % loc, n):
                try:
                    d.update(json.loads(z.read(n).decode('utf8', 'ignore'), strict=False))
                except Exception:
                    pass
# vanilla pt_br lives in the asset objects, not in the client jar
for idx in sorted(glob.glob(INST + 'assets/indexes/*.json'), key=os.path.getmtime):
    h = json.load(open(idx))['objects'].get('minecraft/lang/pt_br.json', {}).get('hash')
    p = INST + f'assets/objects/{h[:2]}/{h}' if h else ''
    if h and os.path.exists(p):
        pt.update(json.load(open(p, encoding='utf8')))


def txt(c, d):
    if isinstance(c, str):
        return c
    if isinstance(c, dict):
        if 'translate' in c:
            return d.get(c['translate'], '')
        return c.get('text', '') + ''.join(txt(x, d) for x in c.get('extra', []))
    if isinstance(c, list):
        return ''.join(txt(x, d) for x in c)
    return ''


def clean(s):
    s = re.sub(r'§.', '', s or '').split('\n')[0].strip()
    return s


manual = json.load(open(os.path.join(HERE, 'adv_help_manual.json'), encoding='utf8'))
out, missing = {}, []
# the feat's own name as the game shows it: [translation key or '', English name]; the book shows it in the game's language
names = {}
for a in sorted(used):
    if a.startswith('comamigos_balance:'):
        continue
    _raw = advs.get(a)
    _t = json.loads(_raw.decode('utf8', 'ignore'), strict=False).get('display', {}).get('title') if _raw else None
    _key = _t.get('translate', '') if isinstance(_t, dict) else ''
    _en = clean(txt(_t, en)) or (_t.get('fallback', '') if isinstance(_t, dict) else '')
    if _key or _en:
        names[a] = [_key, _en]
json.dump(names, open(os.path.join(HERE, 'adv_names.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=0, sort_keys=True)
for a in sorted(used):
    if a.startswith('comamigos_balance:'):
        continue
    if a in manual:
        out[a] = manual[a]
        continue
    raw = advs.get(a)
    disp = json.loads(raw.decode('utf8', 'ignore'), strict=False).get('display', {}) if raw else {}
    title, how = clean(txt(disp.get('title'), pt)), clean(txt(disp.get('description'), pt))
    ns, path = a.split(':', 1)
    ritual = pt.get('item.occultism.ritual_dummy.' + path.split('/')[-1]) if ns == 'occultism' else None
    if ritual:
        name = ritual.split(': ', 1)[-1]
        title, how = name, f'Realize o ritual "{name}" até o fim.'
    if not title or not how or (how == clean(txt(disp.get('description'), en)) and not ritual and ns != 'minecraft'):
        missing.append(f'{a} | {clean(txt(disp.get("title"), en))} | {clean(txt(disp.get("description"), en))}')
        continue
    out[a] = [title, how]
json.dump(out, open(os.path.join(HERE, 'adv_help.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=0, sort_keys=True)
print(len(out), 'explained;', len(missing), 'missing')
for m in missing:
    print('MISSING', m)
if '--list' in sys.argv:
    for a, (t, h) in sorted(out.items()):
        if a not in manual:
            print(f'{a} | {t} | {h}')
