"""One sheet for each nature with every heart: the sculpture, its icon, its name, its age, and the gift and curse planned in docs/CORACOES-TOMADOS.md.
usage: python coracoes_folha.py <preview dir>"""
import json
import os
import re
import sys
import textwrap
from multiprocessing import Pool

from PIL import Image, ImageDraw, ImageFont

import coracoes as C

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, '..', 'src/main/resources/assets/comamigos_balance')
CELL, TEXT, COLS = 460, 150, 4


def table():
    """[(nature, [(id, name, age, gift, curse)])], from the document and the names in the game."""
    lang = json.load(open(os.path.join(ASSETS, 'lang/pt_br.json'), encoding='utf-8'))
    ids = {re.sub(r'^Coração d[aeo]s? ', '', lang[f'item.comamigos_balance.{n}_heart']): n for n in C.HEARTS}
    out, title = [], ''
    for line in open(os.path.join(HERE, '../../../docs/CORACOES-TOMADOS.md'), encoding='utf-8'):
        if line.startswith('#'):
            title = line.strip('# \n')
        c = [q.strip() for q in line.strip().strip('|').split('|')]
        if len(c) == 4 and c[0] in ids:
            if not out or out[-1][0] != title:
                out.append((title, []))
            out[-1][1].append((ids[c[0]], *c))
    return out


def font(size, bold=False):
    try:
        return ImageFont.truetype('segoeuib.ttf' if bold else 'segoeui.ttf', size)
    except OSError:
        return ImageFont.load_default(size)


def picture(n):
    return C.look_at([C.colours(C.HEARTS[n]())], -20, 8, CELL, CELL, CELL / 34.0)


def page(title, rows, pics, path):
    n = -(-len(rows) // COLS)
    im = Image.new('RGB', (CELL * COLS, 56 + n * (CELL + TEXT)), (38, 38, 46))
    d = ImageDraw.Draw(im)
    d.text((18, 10), title, fill=(236, 214, 160), font=font(28, True))
    for i, ((k, name, age, gift, curse), pic) in enumerate(zip(rows, pics)):
        x, y = i % COLS * CELL, 56 + i // COLS * (CELL + TEXT)
        im.paste(pic, (x, y))
        ic = Image.open(os.path.join(ASSETS, f'textures/item/{k}_heart.png')).convert('RGBA').resize((64, 64), 0)
        im.paste(ic, (x + CELL - 72, y + 4), ic)
        y += CELL
        d.text((x + 16, y), name, fill=(240, 232, 214), font=font(20, True))
        d.text((x + 16, y + 26), f'Era {age}', fill=(150, 146, 160), font=font(14))
        y += 48
        for text, col in ((gift, (150, 214, 140)), (curse, (232, 128, 112))):
            for part in textwrap.wrap(text, 58):
                d.text((x + 16, y), part, fill=col, font=font(15))
                y += 20
            y += 5
    im.save(path)


if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    T = table()
    names = [r[0] for _, rows in T for r in rows]
    print(len(names), 'hearts;', 'missing:', sorted(set(C.HEARTS) - set(names)))
    with Pool(4) as pool:
        pics = dict(zip(names, pool.map(picture, names, chunksize=2)))
    for i, (title, rows) in enumerate(T):
        page(title, rows, [pics[r[0]] for r in rows], os.path.join(out, f'folha_{i + 1}.png'))
        print(i + 1, title, len(rows))
