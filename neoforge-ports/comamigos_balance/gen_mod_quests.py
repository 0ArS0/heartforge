# Heartforge "Guias dos Mods": loads every quests_src/*.py (files starting with "_" are ignored) and builds one chapter
# per module. exec()'d by gen_quests.py, so Chapter/item/adv/kill/check/xp/give/dim/qid/COLOR/ROM/H/_BOSSES are in scope.
#
# A module defines:
#   CHAPTER = dict(key='botania', title='&aBotania', icon='botania:lexicon', subtitle='...', order=20,
#                  intro=['lore line', ...])                       # intro = the chapter's opening page
#   QUESTS = [Q('key', tier, 'Título', lore=[...], goal=[...], tasks=[...], deps=[...]), ...]
# Layout is automatic: one block per tier (with a tier gate that opens by itself when the group reaches it); inside a
# block, a quest goes one column to the right of its deepest same-tier dependency. A quest with no same-tier
# dependency hangs from the tier gate. deps may name quests of the same chapter ('key') or of another one ('chapter:key').
import glob as _glob
import sys

MOD_GROUP = 'mods'
QUEST_ROW = {}
QUEST_TIER = {}   # quest id -> tier block (0 = Prólogo), for the reward bags
TIER_ICON = {1: 'minecraft:compass'}
for _t in range(2, 9):
    TIER_ICON[_t] = f'{H}:tier_heart_{_t}'
GUIDE_ERRORS = []


def Q(key, tier, title, lore=(), goal=(), tasks=(), deps=(), rewards=None, icon=None, shape=None, optional=False,
      tip=(), subtitle=None):
    return dict(key=key, tier=int(tier), title=title, lore=list(lore), goal=list(goal), tasks=list(tasks), deps=list(deps),
                rewards=rewards, icon=icon, shape=shape, optional=optional, tip=list(tip), subtitle=subtitle)


def BOSSES(*namespaces):
    """bosses.json entries of these namespaces whose entity exists: dicts with tier, entity, name, heart, key, id."""
    out = []
    for b in _BOSSES:
        ent = b['entity'][0] if isinstance(b['entity'], list) else b['entity']
        if ent.split(':')[0] in namespaces:
            out.append(dict(tier=b['tier'], entity=ent, name=b['boss_pt'].split(' (')[0], heart=b.get('existing') or f"{H}:{b['id']}",
                            key=bool(b.get('key')), id=b['id']))
    return out


def _desc(q):
    out = [f'&7{l}' if l else '' for l in q['lore']]
    if q['goal']:
        if out:
            out.append('')
        out.append('&6Objetivo:&r ' + q['goal'][0])
        out += ['&f' + g for g in q['goal'][1:]]
    if q['tip']:
        out.append('')
        out += ['&8' + t for t in q['tip']]
    return out or ['']


GUIDE_GROUPS = {}   # group key -> (title, icon), in display order
_QUEST_CHAPTER = {}  # (mod key, quest key) -> chapter key, for dependencies across tiers / mods


def _chapter_key(mk, t):
    return f'mod_{mk}' if t == 0 else f'mod_{mk}_t{t}'


def _layout(qs, tier_of, t):
    """Columns by same-tier dependency depth, rows by barycenter sweeps. Returns (cols, ypos)."""
    level = {}
    for q in qs:   # quests are listed in progression order, so same-tier deps come first
        same = [d for d in q['deps'] if d in tier_of and tier_of[d] == t]
        level[q['key']] = 1 + max((level.get(d, 1) for d in same), default=0)
    cols = {}
    for q in qs:
        cols.setdefault(level[q['key']], []).append(q)
    GAP = 1.6
    children = {}
    for q in qs:
        for d in q['deps']:
            if d in tier_of and tier_of[d] == t:
                children.setdefault(d, []).append(q['key'])

    def _place(use_children):
        ypos = {}
        order = sorted(cols) if not use_children else sorted(cols, reverse=True)
        for lv in order:
            lst = cols[lv]
            if not ypos:
                for i, q in enumerate(lst):
                    ypos[q['key']] = i * GAP
                continue
            colmean = sum(ypos.values()) / len(ypos)

            def _bary(q):
                rel = children.get(q['key'], []) if use_children else q['deps']
                ys = [ypos[d] for d in rel if d in ypos]
                return sum(ys) / len(ys) if ys else colmean
            lst.sort(key=_bary)
            targets = [_bary(q) for q in lst]
            ys = []
            for tgt in targets:
                ys.append(max(tgt, ys[-1] + GAP) if ys else tgt)
            shift = (sum(targets) - sum(ys)) / len(ys)
            for q, y in zip(lst, ys):
                ypos[q['key']] = y + shift
        return ypos
    for _ in range(3):
        _place(False)
        _place(True)
    ypos = _place(False)
    allys = list(ypos.values()) or [0.0]
    mid = (min(allys) + max(allys)) / 2
    return cols, {k: v - mid for k, v in ypos.items()}   # every tier block centred on y = 0


def build_guide(mod):
    """Two pages per mod: "Introdução" (the narrative opening) and "Missões" (every tier on one page, left to right:
    tier gate -> its quests -> next tier gate...). Quest ids still come from the old per-tier chapter keys
    (mod_<key> / mod_<key>_t<n>), so nobody's progress is lost."""
    C, QS = mod['CHAPTER'], mod['QUESTS']
    mk = C['key']
    GUIDE_GROUPS['guias'] = ('Guias dos Mods', 'minecraft:writable_book')   # one group for every mod page
    keys = [q['key'] for q in QS]
    dup = sorted({k for k in keys if keys.count(k) > 1})
    if dup:
        GUIDE_ERRORS.append(f"{mk}: duplicated quest keys {dup}")
    tier_of = {q['key']: q['tier'] for q in QS}
    by_tier = {0: []}
    for q in QS:
        by_tier.setdefault(q['tier'], []).append(q)
    tier_names = C.get('tiers', {})

    page = Chapter(f'mod_{mk}_missoes', C['title'], C['icon'], C.get('subtitle', ''))
    page.group = 'guias'
    # the opening text is the first node of the page (same id as the old introduction page: progress kept)
    page.q('sobre', C.get('intro_title', 'Prólogo'), -3.0, 0,
           [check()], [f'&7{l}' if l else '' for l in C.get('intro', [])] or [''], [xp(25)], shape='square', size=2.0,
           icon=C['icon'], ik=_chapter_key(mk, 0))
    sobre_id = qid(f'quest:{_chapter_key(mk, 0)}:sobre')
    x0 = 0.0
    prev_gate = sobre_id          # with no opening quests, tier I hangs straight from the introduction
    prev_leaves = []
    for t in sorted(by_tier):
        qs = by_tier[t]
        if t > 0 and not qs and t not in tier_names:
            continue
        ik = _chapter_key(mk, t)
        cols, ypos = _layout(qs, tier_of, t)
        if t == 0:
            root_id = sobre_id                     # tier-0 quests hang from the introduction page
            if not qs:
                continue
            x0 -= 1.0                              # the first trails sit right after the introduction
        else:
            sub = tier_names.get(t, '')
            page.q(f'gate{t}', f'{COLOR[t]}Tier {ROM[t]}' + (f'&7 - {sub}' if sub else ''), x0, 0,
                   [adv(f'{H}:tier/tier_{t}')],
                   [f"&7Estas trilhas se abrem quando o grupo alcança o {COLOR[t]}Tier {ROM[t]}&7 e qualquer uma das trilhas "
                    "anteriores foi cumprida."], [],
                   shape='hexagon', size=1.5, icon=TIER_ICON[t], ik=ik, deps=prev_leaves or ([prev_gate] if prev_gate else []))
            page.quests[-1]['disable_toast'] = True   # gates open silently (tier I opens at login)
            if prev_leaves:
                page.quests[-1]['dependency_requirement'] = 'one_completed'   # N -> 1: any one of them is enough
            root_id = qid(f'quest:{ik}:gate{t}')
            prev_gate = root_id
        for lv in sorted(cols):
            for q in cols[lv]:
                deps = []
                for d in q['deps']:
                    if ':' in d:
                        ck, qk = d.split(':', 1)
                        deps.append(('X', ck, qk))
                    elif d in tier_of:
                        if tier_of[d] == t:            # earlier tiers are implied by the gate chain: no lines across the page
                            deps.append(qid(f'quest:{_chapter_key(mk, tier_of[d])}:{d}'))
                    else:
                        GUIDE_ERRORS.append(f"{mk}/{q['key']}: unknown dependency '{d}'")
                if not any(d in tier_of and tier_of[d] == t for d in q['deps']):
                    deps.append(root_id)
                rewards = q['rewards'] if q['rewards'] is not None else [xp((40 + 60 * max(t, 1)) * max(1, len(q['tasks'])) // 2)]
                local = [d for d in deps if not isinstance(d, tuple)]
                oid = page.q(q['key'], q['title'], x0 + 2.0 * lv, round(ypos[q['key']], 2), q['tasks'] or [check()], _desc(q),
                             rewards, deps=local,
                             shape=q['shape'] or ('diamond' if any(x['type'] == 'kill' for x in q['tasks']) else None),
                             icon=q['icon'], subtitle=q['subtitle'] or ('&8Opcional' if q['optional'] else None),
                             size=1.25 if len(q['tasks']) >= 4 else None, ik=ik)
                page.quests[-1]['_xdeps'] = [d for d in deps if isinstance(d, tuple)]
                if q['optional']:
                    page.quests[-1]['optional'] = True
                QUEST_ROW[oid] = max(t, 1)
                QUEST_TIER[oid] = t
                _QUEST_CHAPTER[(mk, q['key'])] = ik
        same_parents = {d for q in qs for d in q['deps'] if d in tier_of and tier_of[d] == t}
        last = cols[max(cols)] if cols else []     # only the last column converges on the next gate (no long lines back)
        prev_leaves = [qid(f'quest:{ik}:{q["key"]}') for q in last if q['key'] not in same_parents] or ([root_id] if t > 0 else [])
        x0 += 2.0 * (max(cols) if cols else 0) + 3.0


def resolve_cross_mod_deps():
    for c in CHAPTERS:
        for q in c.quests:
            for (_, ck, qk) in q.pop('_xdeps', []):
                ch = _QUEST_CHAPTER.get((ck, qk))
                if ch is None:
                    GUIDE_ERRORS.append(f"{c.key}/{q.get('title')}: unknown cross dependency '{ck}:{qk}'")
                else:
                    q.setdefault('dependencies', []).append(qid(f'quest:{ch}:{qk}'))


_GUIDE_ONLY = None
if '--only' in sys.argv:
    _GUIDE_ONLY = set(sys.argv[sys.argv.index('--only') + 1].split(','))
_mods = []
for _f in sorted(_glob.glob(os.path.join(HERE, 'quests_src', '*.py'))):
    _name = os.path.basename(_f)[:-3]
    if _name.startswith('_') or (_GUIDE_ONLY and _name not in _GUIDE_ONLY):
        continue
    _ns = {'Q': Q, 'item': item, 'kill': kill, 'adv': adv, 'check': check, 'xp': xp, 'give': give, 'dim': dim,
           'BOSSES': BOSSES, 'H': H}
    try:
        exec(compile(open(_f, encoding='utf8').read(), _f, 'exec'), _ns)
        _mods.append(_ns)
    except Exception as _e:
        GUIDE_ERRORS.append(f'{_name}.py failed to load: {_e!r}')
for _m in sorted(_mods, key=lambda m: m['CHAPTER'].get('order', 100)):
    build_guide(_m)
resolve_cross_mod_deps()
