"""Ent (comamigos_balance:ent): the Heartforge's own race, "Guardião Ancestral" (designed by the group, balanced here).
Mechanics live in tier/EntRace.java (numbers in the texts below must match it); visuals in gen_emf_races.py (team
hf_ent_<leaf 0-3>[m].<evolution>).
Writes into the balance datapack: the origin, its powers, and adds it to the race layer.
Run BEFORE gen_races.py / gen_affinities.py (they keep the entries written here: sig_ent_g is in gen_races SIG,
afinidade/interdito in gen_affinities tables).
usage: python gen_ent.py
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
BAL = os.path.join(HERE, 'src', 'main', 'resources', 'resourcepacks', 'balance', 'data')
P = os.path.join(BAL, 'comamigos_balance', 'origins', 'powers')
C = 'comamigos_balance:'


def write(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf8', newline='\n') as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)


def simple(name, desc):
    return {"type": "neoorigins:simple", "name": {"text": name}, "description": {"text": desc}}


def attr(attribute, amount, op='add_multiplied_total'):
    return {"type": "neoorigins:attribute_modifier", "hidden": True, "attribute": attribute, "operation": op, "amount": amount}


POWERS = {
    'sig_ent_g': simple('Enraizamento',
        'G: você crava raízes no chão por 10 s. Fica imóvel, nada te empurra e ganha Regeneração e Resistência conforme a '
        'hidratação (80+: Regeneração II e Resistência II, Resistência III no Ápice; 50+: Regeneração I e Resistência II; '
        '20+: Regeneração I e Resistência I; abaixo: Resistência I). As raízes bebem da terra, e em dobro na chuva ou na '
        'água. Com 50+ de hidratação a casca engrossa (Absorção I; II com 80+), e quem te golpeia de perto se fere nos '
        'espinhos. Gasta 25 de hidratação. Recarga de 90 s.'),
    'ent_raizes': simple('Raízes Predatórias',
        'Agache + G: raízes se espalham pelo chão até 5 blocos (8 na floresta ou enraizado) e tomam o terreno por uns '
        '3 s. Qualquer criatura sobre ele, mansa ou hostil, já ali ou que pise nele depois, fica presa por 3 s e lenta por '
        'mais 3 s. Não ferem, não alcançam quem voa e só atrasam os grandes chefes. '
        'Gasta 15 de hidratação. Recarga de 35 s.'),
    'ent_hidratacao': {
        "type": "neoorigins:resource", "min": 0, "max": 100, "start_value": 100, "regen_rate": 0, "regen_interval": 20,
        "hud_render": {"label": "Hidratação", "color": "#3F8FD8", "animated": "neoorigins:tinted", "tint_end": "#6FD08A",
                       "always_render": True},
        "name": {"text": "Hidratação"},
        "description": {"text": "Sua seiva, de 0 a 100, no lugar da sede. Seca com o tempo, mais rápido no calor seco, no "
                                "Nether e em chamas. Volta na água, na tempestade, na chuva ou com uma garrafa d'água; "
                                "só a fonte mais forte conta."}},
    'ent_fotossintese': simple('Fotossíntese',
        'De dia, sob céu aberto e sem chuva, o sol te alimenta: 1 de fome a cada 40 s com 30+ de hidratação. '
        'Com 50+, a casca aquecida te dá Resistência I.'),
    'ent_conexao': simple('Conexão Terrestre',
        'Parado sobre grama, terra ou musgo por 3 s, com 20+ de hidratação, você recupera 1 coração a cada 5 s. '
        'Não soma com Regeneração: vale a mais forte.'),
    'ent_toque': simple('Toque da Vida',
        'Com a mão vazia, você faz plantas, mudas e grama crescerem como farinha de osso, à custa de fome. '
        'Faminto, não funciona.'),
    'ent_frutificacao': {
        "type": "neoorigins:active_ability", "cooldown_ticks": 10, "cooldown_icon": "minecraft:apple",
        "entity_action": {"type": "neoorigins:execute_command", "command": "heartforge ent frutos"},
        "name": {"text": "Frutificação"},
        "description": {"text": "Habilidade: liga ou desliga. Ligada, a cada 10 a 15 min o corpo solta uma fruta do mundo "
                                "(maçãs, bagas e outras), se a hidratação passar de 30. Cada fruta custa 5 de hidratação."}},
    'ent_dominio': simple('Domínio Silvestre',
        'Em qualquer floresta a máscara de madeira desperta. Com 30+ de hidratação: Força I e Velocidade I; com 70+, '
        'também Resistência I (Força II no Ápice). Some alguns segundos depois de sair da mata.'),
    'ent_seiva_arcana': {
        "type": "neoorigins:multiple",
        "texto": simple('Seiva Arcana', 'A magia da natureza corre na sua seiva: seus feitiços de natureza são 10% mais '
                                        'fortes e você resiste 15% mais aos dos outros.'),
        "poder": attr("irons_spellbooks:nature_spell_power", 0.10),
        "resistencia": attr("irons_spellbooks:nature_magic_resist", 0.15, 'add_value')},
    'ent_dieta': {
        "type": "neoorigins:action_on_event", "event": "food_eaten",
        "entity_action": {"type": "neoorigins:if_else",
                          "condition": {"type": "neoorigins:and", "conditions": [
                              {"type": "neoorigins:food_item_in_tag", "tag": "#neoorigins:meat_foods"},
                              {"type": "neoorigins:not", "condition": {"type": "neoorigins:food_item_in_tag",
                                                                        "tag": "#comamigos_balance:edible_hearts"}}]},
                          "if_action": {"type": "neoorigins:cancel_event"}},
        "name": {"text": "Organismo Vegetal"},
        "description": {"text": "Só frutas, verduras, grãos e pratos sem carne. Carne e peixe você cospe antes de engolir; "
                                "corações de chefes e da Forja ainda te servem."}},
    'ent_inflamavel': simple('Corpo Inflamável',
        'Madeira viva queima: fogo, lava e magia de fogo te causam 50% mais dano, e arder seca a sua seiva depressa.'),
    'ent_lenhoso': simple('Corpo Lenhoso', 'Machados mordem fundo, sobretudo os dos anões: golpes de machado te causam 50% mais dano.'),
    'ent_seca': simple('Dependência Hídrica',
        'Com 15 ou menos de hidratação: Lentidão I e Fraqueza I. Seco por completo, também Cansaço, e a madeira racha '
        'e te fere aos poucos (nunca abaixo de 1 coração).'),
    'ent_casca_espinhosa': simple('Casca Espinhosa',
        'Ápice: quem te golpear corpo a corpo tem 25% de chance de levar 1 coração de dano dos espinhos da casca.'),
}

BASE = ['sig_ent_g', 'ent_raizes', 'ent_hidratacao', 'ent_dominio', 'ent_fotossintese', 'ent_conexao', 'ent_toque',
        'ent_frutificacao', 'ent_seiva_arcana', 'ent_dieta', 'ent_inflamavel', 'ent_lenhoso', 'ent_seca']
ORIGIN = {
    "name": {"text": "Ent"},
    "description": {"text": "Guardião ancestral de madeira viva. Pacífico, vive de sol, água e terra; nas florestas desperta "
                            "todo o seu poder, mas teme o fogo, os machados e a seca."},
    "icon": {"id": "minecraft:dark_oak_sapling"},
    "impact": "medium",
    "order": 70,
    "powers": [C + p for p in BASE],
    "upgrades": [],
    "tier_powers": [   # +1/+2/+3 corações como as outras raças; espinhos no Ápice
        {"tier": 1, "add": ["neoorigins:sylvan_evolved_hp"], "remove": []},
        {"tier": 2, "add": ["neoorigins:sylvan_ascended_hp"], "remove": ["neoorigins:sylvan_evolved_hp"]},
        {"tier": 3, "add": ["neoorigins:sylvan_apex_hp", C + "ent_casca_espinhosa"], "remove": ["neoorigins:sylvan_ascended_hp"]},
    ],
}

for pid, obj in POWERS.items():
    write(os.path.join(P, pid + '.json'), obj)
op = os.path.join(BAL, 'comamigos_balance', 'origins', 'origins', 'ent.json')
if os.path.exists(op):   # keep panel extras added later (afinidade_/interdito_ from gen_affinities)
    old = json.load(open(op, encoding='utf8'))
    ORIGIN['powers'] += [p for p in old.get('powers', []) if p not in ORIGIN['powers'] and p.startswith((C + 'afinidade_', C + 'interdito_'))]
write(op, ORIGIN)

lp = os.path.join(BAL, 'neoorigins', 'origins', 'origin_layers', 'origin.json')
layer = json.load(open(lp, encoding='utf8'))
if C + 'ent' not in layer['origins']:
    layer['origins'].append(C + 'ent')
    write(lp, layer)
print('Ent:', len(POWERS), 'powers; in race layer')
