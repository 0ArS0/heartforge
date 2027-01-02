"""The guardians and their places for the gallery (galeria.py embeds what this writes).   usage: python guardioes_galeria.py <guardioes.json> [game jar]
Each page is whole by itself, squeezed, and is made again only when what it comes from changed."""
import base64
import gzip
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
NBT = '../src/main/resources/data/comamigos_balance/structure/guardian/%s.nbt'
PLACE = ['moradas.py', 'morada_palco.html', 'cavaleiro_rig.py', 'covil_vol.py', 'torre.py']
ULTIMOS = ['ultimos_rig.py', 'ultimos_motor.js', 'ultimos_palco.js', 'ultimos_palco.html', 'fim.py', 'cavaleiro_rig.py', 'motor.js', 'covil_vol.py', 'som_palco.js', 'sons.json', 'sons.py']
VARETH = ['vareth.py', 'vareth_corpo.js', 'vareth_gestos.js', 'vareth_palco.js', 'catedral.py', 'catedral.js']
MADE = {  # page: (how to make it, what it is made of)
    'azhur': (['ultimos_rig.py', '{jar}', '{out}', 'azhur'], ['azhur.py', 'azhur_anim.js', 'azhur_memoria.js', 'vareth1_anim.js', *VARETH, *ULTIMOS]),
    'vareth1': (['ultimos_rig.py', '{jar}', '{out}', 'vareth1'], ['vareth1_anim.js', *VARETH, *ULTIMOS]),
    'vareth2': (['ultimos_rig.py', '{jar}', '{out}', 'vareth2'], ['vareth2.py', 'vareth2_anim.js', *VARETH, *ULTIMOS]),
    'vareth3': (['ultimos_rig.py', '{jar}', '{out}', 'vareth3'], ['vareth3.py', 'vareth3_anim.js', 'vareth3_palco.js', *VARETH, *ULTIMOS]),
    **{b: ([b + '_rig.py', '{jar}', '{out}'], [b + '.py', b + '_rig.py', b + '_anim.js', b + '_foice.js', b + '_palco.js', b + '_palco.html', p + '.py', 'cavaleiro_rig.py', 'motor.js', 'covil_vol.py', 'som_palco.js', 'sons.json', 'sons.py'])
       for b, p in (('cavaleiro', 'torre'), ('sineiro', 'capela'), ('coroado', 'circulo'), ('espantalho', 'seara'))},
    'rei': (['rei_rig.py', '{jar}', '{out}'], ['andor.py', 'rei_rig.py', 'rei_anim.js', 'rei_palco.js', 'rei_palco.html', 'poco.py', 'cavaleiro_rig.py', 'motor.js', 'covil_vol.py', 'som_palco.js', 'sons.json', 'sons.py']),
    **{b: (['ultimos_rig.py', '{jar}', '{out}', b], [b + '.py', b + '_anim.js', *ULTIMOS]) for b in ('atlante', 'pedra', 'forja')},
    'andante': (['cavaleiro_rig.py', '{jar}', '{out}', 'andante'], ['cavaleiro.py', 'cavaleiro_rig.py', 'cavaleiro_anim.js', 'andante_anim.js', 'cavaleiro_palco.js', 'cavaleiro_palco.html', 'torre.py', 'motor.js', 'covil_vol.py', 'som_palco.js', 'sons.json', 'sons.py']),
    'torre': (['moradas.py', '{jar}', '{out}', 'torre'], PLACE + [NBT % 'torre', 'cavaleiro.py']),
    'capela': (['moradas.py', '{jar}', '{out}', 'capela'], PLACE + [NBT % 'capela', 'sineiro.py']),
    'circulo': (['moradas.py', '{jar}', '{out}', 'circulo'], PLACE + [NBT % 'circulo', 'coroado.py']),
    'seara': (['moradas.py', '{jar}', '{out}', 'seara'], PLACE + [NBT % 'seara', 'espantalho.py']),
    'praca': (['moradas.py', '{jar}', '{out}', 'praca'], PLACE + [NBT % 'praca', 'atlante.py']),
    'nave': (['moradas.py', '{jar}', '{out}', 'nave'], PLACE + [NBT % 'nave', 'forja.py']),
    'poco': (['moradas.py', '{jar}', '{out}', 'poco'], PLACE + [NBT % 'poco', 'andor.py'])}
GAME = 'Já está no jogo'
NOVO, ANTIGO = 'Para você validar: ainda não está no jogo', 'Versão antiga, sai do jogo quando a nova for aprovada'
TEXT = {  # name, where it stands, what it is, facts, the other half
    'azhur': ('O Olho do Abismo', NOVO, 'Azhur, a Testemunha do Primeiro Pecado. Viu cair a primeira companhia e nunca mais pôde fechar. Agora olha quem chega carregando um coração.',
              [('Onde vive', 'No Abismo, preso por quatro correntes'), ('Primeira fase', 'Preso nos anéis: olhar, memória e lágrimas'), ('Segunda fase', 'Os anéis caem e ele caça, com nervos e olhos menores'), ('Terceira fase', 'O céu de dentro dele toma o lugar do céu de fora'), ('Quando cai', 'Mostra a última coisa que viu: um homem com uma espada')], None),
    'vareth1': ('Vareth, 1ª fase', NOVO, 'O Primeiro Forjado. O martelo para, as portas abrem, e antes dele chega o som da espada no chão.',
                [('Onde vive', 'A catedral dentro da montanha, onde a Forja trabalha'), ('Como anda', 'Devagar, a espada nas duas mãos, apoiada no ombro'), ('Ao longo da fase', 'A armadura racha, a ombreira quebra, a mão treme'), ('Como termina', 'Crava a espada e tenta segurar o próprio coração')], None),
    'vareth2': ('Vareth, 2ª fase', NOVO, 'O Coração Insaciável. Ele arranca o elmo, e o braço que cresce já não é dele.',
                [('Arma', 'A espada em uma mão, a garra na outra'), ('O que muda', 'Corre, agarra, rasga, bebe da fornalha'), ('Ao mudar', 'Nada o fere, e ele se refaz inteiro'), ('Como termina', 'A espada se parte, e a Forja responde')], None),
    'vareth3': ('HEARTFORGE, 3ª fase', NOVO, 'A Forja de Corações. Vareth nunca foi o dono dela: foi o primeiro combustível.',
                [('Tamanho', 'De 12 a 15 blocos, quatro braços, oito corações'), ('Arma', 'O próprio corpo, as correntes e o martelo da montanha'), ('Onde ferir', 'Nos corações, quando as costelas abrem'), ('Quando cai', 'Sobra um homem ajoelhado, e o Coração Primordial')], None),
    'cavaleiro': ('O Último da Vigília', GAME, 'Jurou guardar a torre até que alguém viesse rendê-lo. Ninguém veio, e a chama ainda queima. Ele e o cavalo já são uma coisa só.',
                  [('Onde vive', 'Torre da Última Chama'), ('Arma', 'Alabarda, e o peso do cavalo'), ('Na metade da vida', 'A chama da torre desce pela arma')], 'torre'),
    'andante': ('O Último da Vigília, a pé', GAME, 'O cavalo cai antes. Ele se levanta das cinzas, tira a lança do chão e continua: o juramento nunca foi do cavalo.',
                [('Onde vive', 'Torre da Última Chama'), ('Quando aparece', 'Quando o cavalo que o carrega cai'), ('Arma', 'Alabarda e escudo, mais rápido e mais baixo')], 'torre'),
    'sineiro': ('O Sino dos Afogados', GAME, 'Carrega nas costas o sino que tocava para chamar os vivos. O brejo subiu, a vila se foi, e ele continua tocando.',
                [('Onde vive', 'Capela Afogada'), ('Arma', 'O badalo na corrente, e o próprio sino'), ('Na metade da vida', 'A água sobe para buscá-lo')], 'capela'),
    'coroado': ('O Inverno Cativo', GAME, 'Uma vila sem primavera coroou uma fera e pediu que ela levasse o inverno embora. Ela levou: está no peito dela.',
                [('Onde vive', 'Círculo dos Nomes'), ('Arma', 'Garras, galhada, e o gelo que nasce do chão'), ('Na metade da vida', 'O peito se abre e não fecha'), ('Quando cai', 'A neve derrete e a primavera chega ao Círculo')], 'circulo'),
    'espantalho': ('A Fome de Palha', GAME, 'Foi posto no campo para que nada tocasse no trigo. A vila morreu de fome olhando a seara madura, e ele continua cumprindo.',
                   [('Onde vive', 'Seara que Ninguém Colheu'), ('Arma', 'A foice grande, as foices da mão e os corvos'), ('Na metade da vida', 'O trigo das costas dele pega fogo'), ('Quando cai', 'O campo inteiro amadurece e pode, enfim, ser colhido')], 'seara'),
    'rei': ('O Rei da Última Gota', GAME, 'Morreu de sede a caminho do poço. Prometeram não o baixar antes de chegar à água, e nove mortos ainda o carregam.',
            [('Onde vive', 'Poço do Fim da Estrada'), ('Arma', 'A espada que sai do andor, os jarros e a sede'), ('Na metade da vida', 'O andor cai, e ele vem rastejando'), ('Quando cai', 'A água volta ao poço')], 'poco'),
    'atlante': ('O Peso do Céu', GAME, 'Uma cidade inteira morreria esmagada, e ele ergueu os braços. Está segurando desde então. Ninguém nunca perguntou o que aconteceria se largasse.',
                [('Onde vive', 'A Praça Onde o Céu Caiu'), ('Arma', 'A estrela, e o peso de tudo em volta'), ('Na metade da vida', 'Ele larga. Ela não cai'), ('Quando cai', 'Ele a põe no chão, devagar')], 'praca'),
    'pedra': ('O Que Dormia na Pedra', ANTIGO, 'A pedra que todos achavam que era o fim era só uma pálpebra.',
              [('Onde vive', 'Nas ilhas do fim, dentro da pedra negra'), ('Arma', 'As próprias lajes: muro, lança, jaula, roda'), ('Na metade da vida', 'O olho deita, e vira boca'), ('Quando cai', 'As mãos dela o fecham, e pela rachadura se vê uma forja acesa')], None),
    'forja': ('A Forja de Corações', ANTIGO, 'Foi aqui que todos eles foram feitos. Ela ainda trabalha.',
              [('Onde vive', 'Do outro lado da pedra'), ('Arma', 'Martelo, punho, e as armas de quem já caiu'), ('Segunda fase', 'Tira do próprio peito a lança, o sino, a foice e a espada'), ('Terceira fase', 'Arranca o coração e luta com ele na mão'), ('Quando cai', 'Dá a última martelada, e é nela mesma')], 'nave'),
    'torre': ('A Torre da Última Chama', GAME, 'O último farol aceso da estrada velha. A fogueira no topo se vê de muito longe; quem chega perto vê também quem a guarda.',
              [('Onde nasce', 'Campos, estepes e colinas de vento'), ('Tamanho', '72 × 72 blocos, 62 de altura'), ('Quem guarda', 'O Último da Vigília')], 'cavaleiro'),
    'capela': ('A Capela Afogada', GAME, 'O chão cedeu e o brejo entrou pela porta. As velas do altar continuam acesas, e o sino já não está na torre.',
               [('Onde nasce', 'Pântanos, rios, baixadas e matas escuras'), ('Tamanho', '80 × 80 blocos, 40 de altura'), ('Quem guarda', 'O Sino dos Afogados')], 'sineiro'),
    'circulo': ('O Círculo dos Nomes', GAME, 'Cada pedra segura uma corda, cada corda os nomes de uma família. Os que se ajoelharam para esperar ainda estão lá, debaixo da neve.',
                [('Onde nasce', 'Planícies, taigas e encostas de neve'), ('Tamanho', '80 × 80 blocos, 31 de altura'), ('Quem guarda', 'O Inverno Cativo')], 'coroado'),
    'seara': ('A Seara que Ninguém Colheu', GAME, 'O trigo ainda está de pé, e a mesa da ceia ainda está posta. Ao longo do caminho, uma cruz para cada um que tentou colher.',
              [('Onde nasce', 'Campos e estepes'), ('Tamanho', '72 × 72 blocos, 34 de altura'), ('Quem guarda', 'A Fome de Palha')], 'espantalho'),
    'poco': ('O Poço do Fim da Estrada', GAME, 'Um gigante de pedra despeja um jarro de onde não cai nada. Em volta, os jarros de todos que chegaram e não puderam voltar.',
             [('Onde nasce', 'Desertos'), ('Tamanho', '84 × 84 blocos, 35 de altura'), ('Quem guarda', 'O Rei da Última Gota')], 'rei'),
    'praca': ('A Praça Onde o Céu Caiu', GAME, 'As casas em volta estão partidas, e a do meio nunca chegou a cair. As pessoas saíram correndo e ninguém voltou para agradecer.',
              [('Onde nasce', 'Matas claras'), ('Tamanho', '88 × 88 blocos, 34 de altura'), ('Quem guarda', 'O Peso do Céu')], 'atlante'),
    'nave': ('A Nave da Forja', GAME, 'Não fica em terra nenhuma. Chega-se pela rachadura que a pedra deixa, e sai-se pela outra, ao lado da porta.',
             [('Onde fica', 'Do outro lado da pedra'), ('Tamanho', '88 × 88 blocos, 45 de altura'), ('Quem guarda', 'A Forja de Corações')], 'forja')}


def find_jar():
    import hfpaths
    f = hfpaths.HF_ATL + 'libraries/net/minecraft/client/1.21.1/client-1.21.1.jar'
    return f if os.path.exists(f) else None


def refresh(out, jar=None):
    """Brings guardioes.json up to date; without the game's own jar, what was there stays."""
    jar = jar or find_jar()
    old = json.load(open(out, encoding='utf8')) if os.path.exists(out) else {}

    def one(k):
        make, src = MADE[k]
        h = hashlib.sha256(b''.join(open(os.path.join(HERE, f), 'rb').read() for f in src if os.path.exists(os.path.join(HERE, f)))).hexdigest()
        was = old.get(k, {})
        html = was.get('pagina')
        if was.get('hash') != h and jar:
            f = os.path.join(tempfile.mkdtemp(), k + '.html')
            subprocess.run([sys.executable, '-X', 'utf8', '-B', os.path.join(HERE, make[0]), *[a.format(jar=jar, out=f) for a in make[1:]]], check=True, stdout=subprocess.DEVNULL)
            html = base64.b64encode(gzip.compress(open(f, 'rb').read(), 9, mtime=0)).decode()
            os.remove(f)
            os.rmdir(os.path.dirname(f))
            print('Gerado', k, len(html) >> 10, 'KB', flush=True)
        else:
            h = was.get('hash')
        nome, estado, texto, fatos, par = TEXT[k]
        return k, html and {'hash': h, 'pagina': html, 'nome': nome, 'estado': estado, 'pronto': estado in (GAME, ANTIGO), 'texto': texto, 'fatos': fatos, 'par': par, 'tipo': 'lugar' if make[0] == 'moradas.py' else 'chefe'}
    with ThreadPoolExecutor(3) as pool:
        new = {k: v for k, v in pool.map(one, MADE) if v}
    with open(out + '.tmp', 'w', encoding='utf8') as f:
        json.dump(new, f, ensure_ascii=False, separators=(',', ':'))
    os.replace(out + '.tmp', out)
    return new


if __name__ == '__main__':
    refresh(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
