"""Coração Caído (comamigos_balance:fallen_heart): race on the common frame (essence as a resource bar, affinity and interdict from
gen_affinities), but its stage is a personal reconstruction kept by the mod, never the NeoOrigins evolution.
Mechanics live in tier/FallenHeart.java (numbers in the texts below must match it).
Writes into the balance datapack: the origin, its powers, and adds it to the race layer.
Run BEFORE gen_races.py / gen_affinities.py, like gen_ent.py.
usage: python gen_fallen.py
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


POWERS = {
    'sig_fallen_heart_g': simple('Vazio',
        'G: o buraco no peito se abre e puxa a vida dos inimigos que você enxerga por perto. Eles ficam lentos (os grandes '
        'chefes, não) e se ferem a cada 2 s. Dura 4, 6, 8 e 10 s e alcança 4, 5, 6 e 7 blocos conforme você se refaz; fere '
        '1 coração por vez, 1 e meio do Devorador em diante. Gasta 3 de essência por segundo e dá fome. Chamado de novo, '
        'se fecha. Não toca aliados, criaturas com dono nem as que ainda não te querem mal. Recarga de 90 s.'),
    'fallen_essencia': {
        "type": "neoorigins:resource", "min": 0, "max": 60, "start_value": 0, "regen_rate": 0, "regen_interval": 20,
        "hud_render": {"label": "Essência", "color": "#7236B8", "animated": "neoorigins:tinted", "tint_end": "#A98BFF",
                       "always_render": True},
        "name": {"text": "Essência"},
        "description": {"text": "O que você toma dos mortos. Cada inimigo abatido a até 32 blocos rende 3, mesmo quando "
                                "vários caem de um só golpe; um grande chefe rende 12. O peito partido guarda até 24, depois 36, 48 e 60 "
                                "conforme você se refaz. Morrer esvazia tudo."}},
    'fallen_reconstituicao': simple('Reconstituição',
        'Do Fragmentado em diante: agachado, com o Vazio fechado e 8 s sem se ferir, a cada 3 s você troca 6 de essência '
        'por meio coração. Os últimos 3 de essência ficam guardados.'),
    'fallen_falsa_cura': simple('Falsa Cura',
        'Nada fecha direito num corpo sem coração: comida, poções e magias te curam só metade. Fragmentado, 60%; '
        'Devorador, 70%; Nexus, 80%. A Reconstituição não perde nada.'),
    'fallen_ultimo_batimento': simple('Último Batimento',
        'Nexus: quando um golpe te deixa vivo com 2 corações ou menos, 36 de essência viram 2 corações de proteção por '
        '8 s. Recarga de 180 s.'),
    'fallen_coracoes': simple('Corações Tomados',
        'O coração de um grande chefe, quando você o come, fica: ele bate no buraco do seu peito, dá um dom e cobra uma maldição '
        'até a sua morte, que leva todos. O Oco guarda um; do Fragmentado em diante, dois. Com o peito cheio, o mais antigo se desfaz. '
        'Só bate coração de uma era que o mundo já alcançou. Sem coração você não sente sede; alguns a trazem de volta, e os que '
        'têm sangue deixam a noite ou a lua te morder.'),
    'fallen_ritmos': simple('Os Três Ritmos',
        'Seu corpo não amadurece com a matança: ele se refaz em três provas. Oco (7 corações) vira Fragmentado (8) da '
        'segunda era em diante, ao sustentar o Vazio até a última batida com um inimigo dentro, por três espécies. '
        'Fragmentado vira Devorador (9) da quinta era em diante, ao ser ferido por quem está preso no Vazio, aguentar e '
        'fechá-lo antes do fim, por três espécies. Devorador vira Nexus (11) da oitava era em diante, ao ser ferido por um '
        'grande chefe com o Vazio aberto, fechá-lo antes do fim e revidar em 5 s, contra dois chefes diferentes. Fechar '
        'antes do fim pede duas batidas e 3 de essência guardada. Agache + G mostra o que falta, ou solta o poder do coração tomado que tiver um.'),
}

BASE = ['sig_fallen_heart_g', 'fallen_essencia', 'fallen_reconstituicao', 'fallen_falsa_cura', 'fallen_ultimo_batimento',
        'fallen_coracoes', 'fallen_ritmos']
ORIGIN = {
    "name": {"text": "Coração Caído"},
    "description": {"text": "Arrancaram o seu coração e você continuou de pé. Frágil no começo, se refaz com o que toma dos "
                            "mortos: Oco, Fragmentado, Devorador e, por fim, Nexus."},
    "icon": {"id": "minecraft:echo_shard"},
    "impact": "high",
    "order": 71,
    "powers": [C + p for p in BASE],
    "upgrades": [],
    "tier_powers": [],      # the stages live in tier/FallenHeart.java
}

for pid, obj in POWERS.items():
    write(os.path.join(P, pid + '.json'), obj)
for f in os.listdir(P):                      # a renamed power leaves no stale file behind
    if f.startswith('fallen_') and f[:-5] not in POWERS:
        os.remove(os.path.join(P, f))
op = os.path.join(BAL, 'comamigos_balance', 'origins', 'origins', 'fallen_heart.json')
if os.path.exists(op):   # keep panel extras added later (afinidade_/interdito_ from gen_affinities)
    old = json.load(open(op, encoding='utf8'))
    ORIGIN['powers'] += [p for p in old.get('powers', []) if p.startswith((C + 'afinidade_', C + 'interdito_'))]
write(op, ORIGIN)

lp = os.path.join(BAL, 'neoorigins', 'origins', 'origin_layers', 'origin.json')
layer = json.load(open(lp, encoding='utf8'))
if C + 'fallen_heart' not in layer['origins']:
    layer['origins'].append(C + 'fallen_heart')
    write(lp, layer)
print('Coração Caído:', len(POWERS), 'powers; in race layer')
