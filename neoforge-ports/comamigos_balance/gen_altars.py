"""The altars of the Demon, the Elf, the Ent and the Coração Caído (tier/Kin, tier/Lair): blockstates, models, recipes, tags and texts. The
sculptures, their textures and the images of the meter come from looks3d/altares_pecas.py --export; the lair of the Dracônico, from gen_lair.py.
All five ask for the same gold, diamond and netherite at each form; only the rest of the recipe is of each lineage.

usage: python gen_altars.py      (puts its own texts in both language files; altars_lang.json keeps them for gen_assets.py)
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, 'src', 'main', 'resources')
A = os.path.join(RES, 'assets', 'comamigos_balance')
NS = 'comamigos_balance:block/'
LOADER = 'comamigos_balance:lair'

G, D, N, NB, T, E = ('minecraft:' + q for q in ('gold_block', 'diamond_block', 'netherite_ingot', 'netherite_block', 'nether_star', 'emerald_block'))
KIN = {
    'demon': dict(core='pact_altar', pieces=('demon_horns', 'demon_ram', 'demon_seal', 'demon_crown'), tool='pickaxe',
                  first=('soul_sand', 'nether_bricks', 'nether_bricks'), second=('blaze_rod', 'red_nether_bricks'), third=('crying_obsidian', 'ghast_tear'),
                  fourth=('chain', 'crying_obsidian', 'wither_skeleton_skull'), fifth='beacon',
                  names=('Altar do Pacto', 'Chifres da Pira', 'Carneiro de Osso', 'Selo de Ferro Negro', 'Coroa de Cinzas'),
                  forms=('Brasa', 'Pira', 'Círculo', 'Santuário', 'Trono de Cinzas'), place='santuário', the='O santuário', of='do santuário', in_='no santuário', treasure='oferenda',
                  how='Só um Pacto a sela: com ela na mão, junto ao altar,\nassine o Pacto Infernal com o próprio sangue\naté o selo arder por inteiro.\nSe a espera for longa, um selo se apaga.', state='Ainda sem selo.', done='Selada com o seu sangue.',
                  cold='A peça ainda não foi selada. Assine o Pacto com ela na mão, junto ao altar.', home='Longe do altar ninguém ouve o Pacto. Sele a peça no santuário.', forged='%s: selada com o seu sangue.', meter='Selo da peça',
                  blood='O altar fica mudo sob a sua mão: não reconhece o seu sangue.', young='A chama não pega. O mundo precisa chegar à segunda era.', founded='A chama azul acende. Aqui começa o seu santuário.',
                  moved='A chama acende aqui, e a do santuário antigo se apaga.', lost='O Altar do Pacto foi arrancado. O santuário se desfaz.', other='Este altar guarda o pacto de outro.', grew='O santuário arde mais alto: %s, %s.'),
    'elf': dict(core='moon_mirror', pieces=('elf_cup', 'elf_arch', 'elf_astrolabe', 'elf_diadem'), tool='pickaxe',
                first=('amethyst_block', 'glowstone', 'glowstone'), second=('glowstone', 'calcite'), third=('amethyst_block', 'ender_eye'),
                fourth=('glowstone', 'amethyst_block', 'heart_of_the_sea'), fifth='conduit',
                names=('Espelho de Luar', 'Taça do Luar', 'Arco de Ramos', 'Astrolábio', 'Diadema da Lua'),
                forms=('Espelho', 'Fonte', 'Arco', 'Observatório', 'Espelho da Lua'), place='santuário', the='O santuário', of='do santuário', in_='no santuário', treasure='oferenda',
                how='Só o luar a desperta: à noite e a céu aberto,\nperto do espelho, fique com os pés na água\ne a peça na mão até ela brilhar por inteiro.\nChuva, teto e lua nova não servem.', state='Ainda apagada.', done='Cheia de luar.',
                cold='A peça está apagada. Banhe-a de luar, com os pés na água, perto do espelho.', home='O luar daqui não basta. Banhe a peça no santuário.', forged='%s: cheia de luar.', meter='Luar da peça',
                blood='A água fica escura sob a sua mão: não reconhece o seu sangue.', young='A lua ainda não se vê na água. O mundo precisa chegar à segunda era.', founded='A lua aparece na água. Aqui começa o seu santuário.',
                moved='A lua aparece nesta água, e a do santuário antigo escurece.', lost='O Espelho de Luar foi arrancado. O santuário se desfaz.', other='Esta água guarda o luar de outro.', grew='O santuário clareia: %s, %s.'),
    'ent': dict(core='mother_seed', pieces=('ent_sprout', 'ent_knot', 'ent_mask', 'ent_crown'), tool='axe',
                first=('moss_block', '#saplings', 'bone_block'), second=('#saplings', 'moss_block'), third=('#logs', 'golden_apple'),
                fourth=('flowering_azalea', 'honeycomb_block', 'spore_blossom'), fifth='totem_of_undying',
                names=('Semente-Mãe', 'Broto Desperto', 'Nó de Raízes', 'Rosto de Casca', 'Coroa de Galhos'),
                forms=('Semente', 'Broto', 'Árvore Jovem', 'Ancião', 'Árvore-Mãe'), place='bosque', the='O bosque', of='do bosque', in_='no bosque', treasure='vida',
                how='Só a seiva a acorda: com ela na mão,\nperto da semente, crave as raízes no chão\naté o âmbar encher a madeira.\nSem raízes, a seiva escorre devagar.', state='Ainda seca.', done='Cheia da sua seiva.',
                cold='A peça está seca. Enraíze-se com ela na mão, perto da semente.', home='Esta terra não conhece a sua seiva. Enraíze-se no bosque.', forged='%s: cheia da sua seiva.', meter='Seiva da peça',
                blood='A semente dorme na sua mão: não reconhece a sua seiva.', young='A semente ainda dorme. O mundo precisa chegar à segunda era.', founded='A semente acorda. Aqui começa o seu bosque.',
                moved='A semente acorda aqui, e a do bosque antigo adormece.', lost='A Semente-Mãe foi arrancada. O bosque se desfaz.', other='Esta semente cresce por outro.', grew='O bosque cresce: %s, %s.'),
    'fallen': dict(core='broken_reliquary', pieces=('fallen_urn', 'fallen_hand', 'fallen_ribs', 'fallen_crown'), tool='pickaxe',
                   first=('polished_deepslate', 'amethyst_block', 'amethyst_block'), second=('bone_block', 'deepslate_bricks'), third=('bone_block', 'echo_shard'),
                   fourth=('chain', 'sculk', 'sculk_catalyst'), fifth='recovery_compass',
                   names=('Relicário Partido', 'Urna Rachada', 'Mão que Segura', 'Costelas Fechadas', 'Coroa Oca'),
                   forms=('Relicário', 'Urna', 'Tumba', 'Capela', 'Trono Vazio'), place='relicário', the='O relicário', of='do relicário', in_='no relicário', treasure='relíquias',
                   how='Só o Vazio a preenche: com ela na mão,\nperto do relicário, abra o Vazio\ne segure-o até as rachaduras brilharem.\nFechado o Vazio, ela esquece aos poucos.', state='Ainda oca.', done='O Vazio mora nela.',
                   cold='A peça está oca. Abra o Vazio com ela na mão, perto do relicário.', home='Aqui o Vazio passa por ela sem ficar. Preencha a peça no relicário.', forged='%s: o Vazio mora nela.', meter='Vazio da peça',
                   blood='O relicário fica em silêncio: não reconhece o seu peito.', young='Nada bate aqui ainda. O mundo precisa chegar à segunda era.', founded='Algo volta a bater. Aqui começa o seu relicário.',
                   moved='Algo volta a bater aqui, e o relicário antigo silencia.', lost='O Relicário Partido foi arrancado. O que restava se desfaz.', other='Isto não bate por você.', grew='O relicário bate mais forte: %s, %s.'),
}


def save(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write('\n')


def item(q):
    return {'tag': 'minecraft:' + q[1:]} if q[0] == '#' else {'item': q if ':' in q else 'minecraft:' + q}


def recipe(name, pattern, **key):
    save(os.path.join(RES, 'data', 'comamigos_balance', 'recipe', name + '.json'), {'type': 'minecraft:crafting_shaped', 'category': 'misc', 'pattern': list(pattern),
         'key': {k: item(v) for k, v in key.items()}, 'result': {'id': 'comamigos_balance:' + name, 'count': 1}})


def add(path, new):
    old = json.load(open(path, encoding='utf8'))['values']
    save(path, {'replace': False, 'values': old + [m for m in new if m not in old]})


lang = {}
tags = os.path.join(RES, 'data')
for kin, k in KIN.items():
    core, part = k['core'], k['core'] + '_'
    look = lambda form, **more: {'loader': LOADER, 'form': form, 'kin': kin, **more, 'render_type': 'minecraft:solid'}
    save(os.path.join(A, 'models', 'block', core + '_0.json'), look(kin + '_1', cold=True))
    for n in range(1, 6):
        save(os.path.join(A, 'models', 'block', f'{part}{n}.json'), look(f'{kin}_{n}'))
        if n > 1:
            save(os.path.join(A, 'blockstates', f'{part}{n}.json'), {'variants': {'': {'model': f'{NS}{part}{n}'}}})
    save(os.path.join(A, 'blockstates', core + '.json'), {'variants': {f'nivel={n}': {'model': f'{NS}{part}{n}'} for n in range(6)}})
    for name, form in ((core, kin + '_1'), *((p, p) for p in k['pieces'])):
        save(os.path.join(A, 'models', 'item', name + '.json'), {'parent': 'minecraft:block/block', **look(form)})
    a, top, low = k['first']
    recipe(core, ('OMO', 'GDG', 'OBO'), O=a, M=top, B=low, G=G, D=D)
    p = k['pieces']
    recipe(p[0], ('B B', 'GDG', 'OOO'), B=k['second'][0], O=k['second'][1], G=G, D=D)
    recipe(p[1], ('BNB', 'BFB', 'GDG'), B=k['third'][0], F=k['third'][1], N=N, G=G, D=D)
    recipe(p[2], ('HNH', 'CSC', 'DND'), H=k['fourth'][0], C=k['fourth'][1], S=k['fourth'][2], N=N, D=D)
    recipe(p[3], ('ETE', 'GKG', 'DND'), K=k['fifth'], E=E, T=T, G=G, D=D, N=NB)
    mine = [f'comamigos_balance:{core}'] + [f'comamigos_balance:{part}{n}' for n in range(2, 6)]
    path = os.path.join(tags, 'minecraft', 'tags', 'block', 'mineable', k['tool'] + '.json')
    if not os.path.exists(path):
        save(path, {'replace': False, 'values': []})
    add(path, mine)
    add(os.path.join(tags, 'create', 'tags', 'block', 'non_movable.json'), mine)
    # ---- texts
    lang['block.comamigos_balance.' + core] = k['names'][0]
    for q, name in zip(k['pieces'], k['names'][1:]):
        lang['item.comamigos_balance.' + q] = name
    say = lambda key, text: lang.__setitem__(f'comamigos_balance.lair.{kin}.{key}', text)
    for n, name in enumerate(k['forms'], 1):
        say(f'name.{n}', name)
    P, t = k['place'].capitalize(), k['treasure']
    enough, more = {'oferenda': ('a oferenda basta', 'mais oferendas'), 'vida': ('a vida em volta basta', 'mais vida em volta'), 'relíquias': ('as relíquias bastam', 'mais relíquias')}[t]
    for key in ('blood', 'young', 'founded', 'moved', 'lost', 'other', 'grew', 'forged', 'meter'):
        say(key, k[key])
    say('forge_home', k['home'])
    say('piece_cold', k['cold'])
    say('status', P + ' %s, %s · ' + t + ' %s de %s · %s de %s espécies')
    say('status_young', P + ' %s, %s · ' + enough + ', mas o mundo ainda é jovem para mais')
    say('status_piece', P + ' %s, %s · ' + enough + '. Falta a peça: %s')
    say('full', P + ' V, %s · ' + t + ' %s')
    say('shrank', {'oferenda': 'Falta oferenda', 'vida': 'Falta vida em volta', 'relíquias': 'Faltam relíquias'}[t] + '. ' + k['the'] + ' perde força: %s, %s.')
    say('risen', k['the'] + ' se ergue: %s, %s.')
    say('near', 'Algo se aproxima ' + k['of'] + ', vindo do %s.')
    say('room', '%s pede um chão livre de %s passos de lado e %s de altura, com ' + {'demon': 'o altar', 'elf': 'o espelho', 'ent': 'a semente', 'fallen': 'o relicário'}[kin] + ' no meio. No caminho: %s.')
    say('piece_past', k['the'] + ' já tem isto.')
    say('piece_other', 'Isto foi feito para outro sangue.')
    say('piece_early', '%s só se ergue sobre: %s.')
    say('piece_poor', '%s pede ' + more + ': %s de %s · %s de %s espécies')
    say('piece_young', 'O mundo ainda é jovem demais para isto: %s.')
    lang[f'item.comamigos_balance.lair_piece.{kin}.cold'] = f"Ergue o {k['place']}: %s.\n{k['state']} {k['how']}"
    lang[f'item.comamigos_balance.lair_piece.{kin}.ready'] = f"Ergue o {k['place']}: %s.\n{k['done']}\nEntregue-a {'à' if kin == 'ent' else 'ao'} {k['names'][0]}."
lang['comamigos_balance.lair.piece_other'] = 'Isto foi feito para outro sangue.'
save(os.path.join(HERE, 'altars_lang.json'), {q: [t, t] for q, t in sorted(lang.items())})
for f in ('pt_br', 'en_us'):                                                  # only these keys: the rest of the files is left as it is
    path = os.path.join(A, 'lang', f + '.json')
    raw = open(path, encoding='utf8', newline='').read()
    all_ = {**json.loads(raw), **lang}
    out = json.dumps(all_, ensure_ascii=False, indent=2 if raw.splitlines()[1].startswith('  ') else 1) + ('\n' if raw.endswith('\n') else '')
    open(path, 'w', encoding='utf8', newline='').write(out.replace('\n', '\r\n') if '\r\n' in raw else out)
print(len(lang), 'texts')
