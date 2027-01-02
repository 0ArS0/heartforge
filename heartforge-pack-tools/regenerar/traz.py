"""Traz do servidor uma copia do que decide.py precisa: terra, seres e dados do mundo. So le; nao escreve nem para nada la.
uso: python traz.py <pasta da copia> [nether|end]       (da raiz do repositorio; a chave vem do heartforge.env e nunca aparece)

Na segunda vez busca so o que mudou. No maximo 3 arquivos ao mesmo tempo, para nao pesar para quem esta jogando.
Deixa em momento.txt o instante da copia, e em postos.tsv os blocos que alguem pos com a mao. A copia tem dados de quem joga: nao vai ao git."""
import json
import os
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

AQUI = os.path.dirname(os.path.abspath(__file__))
E = {}
for l in open(os.environ.get('HF_ENV') or os.path.join(AQUI, '..', 'heartforge.env'), encoding='utf-8-sig'):
    if '=' in l and l.strip()[0] != '#':
        k, v = l.strip().split('=', 1)
        E[k.strip()] = v.strip().strip('"\'')
API = f"{E['RAZE_PANEL_URL'].rstrip('/')}/api/client/servers/{E['RAZE_SERVER_ID']}"
PASSO, trava, proxima = 0.35, threading.Lock(), [0.0]                                  # o painel recusa (429) quem pergunta depressa


def pede(p):
    for k in range(12):
        with trava:
            proxima[0] = max(proxima[0], time.time()) + PASSO
            vez = proxima[0]
        time.sleep(max(0, vez - time.time()))
        try:
            return json.loads(urllib.request.urlopen(urllib.request.Request(API + p, headers={'Authorization': 'Bearer ' + E['RAZE_API_KEY'], 'Accept': 'application/json'}), timeout=60).read())
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if e.code != 429 and e.code < 500:
                raise SystemExit(f'PAREI: o painel respondeu {e.code}')
            time.sleep(3 * (k + 1))
    raise SystemExit('PAREI: o painel nao atende')


def pasta(d):
    r = pede('/files/list?directory=' + urllib.parse.quote(d))
    return [(f['attributes']['name'], f['attributes']['size'], f['attributes']['modified_at']) for f in r['data'] if f['attributes']['is_file']] if r else []


def main(out, dim):
    mundo = '/world' + {'overworld': '', 'nether': '/DIM-1', 'end': '/DIM1'}[dim]
    os.makedirs(out, exist_ok=True)
    antes = time.time()
    idx = os.path.join(out, 'indice.json')
    tem = json.load(open(idx)) if os.path.exists(idx) else {}
    L = []
    for d, origem in (('region', mundo), ('entities', mundo), ('data', mundo), ('playerdata', '/world')):
        os.makedirs(os.path.join(out, d), exist_ok=True)
        for n, s, m in pasta(f'{origem}/{d}'):
            if d in ('region', 'entities') and (not n.endswith('.mca') or s <= 8192) or d == 'data' and (not n.endswith('.dat') or n.startswith('map_')) or d == 'playerdata' and not n.endswith('.dat'):
                continue
            L.append((f'{origem}/{d}/{n}', f'{d}/{n}', [s, m]))
    L += [(f'/world/{n}', n, [s, m]) for n, s, m in pasta('/world') if n == 'level.dat']
    if dim != 'overworld':
        L += [('/world/data/waystones.dat', 'data/waystones.dat', [0, time.ctime()]), ('/world/data/better_nether_portals_links.dat', 'data/better_nether_portals_links.dat', [0, time.ctime()])]
    novo = {d for _, d, _ in L}
    for d in set(tem) - novo:                                                           # saiu de la: sai da copia
        if os.path.exists(os.path.join(out, d)):
            os.remove(os.path.join(out, d))
        del tem[d]
    falta = [q for q in L if tem.get(q[1]) != q[2] or not os.path.exists(os.path.join(out, q[1]))]
    print(len(L), 'arquivos,', len(falta), 'a buscar,', sum(q[2][0] for q in falta) >> 20, 'MB', flush=True)

    def um(q):
        p = os.path.join(out, q[1])
        for k in range(4):
            try:
                u = pede('/files/download?file=' + urllib.parse.quote(q[0]))['attributes']['url']
                with urllib.request.urlopen(u, timeout=120) as r, open(p + '.parte', 'wb') as o:
                    while b := r.read(1 << 20):
                        o.write(b)
                os.replace(p + '.parte', p)
                tem[q[1]] = q[2]
                return True
            except (OSError, TypeError):
                time.sleep(5)
        return False
    bons = 0
    with ThreadPoolExecutor(3) as ex:
        for i, ok in enumerate(ex.map(um, falta), 1):
            bons += ok
            if i % 200 == 0 or i == len(falta):
                json.dump(dict(tem), open(idx, 'w'))
                print(f'{i}/{len(falta)}', flush=True)
    if bons != len(falta):
        raise SystemExit(f'PAREI: {len(falta) - bons} arquivos nao vieram. Rode de novo: continua de onde parou')
    from decide import nbt
    f, sg = os.path.join(out, 'data', 'comamigos_placed_blocks.dat'), lambda a, b: a - (1 << b) if a >> (b - 1) else a
    with open(os.path.join(out, 'postos.tsv'), 'w') as w:
        for v in nbt(f)['data'].get('spots', []) if os.path.exists(f) else []:
            v &= (1 << 64) - 1
            w.write('%d\t%d\t%d\n' % (sg(v >> 38, 26), sg(v & 0xfff, 12), sg((v >> 12) & 0x3ffffff, 26)))
    open(os.path.join(out, 'momento.txt'), 'w').write(str(int(antes) - 120))            # um pouco antes: o que foi salvo durante a copia conta como mexido, e fica
    print('pronto')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'overworld')
