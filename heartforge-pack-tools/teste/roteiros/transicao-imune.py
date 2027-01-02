"""Le o registro de transicao-imune.txt: durante a transformacao de cada guardiao nenhum golpe pode ferir.
uso: python transicao-imune.py <log.txt>"""
import re
import sys

MUDA = {'queda', 'desmonta', 'juramento', 'cheia', 'eterno', 'arde', 'desce', 'larga', 'deita', 'forja', 'arranca'} | set(sys.argv[2:])
quem, agora, conta, fora = '?', '', {}, {}
for s in open(sys.argv[1], encoding='utf8', errors='replace'):
    if m := re.search(r'CHEFE (\w+)', s):
        quem, agora = m[1], ''
    if m := re.search(r'GUARDIAN.*?plays (\w+)', s):
        agora = m[1]
        if agora in MUDA:
            conta.setdefault((quem, agora), 0)
    if re.search(r'GUARDIAN.*?takes ', s):
        if agora in MUDA:
            conta[quem, agora] += 1
        else:
            fora[quem] = fora.get(quem, 0) + 1
for (q, c), n in conta.items():
    print(f'{q:26} {c:12} feridas durante: {n}   fora dela: {fora.get(q, 0)}', '' if n == 0 else '  <-- ERRADO')
