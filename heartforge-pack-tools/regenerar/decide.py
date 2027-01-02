"""Decide, chunk a chunk, o que fica e o que pode renascer, a partir do resumo de Varre.java. Nao toca em mundo nenhum.
uso: python decide.py <pasta da copia, de traz.py> <pasta do resumo> <overworld|nether|end> <pasta de saida>
Saida: decisao.json (construcoes, numeros), chunks.tsv (x z classe), heartforge_regen_lista.bin e .txt (a ordem, em modo simular).

Fica tudo o que tem sinal de gente, com folga em volta. Na duvida, fica. A regra principal: um bloco que nunca apareceu nos
chunks em que ninguem esteve, para a mesma estrutura e a mesma faixa de altura, foi alguem que pos.
"""
import collections
import functools
import glob
import gzip
import hashlib
import io
import json
import os
import re
import struct
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
FOLGA = 4            # chunks em volta de uma construcao (64 blocos)
FOLGA_PONTO = 1      # em volta de um marco, portal, corpo ou bicho
FOLGA_GENTE = 4      # em volta de onde alguem parou, dorme, e do ponto inicial do mundo
RARO = 2e-4          # menos que isto dos chunks virgens = nao nasce sozinho
POUCOS = 40          # com menos amostras que isto, a estrutura usa o que se sabe de todas as outras
DEPRESSA = 3600      # tres minutos: ninguem ergue nada em menos, a nao ser que haja bloco posto a mao
FORTE, FRACO = 6, 60 # pontos que fazem de um lugar uma construcao: blocos de obra, ou blocos de passagem postos a mao
BASE = 200           # blocos postos a mao: e casa de alguem, e a folga cresce
FOLGA_BASE = 6
MAO = 1.5            # blocos por segundo que alguem ergue, com folga: mais que isto no tempo em que houve gente perto, nasceu sozinho
MORADA_RAIO = 5      # chunks que uma morada de guardiao ocupa em volta de onde comeca
MORADA = 36000       # meia hora com gente: fica, ainda que pareca estrutura do mundo
TEMPO = 72000        # uma hora com gente por perto: fica, mesmo sem obra nenhuma a vista
# O que muda sem ninguem construir: cresce, queima, escorre, cai, congela, e dragao passando.
NATUREZA = re.compile(r'(leaves|_log|_wood|hyphae|stem|sapling|propagule|vines?|vines_plant|roots?|mushroom|mushroom_block|mushroom_colony|fungus|flower|petals|grass|fern|bush|moss\w*|lichen|azalea|dripleaf\w*|aloe_vera|'
                      r'cactus|sugar_cane|bamboo|kelp\w*|seagrass|pickle|coral\w*|lily_pad|ash|fire|snow\w*|ice|water|lava|bubble_column|air|obsidian|cobblestone|stone|basalt|blackstone|dirt|mud|sand|gravel|clay|podzol|mycelium|farmland|path|dirt_path|'
                      r'ore|debris|deepslate|granite|diorite|andesite|tuff|calcite|dripstone\w*|sculk\w*|cobweb|web|egg|turtle_egg|frogspawn|bee_nest|beehive|slime|resin\w*|geode\w*|amethyst\w*|bud|cluster|'
                      r'spawner|portal|structure_void|barrier|light|moving_piston|cocoa|berries|berry_bush|pumpkin|melon|stem|\w*nylium|magma_block|glowstone|soul_soil|netherrack|end_stone|chorus\w*|bone_block|pile|nest|block_of_\w*egg|'
                      r'suspicious_\w+|black_argillite|rooted_dirt|podzol|sponge|\w+_fruit|\w*corundum|\w*speleothem|\w+_patch|\w*puddle|\w+_natural|\w*pebble|termite_mound\w*|\w*petal_block|icicle|urn|'
                      r'\w*(tulip|peony|lilac|daisy|crocus|anemone|allium|iris|orchid|rose|cattail|cattail_sprout|lily_pads|water_silk|begonia|guzmania|sage|bluet|daffodil|dandelion|cornflower|bistort|wolfsbane|delphinium|lily|lily_of_the_valley|richea|'
                      r'milkcap|blewit|fungi|slipper|foxglove|lavender|belladonna|mandrake|branch|wild_\w+)|'
                      r'\w*(shale|peat|dacite|jasper|ochrum|asurine|veridium|crimsite|scoria|scorchia|limestone|red_rock|permafrost|terracotta|bedrock|otherstone|marble|argillite|speleothem|soapstone|myalite|permafrost|travertine))$')
MODS_NATUREZA = re.compile(r'^(iceandfire:(chared|charred|frozen|crackled|dread|gold_pile|silver_pile|copper_pile|dragon|sapphire|ash|nest|myrmex|desert_myrmex|jungle_myrmex)|lootr:|enhancedvisuals|born_in_chaos_v1:|supplementaries:(ash|stone_tile$|blackstone_tile$)|twilight|minecraft:(infested|potted_dead))')
PASSAGEM = {'torch', 'wall_torch', 'ladder', 'scaffolding', 'cobblestone', 'dirt', 'netherrack', 'soul_torch', 'soul_wall_torch', 'cobbled_deepslate', 'stone', 'deepslate', 'water', 'lava', 'air', 'cave_air', 'sand', 'gravel', 'andesite', 'diorite',
            'granite', 'tuff', 'grass_block', 'lush_dirt', 'lush_grass_block', 'snow', 'campfire', 'tnt'}
OFICIO = re.compile(r'(furnace|smoker|chest|barrel|brewing|anvil|enchant|beacon|hopper|bed$|waystone|shulker|lectern|jukebox|campfire|backpack|create:|toms_storage|botania:|farmersdelight|sophisticated|easy|ender|storage|drawer|sign|altar|cauldron|pot$|table|spawner)')


def nbt(f):
    b = open(f, 'rb').read()
    b = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b
    s = io.BytesIO(b)
    u = lambda q: struct.unpack('>' + q, s.read(struct.calcsize(q)))[0]
    st = lambda: s.read(u('H')).decode('utf8', 'replace')

    def val(t):
        if t < 7:
            return u(' bhiqfd'[t])
        if t == 7:
            return s.read(u('i'))
        if t == 8:
            return st()
        if t == 9:
            k, n = u('b'), u('i')
            return [val(k) for _ in range(n)]
        if t == 10:
            d = {}
            while (k := u('b')):
                n = st()
                d[n] = val(k)
            return d
        n = u('i')
        return list(struct.unpack('>%d%s' % (n, 'i' if t == 11 else 'q'), s.read(n * (4 if t == 11 else 8))))
    u('b'), st()
    return val(10)


def uid(a):
    return ''.join('%08x' % (x & 0xffffffff) for x in a)


def nome(t):
    try:
        t = json.loads(t)
    except ValueError:
        pass
    return t if isinstance(t, str) else ''


class Natural:
    def __init__(self, f):
        self.h, self.n = collections.defaultdict(dict), {}
        for l in open(f, encoding='utf8'):
            p = l.rstrip('\n').split('\t')
            if p[0] == 'ser':
                continue
            if p[1] == '#chunks':
                self.n[p[0]] = int(p[2])
            else:
                h = list(map(int, p[2:]))
                self.h[p[0]][p[1]] = [sum(h[i:]) for i in range(17)]                # chunks com pelo menos 2^i
        self.todas = {}
        for e, d in self.h.items():
            for b, h in d.items():
                self.todas[b] = max(self.todas.get(b, 0), h[0] / self.n[e])
        self.nu = {b.split(':', 1)[1] for d in self.h.values() for b in d if b[:2] in ('c:', 's:')}

    def chance(self, b, q, refs):
        """Com que frequencia um chunk virgem desses tem pelo menos essa ordem de quantidade deste bloco."""
        i, best = min(16, q.bit_length() - 1), 0.0
        for e in ['-', *refs]:
            n = self.n.get(e, 0)
            if n >= POUCOS:
                h = self.h[e].get(b)
                best = max(best, h[i] / n if h else 0)
            elif e != '-':                                                            # quase nao se sabe dela: vale o que qualquer estrutura tem, em qualquer altura
                o = ('s:' if b[:2] == 'c:' else 'c:') + b[2:] if b[:2] in ('c:', 's:') else b
                best = max(best, self.todas.get(b, 0), self.todas.get(o, 0))
        return best


def moradas(semente, x0, z0, x1, z1):
    """Os chunks em que o jogo tentaria comecar uma morada de guardiao nesta semente (sem olhar se a terra serve)."""
    M, m48 = (1 << 64) - 1, (1 << 48) - 1
    for f in glob.glob(os.path.join(AQUI, '../../neoforge-ports/comamigos_balance/src/main/resources/data/comamigos_balance/worldgen/structure_set/*.json')):
        p = json.load(open(f, encoding='utf8'))['placement']
        if p['type'] != 'minecraft:random_spread' or p.get('spread_type', 'linear') != 'linear':
            raise SystemExit('moradas(): nao sei ler a colocacao de ' + f)
        e, k = p['spacing'], p['spacing'] - p['separation']
        for gx in range(x0 // e, x1 // e + 1):
            for gz in range(z0 // e, z1 // e + 1):
                s = ((gx * 341873128712 + gz * 132897987541 + semente + p['salt']) & M ^ 0x5DEECE66D) & m48

                def sorte(n):
                    nonlocal s
                    while True:
                        s = (s * 0x5DEECE66D + 11) & m48
                        b = s >> 17
                        if n & -n == n:
                            return n * b >> 31
                        if b - b % n + n - 1 < 1 << 31:
                            return b % n
                yield os.path.basename(f)[:-5], (gx * e + sorte(k), gz * e + sorte(k))


@functools.cache
def natureza(b):
    return bool(NATUREZA.search(b.split(':', 1)[1]) or MODS_NATUREZA.match(b))


def main(mundo, res, dim, out):
    momento = int(open(mundo + '/momento.txt').read())
    os.makedirs(out, exist_ok=True)
    nat = Natural(res + '/natural.tsv')
    todos = {}
    for l in open(res + '/todos.tsv'):
        x, z, t, i, f, *_ = l.split('\t')
        todos[int(x), int(z)] = (int(t), int(i), int(f))
    D = {'overworld': 'minecraft:overworld', 'nether': 'minecraft:the_nether', 'end': 'minecraft:the_end'}[dim]
    fica = {}                                                                         # chunk -> classe; a primeira que chega manda no nome
    sinais = {}                                                                       # chunk -> (forte, fraco, materiais)
    mat, aparelho = {}, {}
    n_vis = sum(i != 0 for t, i, f in todos.values())
    for l in open(res + '/visitados.jsonl', encoding='utf8'):
        d = json.loads(l)
        k = d['x'], d['z']
        forte, fraco, m = 0, 0, collections.Counter()
        for b, (q, lo, hi) in d['b'].items():
            nome_b = b[2:]
            if natureza(nome_b):
                continue
            if nat.chance(b, q, d['e']) >= RARO:
                continue
            if nome_b.split(':')[1] in PASSAGEM:
                fraco += min(q, 64)
            else:
                forte += min(q, 64)
                m[nome_b] += q
        if any(e.startswith('comamigos_balance:') for e in d['e']):                    # morada de guardiao onde alguem ja pisou: inteira, com ele vivo ou ja vencido
            fica[k] = 'morada'
        mao = 0
        for b, q in ({} if 'SEM_MAO' in os.environ else d['p']).items():             # SEM_MAO=1: finge que o registro nao existe, para medir o que o resto acha sozinho
            if b.split(':')[1] in PASSAGEM or natureza(b) and b.split(':')[1] != 'obsidian':
                fraco += q if not b.endswith('air') else 0
            else:
                forte += q
                mao += q
                m[b] += q
        seen = collections.Counter(b[0] + ('+' if b[4] else '') for b in d['be'])
        for b, q in seen.items():
            if b.endswith('+') or b.startswith('lootr:') or not OFICIO.search(b) or 'spawner' in b or 'pot' in b:
                continue
            if nat.chance('be:' + b, q, d['e']) < RARO:
                forte += 6 * q
                aparelho.setdefault(k, collections.Counter())[b] += q
        if forte or fraco:
            sinais[k] = (forte, fraco, m, mao)
    # ---- junta vizinhos (ate 2 chunks) num lugar so
    lugares, livre = [], set(sinais)
    while livre:
        fila = [livre.pop()]
        g = list(fila)
        while fila:
            x, z = fila.pop()
            for i in range(-2, 3):
                for j in range(-2, 3):
                    q = (x + i, z + j)
                    if q in livre:
                        livre.remove(q)
                        fila.append(q)
                        g.append(q)
        lugares.append(g)
    # ---- o que tem dono ou nome
    pontos = []                                                                       # (chunk, classe, rotulo, folga)
    gente = {}
    for f in glob.glob(mundo + '/playerdata/*.dat'):
        if not re.fullmatch(r'[0-9a-f-]{36}\.dat', os.path.basename(f)):
            continue
        p = nbt(f)
        gente[os.path.basename(f)[:-4].replace('-', '')] = p
        if p['Dimension'] == D:
            pontos.append(((int(p['Pos'][0] // 16), int(p['Pos'][2] // 16)), 'gente', 'alguem parou aqui', FOLGA_GENTE))
        if 'SpawnX' in p and p.get('SpawnDimension') == D:
            pontos.append(((p['SpawnX'] >> 4, p['SpawnZ'] >> 4), 'gente', 'alguem acorda aqui', FOLGA_GENTE))
    lv = nbt(mundo + '/level.dat')['Data']
    if dim == 'overworld':
        pontos.append(((lv['SpawnX'] >> 4, lv['SpawnZ'] >> 4), 'gente', 'ponto inicial do mundo', FOLGA_GENTE))
    nomes, ligadas = {}, set()
    for p in gente.values():
        w = p.get('NeoForgeData', {}).get('PlayerPersisted', {}).get('BalmData', {}).get('WaystonesData', {})
        ligadas |= {str(a).replace('-', '') for a in w.get('Waystones', [])}
        nomes.update({a.replace('-', ''): b for a, b in (w.get('Aliases') or {}).items()} if isinstance(w.get('Aliases'), dict) else {})
    for w in nbt(mundo + '/data/waystones.dat')['data']['Waystones']:
        u = uid(w['WaystoneUid'])
        if w['World'] == D and (w['Origin'] == 'PLAYER' or u in ligadas):
            pontos.append(((w['BlockPos'][0] >> 4, w['BlockPos'][2] >> 4), 'marco', nome(w['NameV2']) or nomes.get(u) or 'marco sem nome', FOLGA_PONTO))
    f = mundo + '/data/better_nether_portals_links.dat'
    if os.path.exists(f):
        for w in nbt(f)['data']['links']:
            for s in w.values():
                a, b = s.split('|')
                if a == D:
                    x, y, z = b.split(',')
                    pontos.append(((int(x) >> 4, int(z) >> 4), 'portal', 'portal', FOLGA_PONTO))
    f = mundo + '/data/chunks.dat'
    if os.path.exists(f) and dim == 'overworld':
        for c in nbt(f)['data'].get('Forced', []):
            c = c if isinstance(c, int) else c.get('Chunk', 0)
            z, x = c >> 32, (c & 0xffffffff) - ((c & 0x80000000) << 1)
            pontos.append(((x, z), 'gente', 'chunk preso aceso', FOLGA_GENTE))
    f = res + '/seres.jsonl'
    virgem_nome = collections.Counter()
    S = [json.loads(l) for l in open(f, encoding='utf8')]
    for cx, cz, i, pos, sin in S:
        if 'CustomName' in sin and todos.get((cx, cz), (0, 1, 0))[1] == 0:
            virgem_nome[i] += 1
    for cx, cz, i, pos, sin in S:
        c = cx, cz
        dono = [s.split('=')[1] for s in sin if '=' in s]
        if i == 'corpse:corpse' or 'grave' in i:
            pontos.append((c, 'corpo', 'corpo com pertences', 0))
        elif 'contraption' in i or 'glue' in i:
            pontos.append((c, 'bicho', i.split(':')[1], FOLGA_PONTO))
        elif any(d in gente for d in dono) and not re.search('arrow|projectile|trident|skull|bolt|spell|orb|fang', i):
            pontos.append((c, 'bicho', i.split(':')[1] + ' com dono', FOLGA_PONTO))
        elif 'CustomName' in sin and not virgem_nome[i] and todos.get(c, (0, 0, 0))[1] and re.search('horse|wolf|cat|dog|shiba|parrot|cow|sheep|pig|chicken|hippo|dragon|villager|golem|camel|llama|fox|donkey|mule|amphi|goat|axolotl', i):
            pontos.append((c, 'bicho', i.split(':')[1] + ' com nome', FOLGA_PONTO))
    # ---- o que fica
    def marca(c, classe, r):
        for i in range(-r, r + 1):
            for j in range(-r, r + 1):
                fica.setdefault((c[0] + i, c[1] + j), 'folga' if (i or j) else classe)
    obras, rastros, nascidas = [], [], []
    marcos = [(c, r) for c, cl, r, _ in pontos if cl == 'marco']
    for g in lugares:
        fo, fr = sum(sinais[c][0] for c in g), sum(sinais[c][1] for c in g)
        m = sum((sinais[c][2] for c in g), collections.Counter())
        ap = sum((aparelho.get(c, collections.Counter()) for c in g), collections.Counter())
        cx, cz = max(g, key=lambda c: sinais[c][0] * 10 + sinais[c][1])
        longe = lambda c: min(max(abs(c[0] - a[0]), abs(c[1] - a[1])) for a in g)
        perto = [r for d, r in sorted((longe(c), r) for c, r in marcos) if d <= 8]
        q = dict(x=cx * 16 + 8, z=cz * 16 + 8, chunks=len(g), obra=fo, passagem=fr, blocos=[[b.split(':')[1], n] for b, n in m.most_common(5)], aparelhos=[[b.split(':')[1], n] for b, n in ap.most_common(5)],
                 tempo=max(todos[c][1] for c in g), mao=sum(sinais[c][3] for c in g), marcos=perto, lista=g)
        if not ((fo >= FORTE or fr >= FRACO) and (q['tempo'] >= DEPRESSA or q['mao'] >= FORTE)):
            rastros.append(q)
        elif q['mao'] < FORTE and q['tempo'] < MORADA and (sum(m.values()) > MAO * q['tempo'] / 20 or len(m) < 3 and not ap and fr < FRACO):       # de um ou dois materiais so: e degrau que a terra faz
            nascidas.append(q)
        else:
            obras.append(q)
    obras.sort(key=lambda o: (-(o['mao'] >= BASE or o['tempo'] >= TEMPO and o['mao'] >= FORTE), -o['mao'] * (1 + o['tempo'] / TEMPO)))
    for o in obras:
        for c in o['lista']:
            fica[tuple(c)] = 'obra'
    for o in obras:
        for c in o['lista']:
            marca(c, 'obra', FOLGA_BASE if o['mao'] >= BASE else FOLGA)
    for c, cl, r, f in pontos:
        marca(c, cl, f)
        if fica[c] == 'folga':
            fica[c] = cl
    # ---- a palavra de quem conferiu o mapa vale mais: ajustes.tsv, linhas "fica|renasce x z raio" em blocos
    solta = set()
    if os.path.exists(out + '/ajustes.tsv'):
        for l in open(out + '/ajustes.tsv', encoding='utf8'):
            if not l.strip() or l[0] == '#':
                continue
            o, x, z, r = l.split()[:4]
            x, z, r = int(x) >> 4, int(z) >> 4, -(-int(r) // 16)
            q = {(x + i, z + j) for i in range(-r, r + 1) for j in range(-r, r + 1)}
            if o == 'fica':
                solta -= q
                fica.update({c: fica.get(c, 'pedido') for c in q})
            elif o == 'renasce':
                solta |= q
            else:
                raise SystemExit('ajustes.tsv: ' + l)
    for c, (t, i, f) in todos.items():
        if i < 0:
            fica.setdefault(c, 'ilegivel')
        elif i >= TEMPO:
            fica.setdefault(c, 'tempo')
        elif t <= 0:
            fica.setdefault(c, 'ilegivel')
    # ---- morada que nasceria cortada por terra que fica: guarda-se o chunk em que ela comecaria, e ela nao nasce ali
    X, Z = [c[0] for c in todos], [c[1] for c in todos]
    R = range(-MORADA_RAIO, MORADA_RAIO + 1)
    cortadas, inteiras = [], 0
    for nome_m, c in moradas(lv['WorldGenSettings']['seed'], min(X), min(Z), max(X), max(Z)) if dim == 'overworld' else ():
        if c not in todos or fica.get(c) == 'morada':
            continue
        if any((c[0] + i, c[1] + j) in fica and (c[0] + i, c[1] + j) in todos for i in R for j in R):
            cortadas.append((nome_m, c[0] * 16, c[1] * 16))
            fica.setdefault(c, 'semente')
        else:
            inteiras += 1
    fica = {c: k for c, k in fica.items() if c in todos and not (c in solta and k not in ('gente', 'ilegivel', 'semente'))}
    renasce = [c for c in todos if c not in fica]
    # ---- a lista que o jogo le
    b = io.BytesIO()
    utf = lambda s: b.write(struct.pack('>H', len(s)) + s.encode())
    utf('heartforge-regen-1')
    utf({'overworld': '', 'nether': 'DIM-1', 'end': 'DIM1'}[dim])
    b.write(struct.pack('>qii', lv['WorldGenSettings']['seed'], momento, len(renasce)))
    for c in sorted(renasce):
        b.write(struct.pack('>iii', *c, todos[c][0]))
    utf('fim')
    raw = gzip.compress(b.getvalue(), 9, mtime=0)
    open(out + '/heartforge_regen_lista.bin', 'wb').write(raw)
    open(out + '/heartforge_regen_lista.txt', 'w', newline='\n').write('simular\n' + hashlib.sha256(raw).hexdigest() + '\n')
    with open(out + '/chunks.tsv', 'w') as w:
        for c, (t, i, f) in todos.items():
            w.write('%d\t%d\t%s\n' % (*c, fica.get(c) or ('visto' if i else 'virgem')))
    num = dict(dimensao=dim, existem=len(todos), visitados=n_vis, ficam=len(fica), renascem=len(renasce), visitados_que_renascem=sum(todos[c][1] != 0 for c in renasce), por_classe=collections.Counter(fica.values()),
               construcoes=len(obras), nasceram_sozinhas=len(nascidas), rastros=len(rastros), moradas_evitadas=len(cortadas), lugares_para_moradas=inteiras)
    json.dump(dict(numeros=num, obras=obras, nascidas=sorted(nascidas, key=lambda o: -o['obra']), rastros=sorted(rastros, key=lambda o: -o['passagem'] - 10 * o['obra']), pontos=pontos), open(out + '/decisao.json', 'w', encoding='utf8'), ensure_ascii=False)
    print(json.dumps(num, ensure_ascii=False))


if __name__ == '__main__':
    main(*sys.argv[1:5])
