"""Desenha a decisao de decide.py para a pessoa conferir.   uso: python mapa.py <pasta do resumo> <pasta da decisao>
Escreve mapa.html (arrastar, aproximar, lista de lugares) e mapa.png (visao geral). Os dois tem coordenadas de quem joga: nao vao ao git."""
import base64
import io
import json
import re
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

COR = [(r'water|kelp|seagrass|lily', (38, 66, 104)), (r'lava|magma', (150, 60, 20)), (r'snow|ice|packed', (196, 204, 212)), (r'red_sand|terracotta|red_rock|red_|maple', (140, 82, 52)), (r'sand', (176, 160, 116)),
       (r'leaves|log|wood|mushroom|fruit', (44, 74, 40)), (r'grass|fern|moss|flower|fern|bush|petal|podzol|dirt|tulip|peat', (74, 100, 56)), (r'stone|andesite|diorite|granite|gravel|tuff|deepslate|basalt|shale|dacite|calcite', (104, 104, 106))]
CLASSE = {'obra': (255, 140, 30), 'folga': (255, 214, 90), 'gente': (255, 80, 200), 'marco': (90, 220, 255), 'portal': (190, 110, 255), 'corpo': (255, 60, 60), 'bicho': (255, 150, 210), 'tempo': (255, 250, 190), 'pedido': (255, 255, 255), 'morada': (170, 230, 160), 'semente': (120, 120, 120), 'ilegivel': (255, 255, 255)}


def cor(b):
    for p, c in COR:
        if re.search(p, b):
            return c
    return 84, 96, 70


def folha(im, x0, z0, obras, arq):
    """Um pedaco do mapa, com os lugares dentro dele numerados e a lista ao lado."""
    lx, lz = im.width, im.height
    f = 2400 / max(im.size)
    im = im.resize((round(im.width * f), round(im.height * f)), Image.NEAREST if f > 1 else Image.LANCZOS)
    dentro = [o for o in obras if x0 <= o['x'] / 16 < x0 + lx and z0 <= o['z'] / 16 < z0 + lz][:50]
    tela = Image.new('RGB', (im.width + 1000, max(im.height, 330 + 30 * len(dentro))), (16, 18, 24))
    tela.paste(im, (0, 0), im)
    dr = ImageDraw.Draw(tela)
    try:
        F, G = ImageFont.truetype('arial.ttf', 22), ImageFont.truetype('arialbd.ttf', 28)
    except OSError:
        F = G = ImageFont.load_default()
    X, y = im.width + 24, 64
    dr.text((X, 20), 'O que fica e o que renasce', font=G, fill='white')
    for c, t in ((CLASSE['obra'], 'construção: fica'), (CLASSE['folga'], 'folga em volta: fica'), (CLASSE['marco'], 'marco de viagem: fica'), ((60, 200, 110), 'visitado, sem construção: renasce'), ((70, 78, 64), 'ninguém esteve: renasce')):
        dr.rectangle((X, y + 3, X + 20, y + 23), fill=c)
        dr.text((X + 30, y), t, font=F, fill=(220, 224, 230))
        y += 30
    y += 14
    for i, o in enumerate(dentro, 1):
        px, pz = (o['x'] / 16 - x0) * f, (o['z'] / 16 - z0) * f
        dr.ellipse((px - 15, pz - 15, px + 15, pz + 15), outline='white', width=2, fill=(20, 22, 30))
        dr.text((px, pz), str(i), font=F, fill='white', anchor='mm')
        r = ' · '.join(o['marcos'][:2]) or ', '.join(b for b, _ in o['blocos'][:2]).replace('_', ' ')
        dr.text((X, y), f"{i}. {o['x']}, {o['z']}   {r}   ({o['mao']} à mão, {o['tempo'] // 1200} min)"[:92], font=F, fill=(220, 224, 230))
        y += 30
    tela.save(arq)


def main(res, dec):
    d = json.load(open(dec + '/decisao.json', encoding='utf8'))
    T = [l.rstrip('\n').split('\t') for l in open(res + '/todos.tsv')]
    P = np.array([(int(t[0]), int(t[1]), int(t[6])) for t in T])
    x0, z0 = P[:, 0].min(), P[:, 1].min()
    w, h = P[:, 0].max() - x0 + 1, P[:, 1].max() - z0 + 1
    nomes = sorted({t[5] for t in T})
    pal = {n: cor(n.split(':')[-1]) for n in nomes}
    chao = np.zeros((h, w, 3), np.float32)
    alt = np.full((h, w), np.nan, np.float32)
    chao[P[:, 1] - z0, P[:, 0] - x0] = [pal[t[5]] for t in T]
    alt[P[:, 1] - z0, P[:, 0] - x0] = P[:, 2]
    dx = np.nan_to_num(alt - np.roll(alt, 1, 1)) + np.nan_to_num(alt - np.roll(alt, 1, 0))
    chao *= np.clip(1 + dx / 60, .6, 1.4)[..., None]
    seco = chao.mean(2, keepdims=True)
    chao = chao * .6 + seco * .4
    vivo = np.zeros((h, w, 4), np.uint8)
    idx = {c: i for i, c in enumerate(['virgem', 'visto', *CLASSE])}
    k = np.full((h, w), -1, np.int8)
    for l in open(dec + '/chunks.tsv'):
        x, z, c = l.rstrip('\n').split('\t')
        k[int(z) - z0, int(x) - x0] = idx[c]
    chao[k == idx['virgem']] *= .55
    fundo = Image.fromarray(np.clip(chao, 0, 255).astype(np.uint8))
    for c, q in CLASSE.items():
        vivo[k == idx[c]] = (*q, 90 if c == 'folga' else 235)
    vivo[k == idx['visto']] = (60, 200, 110, 70)
    sobre = Image.fromarray(vivo, 'RGBA')

    def url(i):
        b = io.BytesIO()
        i.save(b, 'PNG', optimize=True)
        return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()
    lim = lambda s: s.replace('_', ' ')
    L = []
    for g, o in [('fica', o) for o in d['obras']] + [('nascida', o) for o in d['nascidas']] + [('rastro', o) for o in d['rastros'][:600]]:
        L.append(dict(g=g, x=o['x'], z=o['z'], n=o['chunks'], m=round(o['tempo'] / 1200), a=o['mao'], r=' · '.join(o['marcos']), b=', '.join(f'{lim(b)} ({n})' for b, n in o['blocos'][:4]), p=', '.join(f'{lim(b)} ({n})' for b, n in o['aparelhos'][:4])))
    pts = [dict(x=c[0] * 16 + 8, z=c[1] * 16 + 8, c=cl, r=r) for c, cl, r, _ in d['pontos']]
    n = d['numeros']
    html = open(__file__.replace('mapa.py', 'mapa.html'), encoding='utf8').read()
    for a, b in (('/*FUNDO*/', url(fundo)), ('/*SOBRE*/', url(sobre)), ('/*DADOS*/0', json.dumps(dict(x0=int(x0), z0=int(z0), w=int(w), h=int(h), L=L, P=pts, n=n, cor={c: 'rgb%s' % (q,) for c, q in CLASSE.items()}), ensure_ascii=False).replace('</', '<\\/'))):
        html = html.replace(a, b)
    open(dec + '/mapa.html', 'w', encoding='utf8').write(html)
    # ---- as imagens: o mundo todo, e de perto onde ha mais casas
    im = fundo.convert('RGBA')
    im.alpha_composite(sobre)
    usados = np.argwhere(k >= 1)
    a, b = np.maximum(usados.min(0) - 20, 0), np.minimum(usados.max(0) + 20, (h, w))
    folha(im.crop((int(a[1]), int(a[0]), int(b[1]), int(b[0]))), x0 + a[1], z0 + a[0], d['obras'], dec + '/mapa.png')
    cx, cz, r = d['obras'][0]['x'] // 16 - x0, d['obras'][0]['z'] // 16 - z0, 170
    a, b = (max(cz - r // 2, 0), max(cx - r, 0)), (min(cz + 3 * r // 2, h), min(cx + r, w))
    folha(im.crop((int(a[1]), int(a[0]), int(b[1]), int(b[0]))), x0 + a[1], z0 + a[0], d['obras'], dec + '/mapa-perto.png')
    print('mapa', w, h)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
