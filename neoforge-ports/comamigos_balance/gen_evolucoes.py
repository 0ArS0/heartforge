"""The guide of the evolutions, for the group: every form of the five lineages, with its picture, what it asks for and what it gives.
Same source as the lineage screen (linhagens.py).

usage: python gen_evolucoes.py [folder with <race><stage>.png]
writes docs/EVOLUCOES.md and, with the pictures, heartforge-pack-tools/_docs/Evolucoes.html (print it to PDF).
"""
import base64
import html
import io
import os
import sys

import linhagens as L

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, '..', '..')
esc = html.escape

STATUS = ('No jogo: a base e as três primeiras evoluções das cinco raças, com os poderes, os fardos e as memórias descritos aqui, e os cinco '
          'habitats. Do Dracônico, também o Mergulho e a quarta forma, Dragão da Montanha, com o seu Rito. O resto depois do Ápice e a Encarnação são '
          'proposta: não existem nas regras e os números não foram testados.')
HOW = [
    ('Memória', 'Um feito que o corpo não esquece. Cada uma vale uma única vez na vida do personagem. Repetir não soma.'),
    ('Natureza', 'Toda memória é de Corpo, Instinto, Território, Descoberta ou Domínio. É preciso variar.'),
    ('Rito', 'Da era III em diante, uma prova única fecha a etapa. Sem ele não há evolução, mesmo com todas as memórias.'),
    ('Era', 'Do quarto degrau em diante, o mundo tem de ter chegado à era indicada. Dá para guardar memórias da próxima forma uma era antes.'),
    ('Sobras', 'Memórias não usadas ficam guardadas: uma antiga pode entrar na conta até o Ápice, e duas da era IV em diante. '
               'As de antes do Ápice não servem depois dele.')]
RULES = ['A tentativa é inteira: falhou no meio, recomeça do zero.',
         'Só uma memória se firma por vez: a cada amanhecer rumo à primeira evolução, a cada dois rumo à segunda, a cada três rumo ao Ápice. As outras esperam, sem se perder.',
         'Depois do Ápice, a 3ª e a 4ª memória de cada forma pedem 25% a mais de tempo, distância ou perigo; a 5ª e a 6ª, 50%.',
         'Voo criativo, teleporte, montaria e reconexão no meio anulam a tentativa, salvo quando a própria prova os pede.',
         'Rito falho só se repete depois de três amanheceres. Morrer anula a tentativa, nunca o que já foi firmado.',
         'Nenhuma prova exige matar, um chefe específico, outra pessoa ou o poder que a própria etapa libera.']
HABITAT = [('I', 'II', 'O núcleo no lugar', 'Descanso no habitat enche o recurso da raça 10% mais rápido'),
           ('II', 'III', '100 pontos, 3 tipos de peça', '20% mais rápido e percepção de quem se aproxima'),
           ('III', 'IV', '400 pontos, 5 tipos', 'Os poderes da raça custam 15% menos ali dentro'),
           ('IV', 'VI', '1.200 pontos, 7 tipos', 'O mal da raça não morde ali dentro. No covil: chuva e frio não esfriam as glândulas'),
           ('V', 'VII', '3.000 pontos, 9 tipos', 'O trono: criaturas fracas não atacam ninguém perto do dono, e a porta para a Encarnação')]
# o que esta no jogo; as pecas, o tesouro inteiro e os beneficios de cada raca: docs/ALTARES.md e docs/DRACONICO-SANGUE-VIVO.md
CORES = {'draconico': ('Coração de Brasa', '1 bloco de diamante, 2 de ouro, 2 de magma, 4 obsidianas', 'cobre 1, ferro 3, relíquia 75 a 250'),
         'demon': ('Altar do Pacto', '1 bloco de diamante, 2 de ouro, 4 areias das almas, 2 tijolos do Nether', 'vela 1, fogo das almas 3, magma 3, âncora 15, detritos ancestrais 75'),
         'ent': ('Semente-Mãe', '1 bloco de diamante, 2 de ouro, 4 musgos, 1 muda, 1 bloco de osso', 'flor 1, muda 2, colmeia 15, flor de esporos 40, espécie diferente de planta 20'),
         'elfo': ('Espelho de Luar', '1 bloco de diamante, 2 de ouro, 4 ametistas, 2 pedras luminosas', 'flor 1, lanterna 2, ametista 3, estante 3, conduíte 75'),
         'fallen': ('Relicário Partido', '1 bloco de diamante, 2 de ouro, 4 ardósias polidas, 2 ametistas', 'vela 1, osso 2, sculk 3, ametista 3, gritador 40, catalisador 40')}
BALANCE = [('Até o Ápice, antes', '1.000, 2.500 e 5.000 abates, somados'),
           ('Até o Ápice, agora', '12 memórias e pelo menos 26 amanheceres vistos no mundo (3 + 8 + 15), ou cerca de 8 h 40 sem dormir. Dormir encurta'),
           ('Quem já caçou', 'Ninguém perde etapa. Quem estava no meio recebe memórias na proporção dos abates, mas sempre vive pelo menos duas'),
           ('Corações acima do Ápice', '+1 na era V e +1 na era VIII: 2 no total em seis evoluções'),
           ('Dano fixo', 'Nenhum acréscimo depois do Ápice; o ganho é mecânica, movimento e escolha'),
           ('Tempo mínimo por evolução depois do Ápice', 'Seis amanheceres (cerca de 2 h) mais o Rito. As seis somam 12 h ou mais, espalhadas por seis eras'),
           ('Encarnação', '60 s, uma vez por dia do mundo, sem armas nem armadura, e um preço de 3 minutos depois'),
           ('Quem está atrasado', 'Uma era atrás: 4 memórias em 2 naturezas. Duas ou mais: 3 em 2. O Rito é igual para todos')]
OPEN = ['Aprovar os Ritos como obrigatórios.',
        'Coração Caído: baixar as eras mínimas das três provas, para o Nexus vir antes da era III, e escolher quais grandes inimigos servem para a última.',
        'Demon: confirmar asas que só planam no Arquidemônio e batem no Primordial.',
        'Escolher por qual raça começar. A sugestão é o Dracônico.']


def ask_line(s, trial, call):
    if call:
        return 'Para chamar'
    if trial:
        return 'Uma prova'
    line = f"{s['bastam']} memórias, em pelo menos {s['categorias']} naturezas"
    if s['antigas']:
        line += ', com até %s de antes' % ('uma' if s['antigas'] == 1 else 'duas')
    return line


def markdown(data):
    o = ['# Evoluções das linhagens', '', '> Gerado por `gen_evolucoes.py` a partir de `linhagens.py`, a mesma fonte da tela de linhagem. Mude lá, não aqui.', '', STATUS, '', '## Como se evolui', '']
    o += [f'- **{a}.** {b}' for a, b in HOW] + ['', '### Regras', ''] + ['- ' + r for r in RULES]
    o += ['', '## Habitats', '', '| Nível | Era | Pede | Dá |', '|---|---|---|---|'] + ['| ' + ' | '.join(h) + ' |' for h in HABITAT]
    o += ['', '| Raça | Núcleo | Receita | O que vale pontos, além de ouro 10, esmeralda 15, diamante 40, crânio 40 e netherita 150 |', '|---|---|---|---|']
    o += [f"| {data[k]['nome']} | {c[0]} | {c[1]} | {c[2]} |" for k, c in CORES.items()]
    o += ['', 'As peças de cada forma, o tesouro inteiro e os benefícios de cada raça: [ALTARES.md](ALTARES.md) e [DRACONICO-SANGUE-VIVO.md](DRACONICO-SANGUE-VIVO.md).']
    o += ['', '## Equilíbrio proposto', '', '| | |', '|---|---|'] + [f'| {a} | {b} |' for a, b in BALANCE]
    for key, r in data.items():
        o += ['', f"## {r['nome']}"]
        for i, s in enumerate(r['etapas']):
            trial, call = s['categorias'] == 0 and 1 <= i <= 3, i == 10
            o += ['', f"### {i}. {s['nome']}" + (f" (era {s['era']})" if s['era'] else '') if not call else f"### Encarnação: {s['nome']}", '']
            if i:
                o += [f"**Pede:** {ask_line(s, trial, call)}." + (f" Antes: {s['hoje']}." if 'ritmo' in s and 'hoje' in s else ''), '']
                for a, b, *track in s['pede']:
                    o += [(f'- {b}' if trial or call else f'- {a}: {b}') + (f'. *{track[3]}*' if track else '')]
                if 'rito' in s:
                    o += [f"- **Rito, {s['rito'][0]}:** {s['rito'][1]}"]
                o += ['']
            o += ['**Desperta:** ' + '; '.join(s['da']) + '.']
            if s['pesa'] or 'livra' in s:
                o += ['', '**Pesa:** ' + '. '.join(s['pesa'] + ([s['livra'] + ' deixa de pesar'] if 'livra' in s else [])) + '.']
    o += ['', '## Em aberto', ''] + ['- ' + x for x in OPEN]
    return '\n'.join(o) + '\n'


def picture(folder, name):
    from PIL import Image, ImageChops
    im = Image.open(os.path.join(folder, name + '.png')).convert('RGB')
    box = ImageChops.difference(im, Image.new('RGB', im.size, im.getpixel((2, 2)))).point(lambda v: 255 if v > 14 else 0).getbbox()
    im = im.crop((max(0, box[0] - 8), max(0, box[1] - 8), min(im.width, box[2] + 8), min(im.height, box[3] + 8)))
    out = io.BytesIO()
    im.save(out, 'JPEG', quality=88)
    return 'data:image/jpeg;base64,' + base64.b64encode(out.getvalue()).decode()


CSS = '''@page{size:A4;margin:14mm 13mm}*{box-sizing:border-box}body{font:10pt/1.42 "Segoe UI",system-ui,sans-serif;color:#23201c;margin:0;max-width:184mm;margin:auto}
h1{font:30pt/1.1 Georgia,serif;margin:4mm 0 3mm}h2{font:20pt/1.15 Georgia,serif;margin:0 0 3mm;break-after:avoid}h3{font:700 9pt "Segoe UI";letter-spacing:.09em;text-transform:uppercase;color:#7a5a2e;margin:6mm 0 2mm;break-after:avoid}
.kick{font-size:8pt;letter-spacing:.18em;color:#8b6a3c;font-weight:700}.lead{font-size:11.5pt;max-width:150mm}.note{border-left:3px solid #c98a2e;background:#faf3e6;padding:3mm 4mm;margin:5mm 0}
table{border-collapse:collapse;width:100%;font-size:9pt;break-inside:avoid}td,th{border-bottom:1px solid #ddd3c3;padding:1.5mm 2mm;text-align:left;vertical-align:top}th{color:#7a5a2e;font-size:8pt}
ul{margin:1mm 0 0;padding-left:4.5mm}li{margin:.4mm 0}.line{display:flex;gap:1mm;margin:3mm 0 5mm;background:#14171d;border-radius:2mm;padding:2mm;break-inside:avoid}.line figure{flex:1;margin:0;text-align:center;color:#cfc6b8;font-size:5.6pt;line-height:1.15}
.line img{width:100%;height:19mm;object-fit:contain;display:block;margin-bottom:.6mm}.race{break-before:page}.st{display:grid;grid-template-columns:36mm 1fr;gap:5mm;border-top:1px solid #ddd3c3;padding:3.5mm 0;break-inside:avoid}
.st .pic{background:#14171d;border-radius:2mm;display:flex;align-items:center;justify-content:center;height:44mm}.st .pic img{max-width:34mm;max-height:42mm}.st h4{font:14pt/1.1 Georgia,serif;margin:0}.era{font-size:8.5pt;color:var(--c);font-weight:700;margin:.5mm 0 1.5mm}
.st b.k{display:block;font-size:8pt;letter-spacing:.05em;color:#7a5a2e;margin-top:1.6mm}.st i{font-style:normal;color:#8d8272;font-size:8.2pt}.rite{border:1px solid var(--c);border-radius:1.5mm;padding:1.6mm 2.5mm;margin-top:2mm}.now{color:#8d8272;font-weight:400}
.st ul{font-size:9.2pt}'''


def page(data, folder):
    li = lambda xs: '<ul>' + ''.join(f'<li>{x}</li>' for x in xs) + '</ul>'
    o = [f'<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>Evoluções das linhagens</title><style>{CSS}</style>',
         '<div class="kick">HEARTFORGE · LINHAGENS</div><h1>O que cada evolução pede</h1><p class="lead">Cinco raças, dez formas cada uma e uma Encarnação. Aqui está o que fazer para chegar a cada forma e o que desperta quando ela chega.</p>',
         f'<div class="note"><b>O que é real e o que é proposta.</b> {esc(STATUS)}</div>', '<h3>Como se evolui</h3><table>',
         ''.join(f'<tr><th>{esc(a)}</th><td>{esc(b)}</td></tr>' for a, b in HOW), '</table><h3>Regras de toda prova</h3>', li(map(esc, RULES)),
         '<h3>O caminho inteiro</h3><table><tr><th>Forma</th><th>Era</th><th>Pede</th><th>Rito</th></tr>']
    for a, b, c, d in (('1 · Evoluído', '–', '3 memórias, 2 naturezas (antes 1.000 abates)', '–'), ('2 · Ascendido', '–', '4 memórias, 3 naturezas (antes 2.500)', '–'),
                       ('3 · Ápice', '–', '5 memórias, 3 naturezas (antes 5.000)', '–'), ('4 · era do território', 'III', '6 de 12 memórias, 3 naturezas', 'Sim'),
                       ('5 a 9 · recurso, mobilidade, metabolismo, presença, manifestação', 'IV a VIII', '6 memórias, 3 naturezas, em cada uma', 'Sim, um por forma'),
                       ('Encarnação', 'VIII', 'Ser Primordial e ter o habitat no quinto nível', 'É um chamado, não um degrau')):
        o.append(f'<tr><td>{a}</td><td>{b}</td><td>{c}</td><td>{d}</td></tr>')
    o += ['</table><h3>Habitats</h3><p>A partir da era IV, a memória de Território de várias formas é erguer o habitat.</p><table><tr><th>Nível</th><th>Era</th><th>Pede</th><th>Dá, só lá dentro</th></tr>',
          ''.join('<tr>' + ''.join(f'<td>{esc(c)}</td>' for c in h) + '</tr>' for h in HABITAT), '</table><br><table><tr><th>Raça</th><th>Núcleo</th><th>Receita</th><th>Pontos por peça</th></tr>',
          ''.join(f"<tr><td>{esc(data[k]['nome'])}</td><td>{esc(c[0])}</td><td>{esc(c[1])}</td><td>{esc(c[2])}</td></tr>" for k, c in CORES.items()),
          '</table><p>De cada tipo de peça contam no máximo 64, para uma farm só não resolver.</p><h3>Equilíbrio proposto</h3><table>',
          ''.join(f'<tr><th>{esc(a)}</th><td>{esc(b)}</td></tr>' for a, b in BALANCE), '</table>']
    for key, r in data.items():
        dark = '#%06x' % {'draconico': 0xb35600, 'demon': 0xb8300a, 'ent': 0x4a7f1c, 'elfo': 0x3f6fa8, 'fallen': 0x5b2fd0}[key]
        pics = [picture(folder, key + str(i)) for i in range(11)]
        o.append(f'<section class="race" style="--c:{dark}"><div class="kick">LINHAGEM</div><h2>{esc(r["nome"])}</h2><div class="line">'
                 + ''.join(f'<figure><img src="{p}">{esc(s["nome"])}</figure>' for p, s in zip(pics, r['etapas'])) + '</div>')
        for i, s in enumerate(r['etapas']):
            trial, call = s['categorias'] == 0 and 1 <= i <= 3, i == 10
            o.append(f'<div class="st"><div class="pic"><img src="{pics[i]}"></div><div><h4>{esc(s["nome"])}</h4><div class="era">'
                     + ('Encarnação' if call else f'{i} · ' + ('Era ' + s['era'] + ' · ' if s['era'] else '') + esc(s['tema'])) + '</div>')
            if i:
                o.append(f'<b class="k">{esc(ask_line(s, trial, call))}' + (f' <span class="now">· antes: {esc(s["hoje"])}</span>' if 'ritmo' in s and 'hoje' in s else '') + '</b>')
                o.append(li(esc(b) if trial or call else f'<i>{a}</i> · {esc(b)}' for a, b, *_ in s['pede']))
                if 'rito' in s:
                    o.append(f'<div class="rite"><b>Rito · {esc(s["rito"][0])}.</b> {esc(s["rito"][1])}</div>')
            o.append('<b class="k">Desperta</b>' + li(map(esc, s['da'])) + '</div></div>')
        o.append('</section>')
    o += ['<section class="race"><h2>O que falta decidir</h2>', li(map(esc, OPEN)), '</section></html>']
    return ''.join(o)


if __name__ == '__main__':
    data = L.build()
    with open(os.path.join(REPO, 'docs', 'EVOLUCOES.md'), 'w', encoding='utf8', newline='\n') as f:
        f.write(markdown(data))
    if len(sys.argv) > 1:
        out = os.path.join(REPO, 'heartforge-pack-tools', '_docs', 'Evolucoes.html')
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, 'w', encoding='utf8', newline='\n') as f:
            f.write(page(data, sys.argv[1]))
        print(os.path.getsize(out) // 1024, 'kB')
