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
MADE = {  # page: (how to make it, what it is made of)
    **{b: ([b + '_rig.py', '{jar}', '{out}'], [b + '.py', b + '_rig.py', b + '_anim.js', b + '_palco.js', b + '_palco.html', p + '.py', 'cavaleiro_rig.py', 'motor.js', 'covil_vol.py', 'som_palco.js', 'sons.json', 'sons.py'])
       for b, p in (('cavaleiro', 'torre'), ('sineiro', 'capela'), ('coroado', 'circulo'))},
    'torre': (['moradas.py', '{jar}', '{out}', 'torre'], PLACE + [NBT % 'torre', 'cavaleiro.py']),
    'capela': (['moradas.py', '{jar}', '{out}', 'capela'], PLACE + [NBT % 'capela', 'sineiro.py']),
    'circulo': (['moradas.py', '{jar}', '{out}', 'circulo'], PLACE + ['circulo.py', 'coroado.py'])}
GAME, DRAWN = 'Pronto no jogo de teste, ainda não publicado', 'Só desenho e animação, ainda não está no jogo'
TEXT = {  # name, where it stands, what it is, facts, the other half
    'cavaleiro': ('O Cavaleiro sem Juramento', GAME, 'Jurou guardar a torre até que alguém viesse rendê-lo. Ninguém veio, e a chama ainda queima. Ele e o cavalo já são uma coisa só.',
                  [('Onde vive', 'Torre da Última Chama'), ('Arma', 'Alabarda, e o peso do cavalo'), ('Na metade da vida', 'A chama da torre desce pela arma')], 'torre'),
    'sineiro': ('O Sineiro Afogado', GAME, 'Carrega nas costas o sino que tocava para chamar os vivos. O brejo subiu, a vila se foi, e ele continua tocando.',
                [('Onde vive', 'Capela Afogada'), ('Arma', 'O badalo na corrente, e o próprio sino'), ('Na metade da vida', 'A água sobe para buscá-lo')], 'capela'),
    'coroado': ('O Coroado do Inverno', DRAWN, 'Uma vila sem primavera coroou uma fera e pediu que ela levasse o inverno embora. Ela levou: está no peito dela.',
                [('Onde vive', 'Círculo dos Nomes'), ('Arma', 'Garras, galhada, e o gelo que nasce do chão'), ('Na metade da vida', 'O peito se abre e não fecha')], 'circulo'),
    'torre': ('A Torre da Última Chama', GAME, 'O último farol aceso da estrada velha. A fogueira no topo se vê de muito longe; quem chega perto vê também quem a guarda.',
              [('Onde nasce', 'Campos, estepes e colinas de vento'), ('Tamanho', '72 × 72 blocos, 62 de altura'), ('Quem guarda', 'O Cavaleiro sem Juramento')], 'cavaleiro'),
    'capela': ('A Capela Afogada', GAME, 'O chão cedeu e o brejo entrou pela porta. As velas do altar continuam acesas, e o sino já não está na torre.',
               [('Onde nasce', 'Pântanos e manguezais'), ('Tamanho', '80 × 80 blocos, 40 de altura'), ('Quem guarda', 'O Sineiro Afogado')], 'sineiro'),
    'circulo': ('O Círculo dos Nomes', DRAWN, 'Cada pedra segura uma corda, cada corda os nomes de uma família. Os que se ajoelharam para esperar ainda estão lá, debaixo da neve.',
                [('Onde nascerá', 'Terras de neve'), ('Tamanho', '80 × 80 blocos, 30 de altura'), ('Quem guarda', 'O Coroado do Inverno')], 'coroado')}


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
        return k, html and {'hash': h, 'pagina': html, 'nome': nome, 'estado': estado, 'pronto': estado is GAME, 'texto': texto, 'fatos': fatos, 'par': par, 'tipo': 'chefe' if k + '_rig.py' == make[0] else 'lugar'}
    with ThreadPoolExecutor(3) as pool:
        new = {k: v for k, v in pool.map(one, MADE) if v}
    with open(out + '.tmp', 'w', encoding='utf8') as f:
        json.dump(new, f, ensure_ascii=False, separators=(',', ':'))
    os.replace(out + '.tmp', out)
    return new


if __name__ == '__main__':
    refresh(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
