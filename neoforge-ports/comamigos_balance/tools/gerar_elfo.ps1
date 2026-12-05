# Gera o datapack "Heartforge - Elfo" (peso de armadura, lua e floresta, Marca do Caçador)
# O pacote interno do Heartforge fica no TOPO e redefine o elf.json, então não dá para mexer na origem.
# Em vez disso, este datapack redefine duas habilidades que SÓ o Elfo tem e que o Heartforge não toca:
#   origins_fantasy:weighted_down  -> sistema de Peso (já é removida no Tier 2 da raça)
#   origins_fantasy:elf_eyes       -> visão noturna + Lua + Floresta (nunca é removida)
param([string]$Out)
$ErrorActionPreference = 'Stop'
$utf8 = New-Object System.Text.UTF8Encoding($false)
function W($rel, $obj) {
  $p = Join-Path $Out $rel
  New-Item -ItemType Directory -Force (Split-Path $p) | Out-Null
  # acentos viram \uXXXX: o NeoOrigins lê alguns textos no charset do Windows e o "ç" virava "§" (código de cor)
  $json = [regex]::Replace(($obj | ConvertTo-Json -Depth 40), '[^\x00-\x7F]', { param($c) '\u{0:x4}' -f [int][char]$c.Value })
  [IO.File]::WriteAllText($p, $json, $utf8)
}
if (Test-Path $Out) { Remove-Item -Recurse -Force $Out }
# Saída no formato do pacote interno do Heartforge (resourcepacks/balance dentro do jar)
$NS = 'comamigos_balance'
$FP = "data/$NS/origins/powers"

function And($a) { [ordered]@{ type = 'neoorigins:and'; conditions = $a } }
function Not($c) { [ordered]@{ type = 'neoorigins:not'; condition = $c } }
# NeoOrigins: moon_phase lê "comparison" + "compare_to" (0 = cheia, 4 = nova); um campo "phase" é ignorado
function Lua($ph) { [ordered]@{ type = 'neoorigins:moon_phase'; comparison = '=='; compare_to = $ph } }
function Tem($pw) { [ordered]@{ type = 'neoorigins:power'; power = $pw } }
function Simple($nome, $desc) { [ordered]@{ type = 'neoorigins:simple'; name = @{ text = $nome }; description = @{ text = $desc } } }
function Attr($attr, $amt, $cond) { [ordered]@{ type = 'neoorigins:attribute_modifier'; hidden = $true; attribute = $attr; operation = 'add_multiplied_total'; amount = $amt; condition = $cond } }
$noite = [ordered]@{ type = 'neoorigins:daytime'; inverted = $true }
$dia   = [ordered]@{ type = 'neoorigins:daytime' }

# ================================================================ PESO
$peso = [ordered]@{
  leve = @(
    'minecraft:leather_helmet','minecraft:leather_chestplate','minecraft:leather_leggings','minecraft:leather_boots',
    'irons_spellbooks:wandering_magician_helmet','irons_spellbooks:wandering_magician_chestplate','irons_spellbooks:wandering_magician_leggings','irons_spellbooks:wandering_magician_boots',
    'irons_spellbooks:pyromancer_helmet','irons_spellbooks:pyromancer_chestplate','irons_spellbooks:pyromancer_leggings','irons_spellbooks:pyromancer_boots',
    'irons_spellbooks:electromancer_helmet','irons_spellbooks:electromancer_chestplate','irons_spellbooks:electromancer_leggings','irons_spellbooks:electromancer_boots',
    'irons_spellbooks:cryomancer_helmet','irons_spellbooks:cryomancer_chestplate','irons_spellbooks:cryomancer_leggings','irons_spellbooks:cryomancer_boots',
    'irons_spellbooks:archevoker_helmet','irons_spellbooks:archevoker_chestplate','irons_spellbooks:archevoker_leggings','irons_spellbooks:archevoker_boots',
    'irons_spellbooks:cultist_helmet','irons_spellbooks:cultist_chestplate','irons_spellbooks:cultist_leggings','irons_spellbooks:cultist_boots',
    'irons_spellbooks:shadowwalker_helmet','irons_spellbooks:shadowwalker_chestplate','irons_spellbooks:shadowwalker_leggings','irons_spellbooks:shadowwalker_boots',
    'irons_spellbooks:priest_helmet','irons_spellbooks:priest_chestplate','irons_spellbooks:priest_leggings','irons_spellbooks:priest_boots',
    'irons_spellbooks:plagued_helmet','irons_spellbooks:plagued_chestplate','irons_spellbooks:plagued_leggings','irons_spellbooks:plagued_boots',
    'irons_spellbooks:pumpkin_helmet','irons_spellbooks:pumpkin_chestplate','irons_spellbooks:pumpkin_leggings','irons_spellbooks:pumpkin_boots',
    'irons_spellbooks:wizard_helmet','irons_spellbooks:wizard_chestplate','irons_spellbooks:wizard_leggings','irons_spellbooks:wizard_boots',
    'irons_spellbooks:infernal_sorcerer_chestplate','irons_spellbooks:gold_crown','irons_spellbooks:tarnished_helmet','irons_spellbooks:speed_boots',
    'botania:manaweave_helmet','botania:manaweave_chestplate','botania:manaweave_leggings','botania:manaweave_boots',
    'botania:elementium_helmet','botania:elementium_helmet_revealing','botania:elementium_chestplate','botania:elementium_leggings','botania:elementium_boots',
    'botania:cosmetic_ancient_mask','botania:cosmetic_eerie_mask','botania:cosmetic_tiny_potato_mask',
    'create:cardboard_helmet','create:cardboard_chestplate','create:cardboard_leggings','create:cardboard_boots',
    'iceandfire:sheep_helmet','iceandfire:sheep_chestplate','iceandfire:sheep_leggings','iceandfire:sheep_boots',
    'iceandfire:forest_troll_leather_helmet','iceandfire:forest_troll_leather_chestplate','iceandfire:forest_troll_leather_leggings','iceandfire:forest_troll_leather_boots',
    'iceandfire:frost_troll_leather_helmet','iceandfire:frost_troll_leather_chestplate','iceandfire:frost_troll_leather_leggings','iceandfire:frost_troll_leather_boots',
    'iceandfire:mountain_troll_leather_helmet','iceandfire:mountain_troll_leather_chestplate','iceandfire:mountain_troll_leather_leggings','iceandfire:mountain_troll_leather_boots',
    'werewolves:pelt_helmet','werewolves:pelt_chestplate','werewolves:pelt_leggings','werewolves:pelt_boots',
    'werewolves:dark_pelt_helmet','werewolves:dark_pelt_chestplate','werewolves:dark_pelt_leggings','werewolves:dark_pelt_boots',
    'werewolves:white_pelt_helmet','werewolves:white_pelt_chestplate','werewolves:white_pelt_leggings','werewolves:white_pelt_boots',
    'vampirism:vampire_clothing_hat','vampirism:vampire_clothing_crown','vampirism:vampire_clothing_legs','vampirism:vampire_clothing_boots','vampirism:hunter_hat_head',
    'vampirism:armor_of_swiftness_head','vampirism:armor_of_swiftness_chest','vampirism:armor_of_swiftness_legs','vampirism:armor_of_swiftness_feet',
    'mowziesmobs:geomancer_robe','mowziesmobs:umvuthana_mask_fury','mowziesmobs:umvuthana_mask_fear','mowziesmobs:umvuthana_mask_rage','mowziesmobs:umvuthana_mask_bliss','mowziesmobs:umvuthana_mask_misery','mowziesmobs:umvuthana_mask_faith',
    'born_in_chaos_v1:damned_demomans_hat_helmet','born_in_chaos_v1:killer_rabbit_ears_helmet','born_in_chaos_v1:lord_pumpkinheads_hat_helmet','born_in_chaos_v1:missionary_hat_helmet','born_in_chaos_v1:spiritual_guide_sombrero_helmet',
    'born_in_chaos_v1:nightmare_mantleofthe_night_helmet','born_in_chaos_v1:nightmare_mantleofthe_night_chestplate','born_in_chaos_v1:nightmare_mantleofthe_night_leggings','born_in_chaos_v1:nightmare_mantleofthe_night_boots',
    'mythsandlegends:winter_stalker_helmet','mythsandlegends:winter_stalker_chestplate','mythsandlegends:winter_stalker_leggings','mythsandlegends:winter_stalker_boots',
    'stellarity:floral_helmet','stellarity:floral_chestplate','stellarity:floral_leggings','stellarity:floral_boots',
    'biomeswevegone:white_puffball_cap','biomeswevegone:cooked_white_puffball_cap','artifacts:rooted_boots'
  )
  media = @(
    'minecraft:chainmail_helmet','minecraft:chainmail_chestplate','minecraft:chainmail_leggings','minecraft:chainmail_boots',
    'minecraft:golden_helmet','minecraft:golden_chestplate','minecraft:golden_leggings','minecraft:golden_boots','minecraft:turtle_helmet',
    'irons_spellbooks:netherite_mage_helmet','irons_spellbooks:netherite_mage_chestplate','irons_spellbooks:netherite_mage_leggings','irons_spellbooks:netherite_mage_boots',
    'vampirism:hunter_coat_head','vampirism:hunter_coat_chest','vampirism:hunter_coat_legs','vampirism:hunter_coat_feet',
    'iceandfire:deathworm_red_helmet','iceandfire:deathworm_red_chestplate','iceandfire:deathworm_red_leggings','iceandfire:deathworm_red_boots',
    'iceandfire:deathworm_white_helmet','iceandfire:deathworm_white_chestplate','iceandfire:deathworm_white_leggings','iceandfire:deathworm_white_boots',
    'iceandfire:deathworm_yellow_helmet','iceandfire:deathworm_yellow_chestplate','iceandfire:deathworm_yellow_leggings','iceandfire:deathworm_yellow_boots',
    'iceandfire:armor_copper_metal_helmet','iceandfire:armor_copper_metal_chestplate','iceandfire:armor_copper_metal_leggings','iceandfire:armor_copper_metal_boots',
    'aquamirae:terrible_helmet','aquamirae:terrible_chestplate','aquamirae:terrible_leggings','aquamirae:terrible_boots',
    'dwarfs_tyranny:mythril_armor_helmet','dwarfs_tyranny:mythril_armor_chestplate','dwarfs_tyranny:mythril_armor_leggings','dwarfs_tyranny:mythril_armor_boots',
    'dwarfs_tyranny:corroded_mythril_armor_helmet','dwarfs_tyranny:corroded_mythril_armor_chestplate','dwarfs_tyranny:corroded_mythril_armor_leggings','dwarfs_tyranny:corroded_mythril_armor_boots',
    'born_in_chaos_v1:spiny_shell_armor_helmet','born_in_chaos_v1:spiny_shell_armor_chestplate',
    'cataclysm:bone_reptile_helmet','cataclysm:bone_reptile_chestplate',
    'mythsandlegends:soulpiercer_helmet','mythsandlegends:soulpiercer_chestplate','mythsandlegends:soulpiercer_leggings','mythsandlegends:soulpiercer_boots',
    'stellarity:shulker_helmet','stellarity:shulker_chestplate','stellarity:shulker_leggings','stellarity:shulker_boots'
  )
  pesada = @(
    'minecraft:iron_helmet','minecraft:iron_chestplate','minecraft:iron_leggings','minecraft:iron_boots',
    'minecraft:diamond_helmet','minecraft:diamond_chestplate','minecraft:diamond_leggings','minecraft:diamond_boots',
    'irons_spellbooks:paladin_chestplate',
    'botania:manasteel_helmet','botania:manasteel_helmet_revealing','botania:manasteel_chestplate','botania:manasteel_leggings','botania:manasteel_boots',
    'botania:terrasteel_helmet','botania:terrasteel_helmet_revealing','botania:terrasteel_chestplate','botania:terrasteel_leggings','botania:terrasteel_boots',
    'create:copper_diving_helmet','create:copper_diving_boots',
    'iceandfire:armor_silver_metal_helmet','iceandfire:armor_silver_metal_chestplate','iceandfire:armor_silver_metal_leggings','iceandfire:armor_silver_metal_boots',
    'werewolves:silver_helmet','werewolves:silver_chestplate','werewolves:silver_leggings','werewolves:silver_boots',
    'aquaculture:neptunium_helmet','aquaculture:neptunium_chestplate','aquaculture:neptunium_leggings','aquaculture:neptunium_boots',
    'aquamirae:abyssal_helmet','aquamirae:abyssal_chestplate','aquamirae:abyssal_leggings','aquamirae:abyssal_boots',
    'aquamirae:salvager_helmet','aquamirae:salvager_chestplate','aquamirae:salvager_leggings','aquamirae:salvager_boots',
    'dwarfs_tyranny:dwarf_armor_helmet','dwarfs_tyranny:dwarf_armor_chestplate','dwarfs_tyranny:dwarf_armor_leggings','dwarfs_tyranny:dwarf_armor_boots',
    'dwarfs_tyranny:rusty_dwarf_armor_helmet','dwarfs_tyranny:rusty_dwarf_armor_chestplate','dwarfs_tyranny:rusty_dwarf_armor_leggings','dwarfs_tyranny:rusty_dwarf_armor_boots',
    'block_factorys_bosses:knight_helmet','block_factorys_bosses:knight_chestplate','block_factorys_bosses:knight_leggings','block_factorys_bosses:knight_boots',
    'block_factorys_bosses:dragon_bones_chestplate','block_factorys_bosses:dragon_bones_leggings','block_factorys_bosses:dragon_bones_boots',
    'born_in_chaos_v1:dark_metal_armor_helmet','born_in_chaos_v1:dark_metal_armor_chestplate','born_in_chaos_v1:dark_metal_armor_leggings','born_in_chaos_v1:dark_metal_armor_boots',
    'cataclysm:sturdy_boots',
    'mythsandlegends:ironshade_helmet','mythsandlegends:ironshade_chestplate','mythsandlegends:ironshade_leggings','mythsandlegends:ironshade_boots',
    'stellarity:hallowed_helmet','stellarity:hallowed_chestplate','stellarity:hallowed_leggings','stellarity:hallowed_boots'
  )
  muito_pesada = @(
    'minecraft:netherite_helmet','minecraft:netherite_chestplate','minecraft:netherite_leggings','minecraft:netherite_boots',
    'create:netherite_diving_helmet','create:netherite_diving_boots',
    'dwarfs_tyranny:dwarf_netherite_armor_helmet','dwarfs_tyranny:dwarf_netherite_armor_chestplate','dwarfs_tyranny:dwarf_netherite_armor_leggings','dwarfs_tyranny:dwarf_netherite_armor_boots',
    'vampirism:obsidian_armor_head','vampirism:obsidian_armor_chest','vampirism:obsidian_armor_legs','vampirism:obsidian_armor_feet',
    'cataclysm:ignitium_helmet','cataclysm:ignitium_chestplate','cataclysm:ignitium_elytra_chestplate','cataclysm:ignitium_leggings','cataclysm:ignitium_boots',
    'cataclysm:cursium_helmet','cataclysm:cursium_chestplate','cataclysm:cursium_leggings','cataclysm:cursium_boots',
    'mowziesmobs:wrought_helmet',
    'mythsandlegends:infernum_warplate_helmet','mythsandlegends:infernum_warplate_chestplate','mythsandlegends:infernum_warplate_leggings','mythsandlegends:infernum_warplate_boots',
    'stellarity:chorus_champion_helmet','stellarity:chorus_champion_chestplate','stellarity:chorus_champion_leggings','stellarity:chorus_champion_boots'
  )
}
foreach ($c in 'red','green','bronze','gray','blue','white','sapphire','silver','electric','amethyst','copper','black') {
  foreach ($s in 'helmet','chestplate','leggings','boots') { $peso.pesada += "iceandfire:armor_${c}_$s" } }
foreach ($c in 'fire','ice','lightning') {
  foreach ($s in 'helmet','chestplate','leggings','boots') { $peso.muito_pesada += "iceandfire:dragonsteel_${c}_$s" } }
foreach ($c in 'blue','bronze','deepblue','green','purple','red','teal') {
  foreach ($s in 'helmet','chestplate','leggings','boots') { $peso.media += "iceandfire:tide_${c}_$s" } }
foreach ($cat in $peso.Keys) {
  $vals = @($peso[$cat] | Sort-Object -Unique | ForEach-Object { if ($_ -like 'minecraft:*') { $_ } else { [ordered]@{ id = $_; required = $false } } })
  W "data/$NS/tags/item/elfo_peso/$cat.json" ([ordered]@{ replace = $false; values = $vals })
}

$mPeso = [ordered]@{ type = 'neoorigins:multiple' }
$mPeso['descricao'] = Simple 'Passos Leves' 'Seu corpo foi feito para tecidos e couro. Cada peça de metal grosso pesa nos seus passos: quanto mais pesada a armadura, mais lento você fica. Com a evolução, você aprende a carregar esse peso.'
$penal = [ordered]@{ media = -0.03; pesada = -0.06; muito_pesada = -0.10 }
foreach ($cat in $penal.Keys) { foreach ($s in 'head','chest','legs','feet') {
  $mPeso["${cat}_$s"] = Attr 'minecraft:generic.movement_speed' $penal[$cat] ([ordered]@{ type = 'neoorigins:equipped_item'; equipment_slot = $s; item_condition = @{ tag = "${NS}:elfo_peso/$cat" } })
} }
W "$FP/elfo_peso.json" $mPeso

# ================================================================ PODER MÁGICO (original + lua + floresta)
# elf_eyes é redefinida pelo Heartforge (a visão é feita em código), então a lua não mexe na visão noturna.
$m = [ordered]@{ type = 'neoorigins:multiple' }
$m['lua'] = Simple 'Filho da Lua' 'Sua magia acompanha a lua. Na lua cheia ela transborda e volta mais depressa; quando a lua mingua, enfraquece; e na lua nova quase se apaga, levando junto a visão da noite.'
$m['lua_cheia_poder'] = Attr 'irons_spellbooks:spell_power' 0.10 (And @($noite, (Lua 0)))
$m['lua_cheia_mana']  = Attr 'irons_spellbooks:mana_regen'  0.15 (And @($noite, (Lua 0)))
$m['lua_minguante']   = Attr 'irons_spellbooks:spell_power' -0.10 (And @($noite, (Lua 3)))
$m['lua_nova']        = Attr 'irons_spellbooks:spell_power' -0.15 (And @($noite, (Lua 4)))
$m['floresta']        = Simple 'Abrigo das Folhas' 'De dia, entre as árvores da floresta, a magia volta a você mais depressa.'
$m['floresta_mana']   = Attr 'irons_spellbooks:mana_regen'  0.10 (And @($dia, [ordered]@{ type = 'neoorigins:biome'; biome_tag = 'minecraft:is_forest' }))
W "$FP/elfo_lua.json" $m

# ================================================================ MARCA DO CAÇADOR, TENDÃO, FRAGILIDADE
# O Arco Arcano saiu (2026-12-05): o elfo é rápido e frágil, sem bônus de dano. A mecânica destas habilidades está em
# Java (tier/HunterMark.java, client/HunterMarkClient.java); os arquivos só marcam o estágio e mostram o texto.
# Os textos ficam em lang_extra.json / lang do mod / ajustes_pack (power.comamigos_balance.<id>.*); o fallback é o pt-BR.
$marca = [ordered]@{
  elfo_marca   = @('Marca do Caçador',    'A criatura que uma flecha do seu arco atinge fica marcada por 5 s: só você a enxerga através das paredes e vê quanta vida lhe resta. Uma presa por vez; acertá-la de novo renova a marca.')
  elfo_marca_2 = @('Marca do Caçador II', 'A marca dura 10 s e você segue até três presas de uma vez; a mais antiga se apaga. Com o arco puxado, você vê a vida da criatura na sua mira antes mesmo de atirar.')
  elfo_tendao  = @('Golpe no Tendão',     'Tiros carregados em alvos marcados deixam o alvo lento por 1,5 s (recarga de 5 s por alvo).')
  elfo_fragil  = @('Fragilidade',         'Seu corpo esguio aguenta mal a luta de perto: golpes corpo a corpo te ferem 15% a mais.')
}
foreach ($k in $marca.Keys) {
  W "$FP/$k.json" ([ordered]@{ type = 'neoorigins:simple'
    name = [ordered]@{ translate = "power.${NS}.$k.name"; fallback = $marca[$k][0] }
    description = [ordered]@{ translate = "power.${NS}.$k.description"; fallback = $marca[$k][1] } })
}

# ================================================================ ORIGEM DO ELFO (versão do Heartforge + mudanças)
$elf = [ordered]@{
  powers = @(
    'comamigos_balance:sig_elf',
    "${NS}:elfo_peso",
    # sem 'origins_fantasy:spell_power_iss' (+10% de spell power base): tirado para não ficar forte demais com a lua
    'origins_fantasy:bow_proficiency','origins_fantasy:speedy',
    'origins_fantasy:elf_weakness','origins_fantasy:elf_eyes',
    'comamigos_balance:fardo_fantasy_elf','comamigos_balance:afinidade_fantasy_elf',
    "${NS}:elfo_lua")
  icon = @{ id = 'minecraft:bow' }
  order = 14; impact = 1
  tier_powers = @(
    [ordered]@{ tier = 1; add = @(); remove = @('origins_fantasy:elf_weakness') },
    [ordered]@{ tier = 2; add = @('origins_fantasy:evolved_hp','origins_fantasy:elf_bow_explosion', "${NS}:elfo_marca"); remove = @() },
    # o Peso só sai no Ápice (último estágio); sem os poderes mágicos do Fantasy (elf_magic/indirect/spell_power)
    [ordered]@{ tier = 3; add = @('origins_fantasy:ascended_hp', "${NS}:elfo_marca_2", "${NS}:elfo_tendao", "${NS}:elfo_fragil"); remove = @("${NS}:elfo_peso", "${NS}:elfo_marca") }
  )
  name = 'origins.origins_fantasy.elf.name'
  description = 'origins.origins_fantasy.elf.description'
}
W 'data/origins_fantasy/origins/origins/elf.json' $elf

$n = (Get-ChildItem $Out -Recurse -File).Count
"OK: $n arquivos em $Out"
