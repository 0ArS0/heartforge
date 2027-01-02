"""The 53 heart items: the icon everywhere, the sculpture in the hand (client/TakenClient.java draws it). usage: python gen_heart_models.py"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, 'src/main/resources/assets/comamigos_balance/models/item')
HANDS = ('firstperson_righthand', 'firstperson_lefthand', 'thirdperson_righthand', 'thirdperson_lefthand')
IN_HAND = {'parent': 'minecraft:builtin/entity', 'gui_light': 'front', 'display': {
    **{h: {'rotation': [0, 14 if 'right' in h else -14, 0], 'translation': [0, 4.2, 0], 'scale': [0.5] * 3} for h in HANDS[:2]},
    **{h: {'rotation': [70, 180, 0], 'translation': [0, 1.6, 0.6], 'scale': [0.42] * 3} for h in HANDS[2:]}}}


def write(name, obj):
    with open(os.path.join(A, name + '.json'), 'w', encoding='utf8', newline='\n') as f:
        json.dump(obj, f, indent=2)


ids = re.findall(r'Kind\("(\w+)"', open(os.path.join(HERE, 'src/main/java/dev/porting/balance/tier/TakenKinds.java'), encoding='utf8').read())
write('heart_in_hand', IN_HAND)
for i in ids:
    write(i + '_heart', {'parent': 'minecraft:item/generated', 'loader': 'neoforge:separate_transforms', 'textures': {'layer0': f'comamigos_balance:item/{i}_heart'},
                         'base': {'parent': 'minecraft:item/generated', 'loader': 'neoforge:item_layers', 'textures': {'layer0': f'comamigos_balance:item/{i}_heart'}},
                         'perspectives': {h: {'parent': 'comamigos_balance:item/heart_in_hand'} for h in HANDS}})
print(len(ids), 'models')
