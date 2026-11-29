"""Coverage check for a rewritten guide module: every task target (item id / advancement / entity) of the previous
version (quests_src_v2/<module>.py) must still appear as a task somewhere in the new quests_src/<module>.py.

  python quest_tools/coverage.py <module> [<module> ...]
Prints the number of quests before/after, average tasks per quest, and the list of targets that disappeared.
"""
import os, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(path):
    ns = {}

    def Q(key, tier, title, lore=(), goal=(), tasks=(), deps=(), **kw):
        return dict(key=key, tier=tier, title=title, tasks=list(tasks), optional=kw.get('optional', False))

    def item(i, n=1, consume=False):
        return ('item', i)

    def kill(e, n=1):
        return ('kill', e)

    def adv(a):
        return ('adv', a)

    def check():
        return ('check', '')

    def xp(n):
        return ('xp', n)

    def give(i, n=1):
        return ('give', i)

    def dim(d):
        return ('dim', d)

    def BOSSES(*nss):
        import json
        out = []
        for b in json.load(open(os.path.join(HERE, 'bosses.json'), encoding='utf8'))['bosses']:
            ent = b['entity'][0] if isinstance(b['entity'], list) else b['entity']
            if ent.split(':')[0] in nss:
                out.append(dict(tier=b['tier'], entity=ent, name=b['boss_pt'].split(' (')[0],
                                heart=b.get('existing') or 'comamigos_balance:' + b['id'], key=bool(b.get('key')), id=b['id']))
        return out
    ns.update(Q=Q, item=item, kill=kill, adv=adv, check=check, xp=xp, give=give, dim=dim, BOSSES=BOSSES, H='comamigos_balance')
    exec(compile(open(path, encoding='utf8').read(), path, 'exec'), ns)
    return ns['QUESTS']


for mod in sys.argv[1:]:
    old = load(os.path.join(HERE, 'quests_src_v2', mod + '.py'))
    new = load(os.path.join(HERE, 'quests_src', mod + '.py'))
    t_old = {t for q in old for t in q['tasks'] if t[0] != 'check'}
    t_new = {t for q in new for t in q['tasks'] if t[0] != 'check'}
    lost = sorted(t_old - t_new)
    avg = sum(len(q['tasks']) for q in new) / max(1, len(new))
    print(f'{mod}: quests {len(old)} -> {len(new)} | avg tasks/quest {avg:.1f} | targets {len(t_old)} -> {len(t_new)} | LOST {len(lost)}')
    for l in lost:
        print('   lost', l[0], l[1])
