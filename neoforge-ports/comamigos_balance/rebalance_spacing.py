"""Rebalance structure_set spacing per structure type (factor = multiplier on the ORIGINAL mod spacing/separation).
Density per area ~ 1/factor^2. The global minimum-distance rule (12 chunks) is applied on top of this in Java.
usage: python rebalance_spacing.py <ssets.json>
"""
import json, os, sys, fnmatch

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src/main/resources/resourcepacks/balance/data')
orig = json.load(open(sys.argv[1]))

# (pattern, factor) - first match wins. Absolute values: ("abs", spacing, separation[, min_origin_distance])
RULES = [
    # settlements: rarer than vanilla (~2.5x fewer) - villages should be a find, not a given
    ('minecraft:villages', 1.6), ('biomeswevegone:villages', 1.6), ('terralith:rare_village', 1.4),
    ('dwarfs_tyranny:village', 1.5),
    # Ice and Fire: kept deliberately rare (user request), unchanged
    ('iceandfire:*', None),
    # terrain decoration and the final boss arena: untouched (no override file)
    ('aquamirae:surface', None), ('aquamirae:shipwreck', None), ('biomeswevegone:dripstone_arches', None),
    ('biomeswevegone:ironwood_gour_plateau', None), ('biomeswevegone:large_cold_lake', None),
    ('biomeswevegone:lush_arch', None), ('biomeswevegone:red_rock_arches', None),
    ('biomeswevegone:rugged_fossils', None), ('biomeswevegone:sharpened_rocks', None),
    ('bosses_of_mass_destruction:obsidilith_arena', None),
    # Integrated Dungeons and Arise: rare, far from spawn, but no longer extreme
    ('dungeons_arise:major_structures', ('abs', 100, 70, 2000)),
    ('dungeons_arise:minor_structures', ('abs', 56, 28, 1200)),
    # bosses / big dungeons
    ('cataclysm:abandoned_structures', 1.3), ('cataclysm:desert_structures', 1.3), ('cataclysm:amethyst_nest', 1.25),
    ('cataclysm:ruined_citadel', 1.2), ('cataclysm:*', 1.15),
    ('block_factorys_bosses:*', 1.3), ('irons_spellbooks:*', 1.25), ('mythsandlegends:scorched_nest', 1.3),
    ('mythsandlegends:*', 1.25), ('mowziesmobs:wrought_chambers', 1.9), ('mowziesmobs:*', 1.45),
    ('bosses_of_mass_destruction:void_blossom', 1.5), ('bosses_of_mass_destruction:*', 1.25),
    ('minecraft:woodland_mansions', 1.25), ('minecraft:ocean_monuments', 1.25), ('vampirism:mother', 1.25),
    ('terralith:rare_dungeon', 1.25),
    # temples, outposts, medium structures
    ('minecraft:pillager_outposts', 1.25), ('minecraft:desert_pyramids', 1.25), ('minecraft:jungle_temples', 1.25),
    ('minecraft:swamp_huts', 1.25), ('minecraft:igloos', 1.25), ('minecraft:trail_ruins', 1.25),
    ('minecraft:ancient_cities', 1.25), ('minecraft:trial_chambers', 1.25), ('minecraft:ruined_portals', 1.5),
    ('minecraft:nether_complexes', 1.25),
    ('minecraft:shipwrecks', 1.5), ('minecraft:ocean_ruins', 1.5),
    ('biomeswevegone:*', 1.25), ('aquamirae:*', 1.25), ('terralith:underground*', 1.5), ('terralith:*', 1.25),
    ('vampirism:hunter_camp', ('abs', 16, 8)), ('vampirism:*', 1.25),
    ('born_in_chaos_v1:grave*', 1.25), ('born_in_chaos_v1:*', 1.0),
    ('botania:*', 1.25), ('bosa:*', 1.5), ('supplementaries:*', 1.5),
]

def rule(k):
    for pat, v in RULES:
        if fnmatch.fnmatchcase(k, pat):
            return v
    return 'nomatch'

def path_of(k):
    ns, p = k.split(':', 1)
    return os.path.join(BASE, ns, 'worldgen', 'structure_set', p + '.json')

def conditions_for(srcs):
    # reuse the conditions of an existing override from the same namespace (written by add_conditions.py)
    return None

changed = []
for k, srcs in sorted(orig.items()):
    v = rule(k)
    if v is None or v == 'nomatch':
        continue
    f = path_of(k)
    if os.path.exists(f):
        d = json.load(open(f, encoding='utf8'))
    else:
        d = json.loads(json.dumps(srcs[-1][2]))  # copy of the last (winning) source
    p = d.get('placement')
    op = srcs[-1][2].get('placement', {})
    if not p or 'spacing' not in op:
        continue
    if isinstance(v, tuple):
        sp, se = v[1], v[2]
        if len(v) > 3:
            p['min_distance_from_world_origin'] = v[3]
    else:
        sp = max(2, round(op['spacing'] * v))
        se = round(op.get('separation', 0) * v)
    se = min(se, sp - 1)
    old = (p.get('spacing'), p.get('separation'))
    p['spacing'], p['separation'] = sp, se
    os.makedirs(os.path.dirname(f), exist_ok=True)
    with open(f, 'w', encoding='utf8') as fh:
        json.dump(d, fh, indent=2)
    changed.append(f"{k:48} orig {op['spacing']:>3}/{op.get('separation', 0):<3} was {old[0]}/{old[1]} -> {sp}/{se}")
print('\n'.join(changed)); print(len(changed), 'files')
