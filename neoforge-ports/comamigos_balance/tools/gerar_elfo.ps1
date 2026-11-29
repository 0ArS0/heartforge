# Gera o datapack "Heartforge - Elfo" (peso de armadura, lua e floresta, arco arcano)
# O pacote interno do Heartforge fica no TOPO e redefine o elf.json, então não dá para mexer na origem.
# Em vez disso, este datapack redefine duas habilidades que SÓ o Elfo tem e que o Heartforge não toca:
#   origins_fantasy:weighted_down  -> sistema de Peso (já é removida no Tier 2 da raça)
#   origins_fantasy:elf_eyes       -> visão noturna + Lua + Floresta + Arco Arcano (nunca é removida)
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

# ================================================================ ARCO ARCANO (um por estágio da raça)
# Arco Arcano: só Elfo + Warmage, só arcos com magia própria.
# (o NeoOrigins junta a camada origins_classes_iss:class dentro de neoorigins:class)
$warmage = [ordered]@{ type = 'neoorigins:origin'; layer = 'neoorigins:class'; origin = 'origins_classes_iss:warmage' }
$arcos = [ordered]@{
  gelo     = @{ magia = 'ice_magic';      itens = @('simplybows:ice_bow/ice_bow') }
  natureza = @{ magia = 'nature_magic';   itens = @('simplybows:vine_bow/vine_bow','simplybows:blossom_bow/blossom_bow') }
  ender    = @{ magia = 'ender_magic';    itens = @('simplybows:cosmic_bow/cosmic_bow') }
  eldritch = @{ magia = 'eldritch_magic'; itens = @('simplybows:echo_bow/echo_bow') }
  sagrado  = @{ magia = 'holy_magic';     itens = @('botania:crystal_bow') }
  sangue   = @{ magia = 'blood_magic';    itens = @('cataclysm:cursed_bow') }
}
# Um arquivo por estágio da raça, trocado pelos tier_powers do elf.json: [id, nome, dano normal, dano lua cheia]
$estagios = @(
  @('elfo_arco_arcano',   'Arco Arcano',     2.0, 3.0, 'Elfo e mago de guerra: arcos que guardam magia própria - gelo, natureza, estrelas, ecos, luz ou sangue - liberam essa força logo depois que a flecha acerta, com mais força sob a lua cheia. Cada golpe mágico consome um pouco da sua mana; sem mana, a flecha voa sozinha. Quem resiste àquela magia sente só a flecha.'),
  @('elfo_arco_arcano_2', 'Arco Arcano II',  3.0, 4.5, 'A magia guardada nos arcos encantados responde melhor a você: o golpe que segue a flecha fica mais forte.'),
  @('elfo_arco_arcano_3', 'Arco Arcano III', 4.0, 6.0, 'Arco e feitiço já são uma coisa só nas suas mãos: o golpe mágico que segue a flecha atinge com toda a força.')
)
foreach ($k in $arcos.Keys) {
  W "data/$NS/tags/item/elfo_arco/$k.json" ([ordered]@{ replace = $false; values = @($arcos[$k].itens | ForEach-Object { [ordered]@{ id = $_; required = $false } }) })
}
$arcoIds = @()
foreach ($est in $estagios) {
 $m = [ordered]@{ type = 'neoorigins:multiple' }
 $m['descricao'] = Simple $est[1] $est[4]
 $arcoIds += "${NS}:$($est[0])"
 $v = @($est[2], $est[3])
 foreach ($k in $arcos.Keys) {
  $a = $arcos[$k]
  & {
    $key = "arco_$k"; $self = "*:*_$key"
    $dano = { param($n) [ordered]@{ type = 'neoorigins:damage'; amount = $n; damage_type = "irons_spellbooks:$($a.magia)" } }
    $m[$key] = [ordered]@{
      type = 'neoorigins:action_on_hit'; hidden = $true
      damage_type = 'minecraft:arrow'
      condition = And @($warmage, [ordered]@{ type = 'neoorigins:equipped_item'; equipment_slot = 'mainhand'; item_condition = @{ tag = "${NS}:elfo_arco/$k" } }, [ordered]@{ type = 'neoorigins:cooldown'; power = $self })
      bientity_action = [ordered]@{
        type = 'neoorigins:and'
        actions = @(
          [ordered]@{ type = 'neoorigins:actor_action'; action = [ordered]@{ type = 'neoorigins:trigger_cooldown'; power = $self; cooldown = 20 } },
          [ordered]@{ type = 'neoorigins:target_action'; action = [ordered]@{
            # espera a invencibilidade do golpe da flecha (10 ticks) para o dano mágico valer por inteiro
            type = 'neoorigins:delay'; ticks = 11
            action = [ordered]@{ type = 'neoorigins:if_else'; condition = (And @($noite, (Lua 0))); if_action = (& $dano $v[1]); else_action = (& $dano $v[0]) }
          } }
        )
      }
    }
  }
 }
 # a mecânica do Arco Arcano agora é feita em Java (tier/ArcaneBow.java); a habilidade só marca o estágio e mostra o texto
 W "$FP/$($est[0]).json" $m['descricao']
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
    "${NS}:elfo_lua", $arcoIds[0])
  icon = @{ id = 'minecraft:bow' }
  order = 14; impact = 1
  tier_powers = @(
    [ordered]@{ tier = 1; add = @(); remove = @('origins_fantasy:elf_weakness') },
    [ordered]@{ tier = 2; add = @('origins_fantasy:evolved_hp','origins_fantasy:elf_bow_explosion', $arcoIds[1]); remove = @($arcoIds[0]) },
    # o Peso só sai no Ápice (último estágio)
    [ordered]@{ tier = 3; add = @('origins_fantasy:ascended_hp','origins_fantasy:elf_magic_power','origins_fantasy:elf_indirect_magic_power','origins_fantasy:elf_spell_power', $arcoIds[2]); remove = @("${NS}:elfo_peso", $arcoIds[1]) }
  )
  name = 'origins.origins_fantasy.elf.name'
  description = 'origins.origins_fantasy.elf.description'
}
W 'data/origins_fantasy/origins/origins/elf.json' $elf

$n = (Get-ChildItem $Out -Recurse -File).Count
"OK: $n arquivos em $Out"
