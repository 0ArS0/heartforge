"""Generate item tags comamigos_balance:tier_2 .. tier_8 (gear that needs that server tier to be used).
Items are read from the mod jars (item models), then matched against ordered regex rules (first match wins).
usage: python gen_tiers.py  -> writes src/main/resources/data/comamigos_balance/tags/item/tier_N.json + tiers_report.txt
"""
from hfpaths import HF_ATL, HF_HERE, HF_INSTANCE, HF_SCRATCH
import zipfile, glob, re, os, json, collections

M = (HF_INSTANCE + 'mods/')
CLIENT = (HF_ATL + 'libraries/net/minecraft/client/1.21.1/client-1.21.1.jar')
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'src/main/resources/data/comamigos_balance/tags/item')

NOT_ITEM = re.compile(r'(spawn_egg|_pull(ing)?(_\d)?$|_throwing$|_blocking$|_active$|_using$|_handheld$|_inventory$|_gui$|_held|_idle$|_2d$|_3d$|template|_visual|_model$|_open$)')

# (tier, regex on "namespace:path"). First match wins; tier 1 = free (not tagged).
RULES = [
    # ---------- explicit free / utility ----------
    (1, r'minecraft:(wooden|stone|iron|golden|chainmail|leather)_\w+'),
    (1, r'botania:(dirt|skydirt|cobble|terraform|exchange|divining|gravity|smelt|water|rainbow)_rod'),
    (1, r'iceandfire:(copper|silver)_\w+|iceandfire:armor_(copper|silver)_metal_\w+'),
    (1, r'simplyswords:(iron|gold)_\w+'),
    (1, r'(farmersdelight|vampiresdelight):(flint|iron|golden|silver)_knife'),
    (1, r'aquaculture:(wooden|stone|iron|gold)_\w+'),
    (1, r'werewolves:(silver|pelt)_\w+'),
    (1, r'dwarfs_tyranny:(mythril|rusty_dwarf)_\w+|dwarfs_tyranny:grapple_gun'),
    (1, r'irons_spellbooks:(wandering_magician_\w+|copper_spell_book|wimpy_spell_book|silver_ring|visibility_ring)'),
    (1, r'create:(cardboard|copper_diving)_\w+'),
    # ---------- Tier VIII: end-game ----------
    (8, r'botania:(infinite_fruit|king_key|flugel_eye|dice|odin_ring|thor_ring|loki_ring)'),
    # ---------- Tier VII: End / relics ----------
    (7, r'minecraft:elytra|cataclysm:ignitium_elytra_chestplate'),
    (7, r'darkdoppelganger:doppelganger_ring'),
    (7, r'irons_spellbooks:dragonskin_spell_book'),
    (7, r'cataclysm:(gauntlet_of_guard|void_forge|void_assault_shoulder_weapon|chain_of_soul_binding)'),
    # ---------- Tier VI: legendary ----------
    (6, r'simplyswords:runic_\w+'),
    (6, r'simplyswords:(the_devourer|stars_edge|caelestis|harbinger|mjolnir|stormbringer|storms_edge|tempest|livyatan|enigma|sunfire|soulkeeper|soulstealer|soulrender|soulpyre|riftmane|dreadtide|ionbound_stormscale|thunderbrand|awakened_lichblade|watcher_claymore|watching_warglaive)'),
    (6, r'block_factorys_bosses:kraken_\w+'),
    (6, r'cataclysm:(the_immolator|tidal_claws|gauntlet_of_maelstrom|astrape|ceraunus|azure_sea_shield|brontes|lacrima|final_fractal|laser_gatling|wither_assault_shoulder_weapon|meat_shredder)'),
    (6, r'botania:(terra_sword|terra_axe|star_sword|thunder_sword|flight_tiara|terra_pick\w*)'),
    (6, r'irons_spellbooks:(twilight_gale|legendary_spell_book|gold_crown)'),
    (6, r'darkdoppelganger:\w+_necklace'),
    # ---------- Tier V: dragons ----------
    (5, r'iceandfire:(dragonsteel_\w+|dragonbone_\w+|armor_(red|green|bronze|gray|blue|white|sapphire|silver|electric|amethyst|copper|black)_\w+|dragon_(helmet|chestplate|leggings|boots))'),
    (5, r'iceandfire:(dread_queen_\w+|summoning_crystal_\w+)'),
    (5, r'cataclysm:(cursium_\w+|cursed_bow|soul_render|the_annihilator)'),
    (5, r'mowziesmobs:(earthrend_gauntlet|umvuthana_mask_\w+|sculptor_staff|sol_visage|suns_blessing)'),
    (5, r'block_factorys_bosses:dragon_(bones_\w+|guard_shield)'),
    (5, r'botania:(terrasteel_(helmet|chestplate|leggings|boots|helmet_revealing)|pixie_ring)'),
    (5, r'irons_spellbooks:(staff_of_the_nines|infernal_sorcerer_chestplate|paladin_chestplate|cursed_doll_spell_book|greater_conjurers_talisman)'),
    (5, r'bosses_of_mass_destruction:earthdive_spear'),
    (5, r'minecraft:mace'),
    # ---------- Tier IV: Nether ----------
    (4, r'minecraft:netherite_\w+|create:netherite_diving_\w+|farmersdelight:netherite_knife|iceandfire:\w*netherite\w*|dwarfs_tyranny:dwarf_netherite_\w+'),
    (4, r'simplyswords:(netherite_\w+|magiblade|magiscythe|magispear)'),
    (4, r'cataclysm:(ignitium_\w+|bulwark_of_the_flame|the_incinerator|gauntlet_of_bulwark|monstrous_helm|infernal_forge|blazing_grips|berserker_soul_amulet|necklace_of_the_desert|sandstorm_in_a_bottle|khopesh|vitality_ankh|ring_of_grudged|bloom_stone_pauldrons|belt_of_monstrosity|wrath_of_the_desert)'),
    (4, r'mythsandlegends:(infernum_\w+|molten_fist|svarogs_ring|noctifer_tenebris)'),
    (4, r'irons_spellbooks:(netherite_mage_\w+|netherite_spell_book|shadowwalker_\w+|tarnished_\w+|improved_blood_staff|pyrium_staff|truthseeker|boreal_blade|hellrazor|firebrand|obsidian_katana|frosted_helve|blaze_spell_book|ice_spell_book|druidic_spell_book|necronomicon_spell_book|betrayer_signet)'),
    (4, r'mowziesmobs:(geomancer_\w+|ice_crystal)'),
    (4, r'block_factorys_bosses:sandworm_gauntlet'),
    (4, r'iceandfire:gorgon_head'),
    (4, r'vampirism:obsidian_armor_\w+'),
    (4, r'botania:(mana_gun|crystal_bow|tornado_rod|fire_rod|missile_rod|super_\w+|aura_ring_greater|mana_ring_greater|\w+_cloak|thundering_peaks_rod|stormy_sea_rod)'),
    (4, r'artifacts:(vampiric_glove|chorus_totem|warp_drive)'),
    # ---------- Tier III: knights ----------
    (3, r'cataclysm:(bone_reptile_\w+|coral_spear|coral_bardiche|chitin_claw|ancient_spear|athame|amethyst_crab_shell)'),
    (3, r'iceandfire:(tide_\w+|dread_knight_sword|lich_staff|ghost_sword|myrmex_\w+|amphithere_macuahuitl|siren_flute|hippocampus_slapper)'),
    (3, r'aquamirae:(abyssal_\w+|dagger_of_greed|shatterblade|tempest_trident|tidepiercer|dreadwake|jawbreaker|shatterspike|maelstrom_vestige)'),
    (3, r'mowziesmobs:(wrought_\w+|naga_fang_dagger|bluff_rod)'),
    (3, r'mythsandlegends:(gargoyle_axe|soulpiercer_\w+|maledictum_shield|necklace_of_torngarsuk|soulbinder_amulet)'),
    (3, r'born_in_chaos_v1:(nightmare_\w+|great_reaper_axe|lord_pumpkinheads_hat_helmet|pumpkinstaffa|pumpkinhandgun|stop_hammer|death_totem)'),
    (3, r'block_factorys_bosses:(knight_\w+|anchor|ice_gauntlet)'),
    (3, r'irons_spellbooks:((pyromancer|cryomancer|electromancer|archevoker|cultist|priest|plagued)_(helmet|chestplate|leggings|boots)|diamond_spell_book|evoker_spell_book|ice_staff|blood_staff|lightning_rod|hither_thither_wand|misery|keeper_flamberge|legionnaire_flamberge|decrepit_scythe|magehunter|spellbreaker|dreadsword|autoloader_crossbow|icy_fang|affinity_ring|cast_time_ring|concentration_amulet|teleportation_amulet|enchanted_ward_amulet|invisibility_ring|lurker_ring|conjurers_talisman|cooldown_ring)'),
    (3, r'botania:(elementium_\w+|\w+_pendant|\w+_chakram|ender_dagger|travel_belt|speed_up_belt|knockback_belt|dodge_ring|water_ring|mining_ring)'),
    (3, r'occultism:(iesnium_\w+|familiar_ring)'),
    (3, r'vampirism:(enhanced_\w+crossbow|leech_sword|basic_tech_crossbow)'),
    (3, r'aquaculture:neptunium_\w+'),
    (3, r'minecraft:trident'),
    (3, r'artifacts:(crystal_heart|power_glove|fire_gauntlet|cross_necklace|withered_bracelet|cloud_in_a_bottle|panic_necklace|shock_pendant|flame_pendant|thorn_pendant|obsidian_skull|superstitious_hat|lucky_scarf|golden_hook|scarf_of_invisibility)'),
    # ---------- Tier II: apprentice ----------
    (2, r'minecraft:diamond_\w+'),
    (2, r'simplyswords:diamond_\w+|farmersdelight:diamond_knife|aquaculture:diamond_\w+'),
    (2, r'cataclysm:(black_steel_\w+|sticky_gloves|sturdy_boots|belt_of_beginner)'),
    (2, r'aquamirae:(terrible_\w+|salvager_\w+|remnant_saber|three_bolt_\w+)'),
    (2, r'iceandfire:(\w+_troll_leather_\w+|troll_weapon_\w+|deathworm_\w+_(helmet|chestplate|leggings|boots)|deathworm_gauntlet_\w+|hippogryph_sword|stymphalian_bird_dagger|dread_sword|cockatrice_scepter|pixie_wand|pixie_wings|\w+_hippogryph_armor|dragonarmor_\w+)'),
    (2, r'mythsandlegends:(ironshade_\w+|nightfrost_\w+|winter_stalker_\w+|stony_shield|higa_amulet)'),
    (2, r'dwarfs_tyranny:(dwarf_armor_\w+|nail_gun|broken_crown)'),
    (2, r'born_in_chaos_v1:(dark_metal_armor_\w+|sharpened_dark_metal_sword|darkwarblade|dark_ritual_dagger|frostbitten_blade|intoxicating_dagger|soul_cutlass|spider_bite_sword|spiritual_sword|skullbreaker_hammer|shell_mace|nut_hammer|wood_splitter_axe|trident_hayfork|bonescaller_staff|staff_of_magic_arrows|staffof_blindness|spiny_shell_armor_\w+|charmof_\w+|all_charm|\w+_hat_helmet|killer_rabbit_ears_helmet)'),
    (2, r'block_factorys_bosses:(warrior_sword|large_sword|dagger|pirate_saber|enhanced_shield)'),
    (2, r'irons_spellbooks:(pumpkin_(helmet|chestplate|leggings|boots)|iron_spell_book|gold_spell_book|rotten_spell_book|villager_spell_book|graybeard_staff|artificer_cane|amethyst_rapier|claymore|fiery_dagger|mana_ring|expulsion_ring|fireward_ring|frostward_ring|poisonward_ring|emerald_stoneplate_ring|heavy_chain_necklace|wicked_bone_ring|amethyst_resonance_charm|speed_boots|spell_book)'),
    (2, r'mowziesmobs:(spear|blowgun)'),
    (2, r'botania:(manasteel_(helmet|chestplate|leggings|boots|sword|axe|helmet_revealing)|manaweave_\w+|livingwood_bow|aura_ring|mana_ring|magnet_ring|reach_ring|swap_ring)'),
    (2, r'occultism:true_sight_staff'),
    (2, r'vampirism:(armor_of_swiftness_\w+|basic_double_crossbow)'),
    (2, r'werewolves:(dark_pelt|white_pelt)_\w+'),
    # remaining Simply Swords uniques (must stay after the iron/gold/diamond/netherite/runic/top rules)
    (5, r'simplyswords:(?!sword_on_a_stick)[a-z_]+'),
    (2, r'artifacts:(feral_claws|running_shoes|bunny_hoppers|aqua_dashers|steadfast_spikes|antidote_vessel|charm_of_\w+|universal_attractor|pocket_piston|rooted_boots|strider_shoes|snowshoes|kitty_slippers|flippers|night_vision_goggles|onion_ring|digging_claws|pickaxe_heater|helium_flamingo|umbrella|whoopee_cushion)'),
]
RULES = [(t, re.compile(r'^(?:' + rx + r')$')) for t, rx in RULES]
NAMESPACES = {'minecraft', 'aquaculture', 'aquamirae', 'artifacts', 'block_factorys_bosses', 'born_in_chaos_v1', 'botania',
              'cataclysm', 'create', 'darkdoppelganger', 'dwarfs_tyranny', 'farmersdelight', 'iceandfire', 'irons_spellbooks',
              'mowziesmobs', 'mythsandlegends', 'occultism', 'simplybows', 'simplyswords', 'vampirism', 'vampiresdelight',
              'werewolves', 'bosses_of_mass_destruction'}
# Simply Swords catch-all must only see real weapons
SS_NOT_WEAPON = re.compile(r'simplyswords:(\w+_relic|\w+_remnant|\w+_gem|runic_tablet|runic_forge|big_handheld|long_handheld|template\w*|\w+_handheld)$')

# crafting materials / blocks / storage are never locked (only gear is)
MATERIAL = re.compile(r'(_ingot|_nugget|_block|_scrap|_smithing_template|_shard|_chest|_barrel|_backpack|_item_platform'
                      r'|_stack_upgrade|_tier_upgrade|_trim|_tooth|_spawner|_fragment|_dust|_skull|_hook|_fishing_rod_cast'
                      r'|_shears|abyssal_amethyst|kraken_trident_item|_arrow)$')
items = set()
def scan(path):
    try: z = zipfile.ZipFile(path)
    except Exception: return
    for n in z.namelist():
        m = re.match(r'assets/([a-z0-9_]+)/models/item/([a-z0-9_]+)\.json$', n)
        if m and m.group(1) in NAMESPACES and not NOT_ITEM.search(m.group(2)):
            items.add(m.group(1) + ':' + m.group(2))
scan(CLIENT)
for j in glob.glob(M + '*.jar'): scan(j)

tiers = collections.defaultdict(list)
for i in sorted(items):
    if SS_NOT_WEAPON.match(i) or MATERIAL.search(i): continue
    for t, rx in RULES:
        if rx.match(i):
            if t >= 2: tiers[t].append(i)
            break

# items whose registry path has a '/' (not found by the model scan): Simply Bows
EXTRA = {
    2: ['simplybows:vine_bow/vine_bow', 'simplybows:bubble_bow/bubble_bow'],
    3: ['simplybows:bee_bow/bee_bow', 'simplybows:blossom_bow/blossom_bow'],
    4: ['simplybows:ice_bow/ice_bow', 'simplybows:earth_bow/earth_bow'],
    5: ['simplybows:echo_bow/echo_bow'],
    6: ['simplybows:cosmic_bow/cosmic_bow'],
}
# explicit assignments from the in-game gear audit (/heartforge auditgear): items no rule caught, or that the
# material filter dropped. These win over the regex rules.
# Asterion and Bosses Oddities (2026-11-12, from /heartforge auditgear)
AUDIT_NEW = {
    2: [f'asterion:celestial_{m}_{p}' for m in ('bronze', 'gold') for p in ('helmet', 'chestplate', 'leggings', 'boots')] +
       ['asterion:celestial_bronze_sword'],
    3: [f'asterion:celestial_steel_{p}' for p in ('helmet', 'chestplate', 'leggings', 'boots')] +
       ['asterion:afterblow', 'oddities:orchid_mantis_boots_boots'],
    4: ['oddities:blade_of_the_orchid'],
    5: ['oddities:orchid_mantis_goggle_helmet'],
}
AUDIT = {
    2: ['vampirism:hunter_axe_normal', 'vampirism:pitchfork'] +
       [f'vampirism:hunter_coat_{p}_normal' for p in ('head', 'chest', 'legs', 'feet')] +
       [f'dwarfs_tyranny:mythril_{p}' for p in ('sword', 'axe', 'pickaxe', 'shovel', 'hoe')] +
       [f'dwarfs_tyranny:mythril_armor_{p}' for p in ('helmet', 'chestplate', 'leggings', 'boots')] +
       [f'irons_spellbooks:wizard_{p}' for p in ('hat', 'helmet', 'chestplate', 'leggings', 'boots')] +
       ['born_in_chaos_v1:carrot_sword', 'born_in_chaos_v1:sweet_sword', 'born_in_chaos_v1:sweet_axe',
        'born_in_chaos_v1:icy_sweetness', 'born_in_chaos_v1:spiritual_guide_sombrero_helmet', 'quark:pickarang'],
    3: [f'vampirism:{w}_enhanced' for w in ('heart_seeker', 'heart_striker', 'hunter_axe')] +
       [f'vampirism:hunter_coat_{p}_enhanced' for p in ('head', 'chest', 'legs', 'feet')] +
       ['vampirism:enhanced_crossbow', 'block_factorys_bosses:dragon_skull', 'block_factorys_bosses:undying_tentacle',
        'aquaculturedelight:neptunium_knife', 'artifacts:golden_hook', 'artifacts:obsidian_skull',
        'block_factorys_bosses:pirate_saber'],   # 12 damage at sword speed: above diamond (7), so not era II
    4: [f'vampirism:{w}_ultimate' for w in ('heart_seeker', 'heart_striker', 'hunter_axe')] +
       # dark metal beats netherite (set 24 armor / 20 toughness, blade 20 damage): it belongs with netherite, not diamond
       [f'born_in_chaos_v1:dark_metal_armor_{p}' for p in ('helmet', 'chestplate', 'leggings', 'boots')] +
       ['born_in_chaos_v1:darkwarblade'] +
       [f'vampirism:hunter_coat_{p}_ultimate' for p in ('head', 'chest', 'legs', 'feet')] +
       [f'simplyswords:{r}_relic' for r in ('dormant', 'decaying', 'righteous', 'tainted')] +
       ['born_in_chaos_v1:soulbane', 'create:netherite_backtank', 'quark:flamerang'],
    6: ['botania:diva_charm'],
    8: ['botania:aesir_emblem', 'born_in_chaos_v1:supreme_measure'],
}
for t, ids in AUDIT_NEW.items():
    AUDIT.setdefault(t, []).extend(ids)
for t, ids in AUDIT.items():
    for i in ids:
        for t2 in tiers:
            if i in tiers[t2]: tiers[t2].remove(i)
    EXTRA.setdefault(t, []).extend(ids)
for t, ids in EXTRA.items():
    tiers[t].extend(ids)

os.makedirs(OUT, exist_ok=True)
rep = []
for t in range(2, 9):
    vals = [{'id': i, 'required': False} for i in tiers[t]]
    with open(os.path.join(OUT, f'tier_{t}.json'), 'w', encoding='utf8') as f:
        json.dump({'replace': False, 'values': vals}, f, indent=2)
    rep.append(f'## tier {t} ({len(vals)})\n' + ' '.join(tiers[t]))
open(os.path.join(HERE, 'tiers_report.txt'), 'w', encoding='utf8').write('\n\n'.join(rep))
print({t: len(tiers[t]) for t in range(2, 9)})
