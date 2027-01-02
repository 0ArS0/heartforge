"""Corações tomados (Coração Caído): one table for the 53 hearts. What is written here is what the item says, what the document says, and
which nature the code gives to each heart. The effects themselves live in tier/TakenGifts.java (same numbers as the texts below).
Writes: tier/TakenKinds.java, taken_lang.json, only these keys of both language files, and the tables of docs/CORACOES-TOMADOS.md.
usage: python gen_taken.py [--check]     (--check: writes nothing, fails if something is out of step)
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'src', 'main')
DOC = os.path.join(HERE, '..', '..', 'docs', 'CORACOES-TOMADOS.md')

# nature: (name, thirst, blood)
NATURES = {'BLOOD': ('Sangue', True, True), 'SEA': ('Mar', True, True), 'FIRE': ('Fogo', False, False), 'DEATH': ('Morte', False, False),
           'STONE': ('Pedra e metal', False, False), 'SAP': ('Seiva', True, False), 'VOID': ('Vazio', False, False)}
EXCEPT = {'cornelia': (True, False), 'ashlord': (False, True), 'ender_dragon': (False, True), 'sineiro': (True, False)}      # those who are not like their nature

T = {
 'BLOOD': {
  'vampire_baron': ('O sangue da noite acorda em você na mesma hora: você se torna vampiro.', 'O sol te queima mesmo de chapéu, até restarem 2 corações. Só sangue mata a sua fome.'),
  'alpha_werewolf': ('A fera da lua acorda em você na mesma hora: você se torna lobisomem.', 'Na noite de lua cheia a fera toma o corpo: as mãos não abrem baús nem seguram armas.'),
  'yeti': ('O frio não te congela, e a neve fofa sustenta seus pés.', 'No calor do deserto e do Nether, a fome gasta o dobro.'),
  'cyclops': ('Golpes seguidos no mesmo alvo ferem 15% mais.', 'Você só enxerga bem no centro: o que vem dos lados e das costas fere 15% mais.'),
  'minotaur': ('Correr por 3 s junta uma investida: o primeiro inimigo no caminho leva 2 corações de dano e voa longe.', 'Em corredor estreito e sem céu você perde o rumo e anda 15% mais devagar.'),
  'frostmaw': ('A cada 4 s, um golpe firme solta uma rajada de gelo que fere e atrasa quem está em volta do alvo.', 'O sono não te descansa: você acorda fraco por 2 min.'),
  'krampus': ('Um em cada cinco inimigos que você mata larga algo a mais.', 'Ele cobra o presente: a cada amanhecer, 3 de fome a menos.'),
  'amarok': ('Você corre 10% mais, e outros 10% à noite.', 'Ferido, você uiva sem querer e chama os inimigos a até 24 blocos.'),
  'coroado': ('Abaixo de 40% da vida, o inverno sai do seu peito: quem está a até 5 blocos congela por 2 s. Repousa 90 s.', 'O que passou pelo fogo já não te serve: carne e peixe assados alimentam 30% menos.'),
  'umvuthi': ('Sob o sol aberto, meio coração volta a cada 6 s.', 'No escuro total, a luz do peito te entrega: os inimigos a até 24 blocos te enxergam.'),
  'sandworm': ('Você cava terra e areia duas vezes e meia mais rápido.', 'Seu passo é pesado: agachar não esconde mais você.')},
 'SEA': {
  'cornelia': ('Você respira debaixo da água.', 'Cada dia inteiro sem tocar água custa 1 coração, até 3. Molhar-se devolve todos.'),
  'maze_mother': ('Debaixo da água, você enxerga até o fundo.', 'Longe da água, um golpe faz o mundo ondular por alguns segundos.'),
  'scylla': ('Na água ou na chuva, a cada 3 s um golpe solta uma descarga que salta para outro inimigo.', 'Na tempestade, os raios procuram por você. Nunca tiram seus 2 últimos corações.'),
  'leviathan': ('Na água, você resiste a 15% do dano.', 'Fora dela, a sede chega duas vezes mais rápido.'),
  'kraken': ('Agache e chame o Vazio mirando um inimigo a até 8 blocos: um tentáculo o arrasta até você. Repousa 30 s.', 'Barco nenhum te aguenta: em 5 s ele te larga na água.'),
  'sea_serpent': ('Você nada 30% mais rápido.', 'Fogo te fere 25% mais.'),
  'sineiro': ('O inimigo que você derruba dobra o sino: você e os companheiros a até 12 blocos recuperam 1 coração. Repousa 20 s.', 'Depois da badalada os braços pesam: por 4 s, seus golpes ferem 20% menos.')},
 'FIRE': {
  'ignis': ('Seus golpes põem fogo no alvo por 3 s.', 'Mergulhar apaga você: meio coração por segundo, até restarem 2.'),
  'monstrosity': ('Nada te empurra.', 'Você anda 10% mais devagar, e 20% na chuva.'),
  'scorched_sentinel': ('Fogo e lava ferem só metade.', 'Seus passos deixam cinza, e os inimigos te percebem de 30% mais longe.'),
  'ashlord': ('Fogo não te fere, e a lava fere só metade. Ali corre sangue: você pode ser mordido.', 'Carne e peixe crus queimam na sua mão: só desce o que passou pelo fogo.'),
  'forja': ('Cada golpe certeiro, sem 3 s de pausa, acelera o compasso: o seguinte fere 3% mais, até 18%.', 'Perdido o compasso, o ferro esfria: por 6 s seus golpes ferem 15% menos.'),
  'tyros': ('Com menos de metade da vida, você fere 15% mais.', 'Cada golpe dado nesse estado também gasta a sua fome.'),
  'abaddon': ('Você fere 12% mais, sempre.', 'Toda cura chega 20% menor.'),
  'cavaleiro': ('Com um companheiro a até 12 blocos, tudo te fere 12% menos.', 'Sem ninguém por perto, tudo te fere 10% mais.')},
 'DEATH': {
  'dwarf_king': ('Debaixo da terra, você minera 15% mais rápido.', 'Cobiça: ao trocar o que tem na mão, seus dedos demoram 1 s para largar, e os golpes saem fracos.'),
  'bonescaller': ('A cada 60 s, um inimigo que você mata se ergue como esqueleto e luta por você durante 30 s.', 'Lobos sem dono te atacam assim que sentem o cheiro.'),
  'black_charro': ('À noite, sua montaria corre 20% mais.', 'Todo aldeão cobra 25% mais caro de você.'),
  'dead_king': ('O primeiro golpe em cada inimigo fere 20% mais.', 'Poção de cura ou de regeneração te queima por dentro: 2 corações, sem tirar os 2 últimos.'),
  'night_lich': ('No ar, segure o passo agachado e você desce devagar.', 'A luz do dia apaga o que você guardou: 1 de essência por minuto sob o sol.'),
  'helvar': ('Erguer o escudo no instante do golpe devolve 40% dele a quem o deu.', 'Correr por 5 s com um inimigo no encalço te enfraquece.'),
  'wither': ('Seus golpes apodrecem o alvo por 3 s.', 'Sua carne também apodrece: parado por 30 s, você perde meio coração a cada 10 s, até restarem 5.'),
  'maledictus': ('Agache e chame o Vazio com um inimigo na mira, a até 6 blocos: você o atravessa num passo. Repousa 20 s.', 'O espelho cobra: um em cada dez golpes seus volta com um quarto da força.'),
  'dread_lich': ('Mortos-vivos comuns te ignoram até você ferir um deles.', 'Nenhum fogo te aquece: em lugar gelado, o frio pesa nas pernas e embaça a vista.'),
  'dread_queen': ('Quem te fere de perto fica lento por 2 s.', 'O calor do Nether e do deserto tira 2 corações enquanto durar.'),
  'ancient_remnant': ('Areia nenhuma te atrasa, e você ganha 2 de armadura.', 'Seu corpo só se refaz sozinho quando você está parado.'),
  'rei': ('Abaixo de 30% da vida, quem te fere de perto afunda na areia e não sai do lugar por 2 s. Repousa 15 s.', 'Sua garganta é pó: tudo o que você bebe demora o dobro para descer.')},
 'STONE': {
  'warborn_aegis': ('Machado nenhum derruba o seu escudo.', 'Depois de aparar um golpe, 2 s de passo pesado.'),
  'wroughtnaut': ('O que vem pela frente fere 10% menos.', 'O que vem pelas costas fere 20% mais.'),
  'gauntlet': ('Cada quarto golpe é um soco que arremessa.', 'Mãos pesadas: o arco demora 25% mais para armar.'),
  'sculptor': ('Pedra se quebra na sua mão vazia como sob uma picareta.', 'Você cai como pedra: a queda fere 50% mais.'),
  'cogwork': ('Cada inimigo morto conserta um pouco o que está na sua mão.', 'Você precisa de corda: um dia inteiro sem pó de redstone na bolsa e o passo emperra, 15% mais lento.'),
  'atlante': ('Caia agachado de 4 blocos ou mais e você pousa como a estrela: a queda não te fere, e quem está a até 4 blocos leva 3 corações e voa longe. Repousa 30 s.', 'O céu ainda pesa nos seus ombros: seus saltos são mais baixos, e a queda de quem não se agacha fere 30% mais.'),
  'harbinger': ('Agache e chame o Vazio mirando um inimigo a até 20 blocos: um raio de 4 corações o atinge. Repousa 45 s.', 'Depois do raio você superaquece: 5 s de passo muito pesado.')},
 'SAP': {
  'lord_pumpkinhead': ('À noite, criaturas fracas fogem de você.', 'Machado te fere 30% mais.'),
  'gaia': ('De pé sobre a grama e sem lutar, meio coração volta a cada 6 s.', 'Longe do verde, no Nether, no Fim ou debaixo da terra, seu corpo não se refaz sozinho.'),
  'void_blossom': ('Espinhos: quem te fere de perto leva 15% de volta.', 'Você desabrocha: ao cair abaixo de metade da vida, o próprio veneno te toma por 4 s.'),
  'orchid_queen': ('Você salta mais alto, e as abelhas por perto te defendem.', 'Na neve e no frio, seus golpes perdem 15% da força.'),
  'espantalho': ('Parado por 3 s, você é só palha: as criaturas te notam de um terço da distância.', 'Palha queima: o fogo te fere 30% mais.')},
 'VOID': {
  'ender_dragon': ('Você ganha 2 corações. Ali corre sangue: você pode ser mordido.', 'Cristais que explodem e flechas de luz ferem 50% mais.'),
  'ender_guardian': ('Projéteis ferem 20% menos.', 'Cada salto de pérola custa 2 corações, sem tirar os 2 últimos.'),
  'warden': ('No escuro, você sente quem se move a até 16 blocos.', 'Em lugar claro, a vista escurece.'),
  'doppelganger': ('A cada 90 s, um golpe erra você e acerta a sombra.', 'Uma vez por noite, a sua sombra se ergue e te ataca.'),
  'pedra': ('O que atiram em você pela frente volta a quem atirou. Repousa 8 s.', 'Depois de cada uma o olho se fecha: por 4 s você mal enxerga e anda devagar.'),
  'obsidilith': ('Parado, nada te empurra e você ganha 4 de armadura.', 'Você não nada: na água, afunda.')}}
ACTIVE = ('kraken', 'maledictus', 'harbinger')                           # used with the crouched key, one at a time

CHORDS = {                                                               # two natures that understand each other: (id, name, effect)
 ('BLOOD', 'DEATH'): ('funeral', 'Sangue Fúnebre', 'Ferir um morto-vivo, ou quem está apodrecendo, devolve um pouco de vida: até meio coração a cada 3 s.'),
 ('BLOOD', 'FIRE'): ('fever', 'Febre', 'Ferido, seus golpes ficam 8% mais rápidos por 4 s.'),
 ('BLOOD', 'SEA'): ('tide', 'Maré Alta', 'Em noite de lua cheia, a fome gasta metade.'),
 ('BLOOD', 'SAP'): ('graft', 'Enxerto', 'Comer fruta, baga ou legume devolve meio coração, uma vez a cada 10 s.'),
 ('SEA', 'FIRE'): ('steam', 'Vapor', 'Entrar na água solta uma nuvem: por 4 s, os inimigos a até 5 blocos te perdem de vista. Repousa 30 s.'),
 ('SEA', 'STONE'): ('anchor', 'Âncora', 'Parado, nada te empurra.'),
 ('FIRE', 'STONE'): ('forge', 'Forja', 'Sua armadura se gasta 25% menos.'),
 ('DEATH', 'VOID'): ('hush', 'Silêncio', 'Agachado, as criaturas só te notam 25% mais de perto.'),
 ('SAP', 'DEATH'): ('mulch', 'Adubo', 'O inimigo que você mata faz crescer até três pés da plantação em volta. Repousa 5 s.'),
 ('STONE', 'VOID'): ('gravity', 'Gravidade', 'Quem o Vazio aberto prende fica preso 1 s a mais.'),
}
SAY = {                                                                  # everything else that is said about them
 'title': 'No seu peito:', 'last': 'Bate até você cair.', 'leaves': 'O peito está cheio. Sai: %s', 'fits': 'Há lugar no peito.',
 'same': 'Este coração já bate em você.', 'early': 'O mundo ainda é jovem demais para este coração bater.',
 'sneak': 'Este coração serve à forja. Agache para tomá-lo mesmo assim.',
 'took': '%s bate no seu peito.', 'swapped': '%s bate no seu peito. Desfez-se: %s.', 'nature': 'Natureza: %s', 'held': 'No peito: %s', 'none': 'O peito está vazio.',
 'sign': 'O que bate no peito', 'feel': 'Sentir os corações do peito (segure)',
 'chord': 'Acorde: %s', 'makes': 'Com o %s, forma um acorde. %s: %s',
 'beast': 'A fera não sabe usar isto.', 'raw': 'Cru, isto queima na sua mão.', 'boat': 'O barco não te aguenta.', 'dream': 'O sono não te descansou.',
 'shadow': 'A sua sombra se levantou.', 'rest': 'O coração repousa por mais %s s.', 'miss': 'O golpe atravessou a sua sombra.',
 'asleep': 'O sangue que você tomou adormece.', 'awake': 'O sangue que dormia acorda.', 'shadow_name': 'Sua sombra', 'bones_name': 'Ossos leais',
}


def java():
    row = lambda i, n: '            new Kind("%s", Nature.%s, %s, %s)' % (i, n, *(str(b).lower() for b in EXCEPT.get(i, NATURES[n][1:])))
    return ('package dev.porting.balance.tier;\n\nimport java.util.List;\nimport java.util.Map;\nimport java.util.stream.Collectors;\nimport java.util.stream.Stream;\n\n'
            '/** Generated by gen_taken.py. Do not edit. */\npublic final class TakenKinds {\n    private TakenKinds() {}\n\n'
            '    public enum Nature { ' + ', '.join(NATURES) + ' }\n\n'
            '    /** thirst: the body needs water again; blood: it can be bitten. */\n    public record Kind(String id, Nature nature, boolean thirst, boolean blood) {}\n\n'
            '    public static final Map<String, Kind> ALL = Stream.of(\n' + ',\n'.join(row(i, n) for n, hs in T.items() for i in hs) +
            ').collect(Collectors.toUnmodifiableMap(Kind::id, k -> k));\n\n'
            '    /** What two natures make together. */\n    public record Chord(String id, Nature a, Nature b) {}\n\n'
            '    public static final List<Chord> CHORDS = List.of(\n' + ',\n'.join('            new Chord("%s", Nature.%s, Nature.%s)' % (c[0], *k) for k, c in CHORDS.items()) + ');\n}\n')


def lang():
    out = {'comamigos_balance.taken.' + k: v for k, v in SAY.items()}
    out |= {'comamigos_balance.taken.nature.' + k.lower(): v[0] for k, v in NATURES.items()}
    for hs in T.values():
        for i, (gift, curse) in hs.items():
            out[f'comamigos_balance.taken.{i}.gift'], out[f'comamigos_balance.taken.{i}.curse'] = gift, curse
    for i, name, effect in CHORDS.values():
        out[f'comamigos_balance.taken.chord.{i}'], out[f'comamigos_balance.taken.chord.{i}.does'] = name, effect
    return dict(sorted(out.items()))


def document(text, tiers, names):
    for n, hs in T.items():
        rows = '| Coração | Era | Dom | Maldição |\n|---|---:|---|---|\n' + ''.join(f'| {names[i]} | {tiers[i]} | {g} | {c} |\n' for i, (g, c) in hs.items())
        text, k = re.subn(r'(### %s\n\n)\| Coração \|.*?\n(?=\n)' % re.escape(NATURES[n][0]), lambda m: m[1] + rows, text, flags=re.S)
        assert k == 1, n
    rows = '| Par | Acorde | Efeito |\n|---|---|---|\n' + ''.join(f'| {NATURES[a][0]} + {NATURES[b][0]} | {n} | {t} |\n' for (a, b), (_, n, t) in CHORDS.items())
    text, k = re.subn(r'\| Par \|.*?\n(?=\n)', lambda m: rows, text, flags=re.S)
    assert k == 1
    return text


def main():
    check, stale = '--check' in sys.argv, []

    def put(path, text):
        old = open(path, encoding='utf8', newline='').read() if os.path.exists(path) else ''
        if old.replace('\r\n', '\n') == text:
            return
        stale.append(os.path.relpath(path, HERE))
        if not check:
            open(path, 'w', encoding='utf8', newline='').write(text.replace('\n', '\r\n') if '\r\n' in old else text)
    defs = re.findall(r'Def\("(\w+)_heart", (\d)', open(os.path.join(SRC, 'java/dev/porting/balance/tier/BossHeartIds.java'), encoding='utf8').read())
    tiers = dict(defs)
    mine = [i for hs in T.values() for i in hs]
    assert sorted(mine) == sorted(tiers), set(mine) ^ set(tiers)
    texts = lang()
    pt = json.load(open(os.path.join(SRC, 'resources/assets/comamigos_balance/lang/pt_br.json'), encoding='utf8'))
    names = {i: re.sub(r'^Coração d[eoa] ', '', pt[f'item.comamigos_balance.{i}_heart']) for i in mine}
    put(os.path.join(SRC, 'java/dev/porting/balance/tier/TakenKinds.java'), java())
    put(os.path.join(HERE, 'taken_lang.json'), json.dumps({k: [v, v] for k, v in texts.items()}, ensure_ascii=False, indent=1) + '\n')
    for f in ('pt_br', 'en_us'):                                         # only these keys: the rest of the files is left as it is
        path = os.path.join(SRC, 'resources/assets/comamigos_balance/lang', f + '.json')
        raw = open(path, encoding='utf8', newline='').read().replace('\r\n', '\n')
        kept = {k: v for k, v in json.loads(raw).items() if not k.startswith('comamigos_balance.taken.') or k in texts}
        put(path, json.dumps({**kept, **texts}, ensure_ascii=False, indent=2 if raw.splitlines()[1].startswith('  ') else 1) + ('\n' if raw.endswith('\n') else ''))
    put(DOC, document(open(DOC, encoding='utf8').read(), tiers, names))
    print(len(mine), 'corações,', len(texts), 'textos;', 'fora de passo:' if check else 'escritos:', ', '.join(stale) or 'nada')
    sys.exit(bool(check and stale))


if __name__ == '__main__':
    main()
