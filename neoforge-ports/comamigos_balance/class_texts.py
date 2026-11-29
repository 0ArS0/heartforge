"""Short, in-world descriptions for the class layer (NeoOrigins classes + the spellcaster classes).
Run: python class_texts.py  -> writes the keys into the Ajustes pack lang overrides (rebuild the pack after)."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))

NEO = {   # power.neoorigins.<id>.description / origins.neoorigins.<id>.description
    'power.neoorigins.class_warrior_battle_stance.description': '+2 de armadura: a postura desvia golpes leves.',
    'power.neoorigins.class_warrior_endurance.description': '+1 coração de vida máxima, ganho em batalha.',
    'power.neoorigins.class_archer_accuracy.description': 'Seus projéteis voam sem desvio nenhum.',
    'power.neoorigins.class_archer_arthropod_bane.description': 'Golpes em aranhas e afins as deixam lentas por 2 s.',
    'power.neoorigins.class_miner_deep_sense.description': 'Enxerga melhor no escuro.',
    'power.neoorigins.class_miner_tough_back.description': '+1 coração de vida máxima.',
    'power.neoorigins.class_beastmaster_diffusal.description': 'Seus efeitos bons passam aos seus animais a até 16 blocos.',
    'power.neoorigins.class_beastmaster_potions.description': 'Efeitos duram 50% mais, bons e ruins.',
    'power.neoorigins.step_assist_switch.description': 'Liga ou desliga subir blocos sem pular.',
    'power.neoorigins.class_explorer_campfire_rest.description': 'Perto de uma fogueira e fora de combate, você se cura devagar.',
    'power.neoorigins.class_sentinel_guard_stance.description': 'Agachado, quase nada te empurra (+35%).',
    'power.neoorigins.class_herbalist_harvest_bonus.description': 'Colheitas maduras e troncos naturais rendem em dobro.',
    'power.neoorigins.class_scout_trail_rations.description': 'Começa a jornada com um pão.',
    'power.neoorigins.class_berserker_thick_skin.description': '+20% de resistência a empurrões.',
    'power.neoorigins.class_rogue_stealth.description': 'Agachado por 10 s, você some, e as criaturas não te notam.',
    'power.neoorigins.class_lumberjack_tree_felling.description': 'Um golpe de machado derruba a árvore inteira.',
    'power.neoorigins.class_blacksmith_quality.description': 'O que você forja sai melhor: +20% de dano, +1 de armadura por peça, ferramentas +25% rápidas e +10% de durabilidade.',
    'power.neoorigins.class_blacksmith_repairs.description': 'A bigorna te cobra metade da experiência.',
    'power.neoorigins.class_blacksmith_forge_tempered.description': 'Metade do dano de fogo, lava e magma.',
    'power.neoorigins.class_cook_food.description': 'A comida que você prepara sacia +1 de fome.',
    'power.neoorigins.class_cook_smoker_xp.description': 'Comida tirada do forno sacia +2 de fome.',
    'power.neoorigins.class_cook_seasoned_palate.description': 'Efeitos duram 25% mais, bons e ruins.',
    'power.neoorigins.class_cook_knife.description': 'Começa com uma espada de ferro: a faca do cozinheiro.',
    'power.neoorigins.class_merchant_trades.description': 'Os aldeões por perto repõem as trocas a todo momento.',
    'power.neoorigins.class_merchant_rare_loot.description': 'Mercadores ambulantes te oferecem até 3 trocas de mestre, às vezes um tesouro.',
    'power.neoorigins.class_merchant_silver_tongue.description': 'Efeitos duram 15% mais, bons e ruins.',
    'power.neoorigins.class_merchant_lucky_trader.description': '+1 de Sorte e trocas cerca de 10% mais baratas.',
    'power.neoorigins.class_cleric_enchanting.description': 'A mesa de encantamento te oferece mais.',
    'power.neoorigins.class_cleric_potions.description': 'Efeitos duram o dobro, bons e ruins.',
    'power.neoorigins.class_cleric_turn_undead.description': 'Golpes enfraquecem mortos-vivos por 4 s.',
    'power.neoorigins.class_fisher_sea_legs.description': 'Metade do dano de afogamento.',
    'power.neoorigins.class_fisher_starting_rod.description': 'Começa com uma vara de pescar encantada.',
    'power.neoorigins.class_mason_block_reach.description': '+1 de alcance para mexer em blocos.',
    'power.neoorigins.class_paladin_turn_undead.description': 'Golpes enfraquecem mortos-vivos por 4 s.',
    'power.neoorigins.classic_farmer_bountiful_harvest.description': 'Colheitas maduras e troncos naturais rendem em dobro.',
    # class summaries that ran long
    'origins.neoorigins.class_beastmaster.description': 'Domador cujos animais partilham seus efeitos.',
    'origins.neoorigins.class_herbalist.description': 'Jardineiro: plantas crescem rápido e rendem mais.',
    'origins.neoorigins.class_lumberjack.description': 'Derruba árvores inteiras de um golpe.',
    'origins.neoorigins.class_blacksmith.description': 'Artesão de equipamento superior e reparos baratos.',
    'origins.neoorigins.class_merchant.description': 'Negociante astuto de trocas que nunca se esgotam.',
    'origins.neoorigins.class_cleric.description': 'Erudito sagrado de encantos e efeitos duradouros.',
    'origins.neoorigins.class_fisher.description': 'Filho das marés, de sorte e fôlego longos.',
    'origins.neoorigins.class_mason.description': 'A pedra cede às suas mãos calejadas.',
    'origins.neoorigins.class_paladin.description': 'Guerreiro sagrado, flagelo dos mortos-vivos.',
    'origins.neoorigins.classic.class_rogue.description': 'Ladrão de emboscadas e golpes furtivos.',
    'origins.neoorigins.classic.class_blacksmith.description': 'Forja ferramentas, armas e armaduras melhores.',
    'origins.neoorigins.classic.class_explorer.description': 'Atravessa terrenos difíceis com facilidade.',
}
ISS = {   # spellcaster classes
    'power.origins_classes_iss.bard_hide_from_skeletons.description': 'Agachado, esqueletos que não te viram não te acham.',
    'power.origins_classes_iss.bard_inspiration.description': 'Tocar um chifre de cabra dá Força I por 5 min a você e aos aliados.',
    'power.origins_classes_iss.bard_melodic_power.description': '+20% de poder nas magias de melodia.',
    'power.origins_classes_iss.warlock_golden_apple.description': 'Coma uma Maçã Dourada por dia ao seu Patrono.',
    'power.origins_classes_iss.sorcerer_oakskin.description': 'Abaixo de metade da vida, a pele vira carvalho.',
    'power.origins_classes_iss.sorcerer_spells.description': '25% de chance de Fraqueza ao lutar corpo a corpo.',
    'power.origins_classes_iss.mystic_turn_undead.description': 'Com uma Estrela do Nether, os mortos-vivos te temem.',
    'power.origins_classes_iss.warmage_spell_power.description': '+10% de poder mágico abaixo de metade da vida.',
    'power.origins_classes_iss.warmage_spell_resist.description': '-10% de resistência mágica acima de metade da vida.',
    'power.origins_classes_iss.wizard_essence_recipe.description': 'Faz essência arcana com 4 lápis-lazúli.',
    'power.origins_classes_iss.wizard_ink_recipe.description': 'Faz tinta comum com essência arcana, tinta de lula e frasco.',
    'power.origins_classes_iss.archmagus_armor.description': 'Começa com a armadura completa do Mago Errante.',
}

for fname, data in (('neoorigins.pt.json', NEO), ('origins_classes_iss.pt.json', ISS)):
    p = os.path.join(HERE, 'ajustes_pack', 'lang', fname)
    d = json.load(open(p, encoding='utf8'))
    d.update(data)
    json.dump(d, open(p, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(len(NEO) + len(ISS), 'class texts written')
