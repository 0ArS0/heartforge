#!/usr/bin/env python3
"""testar-heartforge.py - o mesmo teste do testar-heartforge.ps1, para Linux e macOS (sem PowerShell).

Testa um jar do comamigos_balance (Heartforge) no servidor de TESTE LOCAL (127.0.0.1:25599, RCON 25598).
Nao publica nada, nao fala com a Raze Host, nao mexe na instancia do ATLauncher.

Faz, em ordem: confere RAM livre; copia o jar para test-server/mods; sobe o servidor e espera o "Done";
checagens via RCON (list, datapack do Heartforge, /heartforge tier get, neoforge tps); para o servidor;
varre logs/latest.log (crash, mixin, dependencia, receitas, erros do mod, erros NOVOS contra
reports/baseline-errors.txt); grava reports/<data>.txt e, se passou, last-pass.json com o SHA256 do jar.
A linha de base e os relatorios sao os mesmos do .ps1: os dois scripts podem ser usados na mesma pasta.

Uso:
  python3 test-server/testar-heartforge.py                 # jar padrao do build
  python3 test-server/testar-heartforge.py --jar X.jar
  python3 test-server/testar-heartforge.py --novo-mundo    # apaga o mundo de teste antes
  python3 test-server/testar-heartforge.py --criar-baseline
  python3 test-server/testar-heartforge.py --force         # ignora a checagem de RAM
Java 21: test-server/_jdk/jdk21, senao JAVA_HOME, senao "java" do PATH.
Saida: 0 = PASSOU, 1 = FALHOU.
"""
import argparse, datetime, glob, hashlib, json, os, re, shutil, socket, struct, subprocess, sys, time

ROOT = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(ROOT)
ap = argparse.ArgumentParser()
ap.add_argument('--jar', default=os.path.join(BASE, 'neoforge-ports/comamigos_balance/build/libs/heartforge-neoforge-1.21.1-1.0.0.jar'))
ap.add_argument('--novo-mundo', action='store_true')
ap.add_argument('--criar-baseline', action='store_true')
ap.add_argument('--force', action='store_true')
ap.add_argument('--timeout-boot-min', type=int, default=15)
ap.add_argument('--min-livre-gb', type=float, default=6)
ap.add_argument('--extra', action='append', default=[], help='checagem RCON extra: "comando=>regex"')
a = ap.parse_args()

java = os.path.join(ROOT, '_jdk/jdk21/bin/java')
if not os.path.exists(java):
    jh = os.environ.get('JAVA_HOME')
    java = os.path.join(jh, 'bin/java') if jh and os.path.exists(os.path.join(jh, 'bin/java')) else (shutil.which('java') or java)
ARGS = 'libraries/net/neoforged/neoforge/21.1.265/unix_args.txt'
MODS = os.path.join(ROOT, 'mods')
LOG = os.path.join(ROOT, 'logs/latest.log')
REP = os.path.join(ROOT, 'reports')
BASELINE = os.path.join(REP, 'baseline-errors.txt')
STAMP = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
os.makedirs(REP, exist_ok=True)
REPORT = os.path.join(REP, STAMP + '.txt')
lines, fails, warns = [], [], []


def note(m, lvl='INFO'):
    l = f"[{datetime.datetime.now():%H:%M:%S}] {lvl:<5} {m}"
    lines.append(l)
    print(l, flush=True)


def bad(m): fails.append(m); note(m, 'FAIL')
def warn(m): warns.append(m); note(m, 'WARN')


def read(p):
    try:
        with open(p, encoding='utf8', errors='replace') as f: return f.read()
    except OSError: return ''


def finish(sha):
    ok = not fails
    note(f"RESULTADO: {'PASSOU' if ok else 'FALHOU'}  ({len(fails)} falha(s), {len(warns)} aviso(s))", 'OK' if ok else 'FAIL')
    head = [f'Heartforge - teste local  {STAMP}', f'jar: {a.jar}', f'sha256: {sha}', 'gametests: False',
            f"resultado: {'PASSOU' if ok else 'FALHOU'}", '']
    tail = ['', 'FALHAS:'] + [f' - {x}' for x in fails] + ['', 'AVISOS:'] + [f' - {x}' for x in warns]
    with open(REPORT, 'w', encoding='utf8') as f: f.write('\n'.join(head + lines + tail) + '\n')
    if sha:
        info = {'jar': os.path.relpath(a.jar, BASE), 'jarName': os.path.basename(a.jar), 'sha256': sha,
                'testedAt': datetime.datetime.now().replace(microsecond=0).isoformat(), 'report': os.path.relpath(REPORT, BASE),
                'gameTests': False, 'neoforge': '21.1.265', 'serverMods': len(glob.glob(MODS + '/*.jar'))}
        with open(os.path.join(ROOT, 'last-pass.json' if ok else 'last-fail.json'), 'w', encoding='utf8') as f: json.dump(info, f, indent=2)
    note(f'relatorio: {REPORT}')
    sys.exit(0 if ok else 1)


# ---------- RCON (protocolo Source) ----------
class Rcon:
    def __init__(self):
        cfg = dict(re.findall(r'^\s*([A-Z_]+)=(.*)$', read(os.path.join(ROOT, 'rcon.env')), re.M))
        self.s = socket.create_connection((cfg['RCON_HOST'].strip(), int(cfg['RCON_PORT'])), timeout=60)
        self.id = 10
        self._send(1, 3, cfg['RCON_PASSWORD'].strip())
        cfg.clear()
        if self._recv()[0] == -1: raise RuntimeError('RCON: senha recusada')

    def _send(self, i, t, body):
        b = body.encode('utf8')
        self.s.sendall(struct.pack('<iii', 10 + len(b), i, t) + b + b'\0\0')

    def _exact(self, n):
        buf = b''
        while len(buf) < n:
            r = self.s.recv(n - len(buf))
            if not r: raise RuntimeError('RCON: conexao fechada')
            buf += r
        return buf

    def _recv(self):
        n, = struct.unpack('<i', self._exact(4))
        d = self._exact(n)
        i, t = struct.unpack('<ii', d[:8])
        return i, t, d[8:max(8, n - 2)].decode('utf8', 'replace')

    def cmd(self, c):
        self.id += 1
        self._send(self.id, 2, c)
        return self._recv()[2]


# ================= 0. pre-checagens
note(f'TESTE LOCAL do Heartforge ({STAMP})', 'ETAPA')
if not os.path.exists(a.jar): bad(f'jar nao encontrado: {a.jar}'); finish('')
if not os.path.exists(java): bad(f'Java 21 nao encontrado: {java}'); finish('')
sha = hashlib.sha256(open(a.jar, 'rb').read()).hexdigest().upper()
note(f'jar: {a.jar} ({os.path.getsize(a.jar):,} bytes) sha256={sha}')
mem = {k: int(v.split()[0]) for k, v in (l.split(':', 1) for l in open('/proc/meminfo'))} if os.path.exists('/proc/meminfo') else {}
free_gb = mem.get('MemAvailable', 0) / 2**20
note(f'RAM disponivel {free_gb:.1f} GB')
if free_gb < a.min_livre_gb and not a.force and mem:
    bad(f'pouca memoria para subir o servidor de teste (precisa ~{a.min_livre_gb:g} GB livres). Feche o Minecraft ou use --force.'); finish(sha)
for port in (25599, 25598):
    with socket.socket() as s:
        if s.connect_ex(('127.0.0.1', port)) == 0: bad(f'a porta {port} ja esta em uso (outro servidor de teste aberto?)'); finish(sha)

# ================= 1. jar
note('1/5 copiando o jar para test-server/mods', 'ETAPA')
for old in glob.glob(os.path.join(MODS, 'heartforge-neoforge-*.jar')): os.remove(old)
shutil.copy2(a.jar, os.path.join(MODS, os.path.basename(a.jar)))
note(f"mods no servidor de teste: {len(glob.glob(MODS + '/*.jar'))} jars")
if a.novo_mundo and os.path.isdir(os.path.join(ROOT, 'world')):
    shutil.rmtree(os.path.join(ROOT, 'world')); note('mundo de teste apagado (--novo-mundo)')

# ================= 2. boot
note('2/5 subindo o servidor local (127.0.0.1:25599)', 'ETAPA')
crash_before = set(os.listdir(os.path.join(ROOT, 'crash-reports'))) if os.path.isdir(os.path.join(ROOT, 'crash-reports')) else set()
t0 = time.time()
out = open(os.path.join(REP, f'{STAMP}-console.txt'), 'w')
proc = subprocess.Popen(['nice', '-n', '10', java, '@user_jvm_args.txt', '@' + ARGS, 'nogui'], cwd=ROOT,
                        stdout=out, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
note(f'servidor PID {proc.pid} (prioridade baixa para nao pesar no jogo)')
done = None
while True:
    time.sleep(5)
    log = read(LOG) if os.path.exists(LOG) and os.path.getmtime(LOG) > t0 else ''
    m = re.search(r'Done \(([\d.,]+)s\)! For help', log)
    if m: done = m.group(1); break
    if proc.poll() is not None or time.time() - t0 > a.timeout_boot_min * 60: break
boot = int(time.time() - t0)
if done: note(f'servidor pronto: Done em {done}s (relogio: {boot}s)', 'OK')
elif proc.poll() is not None: bad(f'o servidor fechou sozinho durante o boot (codigo {proc.returncode}) apos {boot}s')
else: bad(f'o servidor nao ficou pronto em {a.timeout_boot_min} min')

# ================= 3. checagens RCON
conn = None
if done:
    note('3/5 checagens via RCON', 'ETAPA')
    try: conn = Rcon()
    except Exception as e: bad(f'RCON nao conectou: {e}')
    if conn:
        checks = [('list', r'There are \d+ of a max', 'servidor responde'),
                  ('datapack list enabled', r'comamigos_balance|Heartforge', 'datapack interno do Heartforge ativo'),
                  ('heartforge tier get', r'^Tier \d', 'comandos do mod registrados'),
                  ('neoforge tps', r'TPS', 'tick do servidor')]
        for x in a.extra:
            c, e = x.split('=>', 1); checks.append((c.strip(), e.strip(), 'extra'))
        for c, expect, what in checks:
            try:
                o = re.sub('§.', '', conn.cmd(c))
                short = re.sub(r'\s+', ' ', o); short = short[:220] + ('...' if len(short) > 220 else '')
                if re.search(expect, o, re.M): note(f'[ok] {what}: /{c} -> {short}', 'OK')
                else: bad(f'{what}: /{c} respondeu inesperado -> {short}')
                if c == 'neoforge tps':
                    mt = [float(v) for v in re.findall(r'Mean tick time: ([\d.]+) ms', o)]
                    if mt and max(mt) > 50: warn(f'tick medio alto: {max(mt)} ms (>50 ms = lag)')
            except Exception as e: bad(f'RCON /{c} falhou: {e}')

# ================= 4. parar
note('4/5 parando o servidor', 'ETAPA')
if proc.poll() is None:
    try:
        if not conn: conn = Rcon()
        conn.cmd('stop')
    except Exception as e: warn(f'stop via RCON falhou: {e}')
    try: proc.wait(180); note(f'servidor parado (codigo {proc.returncode})', 'OK')
    except subprocess.TimeoutExpired:
        warn(f'o servidor nao fechou em 3 min; encerrando so o PID {proc.pid} do servidor de teste'); proc.kill()
out.close()

# ================= 5. varrer o log
note('5/5 analisando logs/latest.log', 'ETAPA')
alll = read(LOG).splitlines()
cr = os.path.join(ROOT, 'crash-reports')
for c in (set(os.listdir(cr)) - crash_before if os.path.isdir(cr) else []): bad(f'crash report novo: crash-reports/{c}')
patterns = {
    'mixin': r'Mixin apply.*failed|MixinApplyError|InvalidMixinException|InvalidInjectionException|Critical injection failure|MixinTransformerError',
    'dependencia': r'Missing or unsupported mandatory dependencies|ModLoadingException|Mod .* requires .* (but|which)|missing mandatory dependency',
    'receita': r"Couldn't parse|Parsing error loading recipe|Unknown recipe",
    'crash': r'Encountered an unexpected exception|---- Minecraft Crash Report ----|Failed to start the minecraft server|Exception in server tick loop',
}
own_re = r'comamigos_balance|heartforge|dev\.porting\.balance'
counts = {}
for k, p in patterns.items():
    hits = [l for l in alll if re.search(p, l, re.I)]
    counts[k] = len(hits)
    if k == 'crash':
        for h in hits[:3]: bad(f'crash: {h}')
    for h in [l for l in hits if re.search(own_re, l, re.I)][:10]: bad(f'{k} ligado ao Heartforge: {h}')
err = [l for l in alll if re.search(r'/(ERROR|FATAL)\]', l, re.I)]
trace = [l for l in alll if re.match(r'^\s+at dev\.porting\.balance\.', l)]
if trace: bad(f"excecao passando pelo codigo do mod ({len(trace)} linhas 'at dev.porting.balance...'): {trace[0].strip()}")
for e in [l for l in err if re.search(own_re, l, re.I)][:10]: bad(f'ERROR do Heartforge: {e}')
note(f"log: {len(err)} linhas ERROR/FATAL, mixin={counts['mixin']}, dependencia={counts['dependencia']}, receita={counts['receita']}, crash={counts['crash']}")


def sig(l): return re.sub(r'\d+', '#', re.sub(r'^\[[^\]]*\]\s*', '', l)).strip()


allp = '|'.join(patterns.values())
sigs = sorted({sig(l) for l in alll if re.search(r'/(ERROR|FATAL)\]', l, re.I) or re.search(allp, l, re.I)})
if a.criar_baseline:
    if done:
        with open(BASELINE, 'w', encoding='utf8') as f: f.write('\n'.join(sigs) + '\n')
        note(f'linha de base gravada: {len(sigs)} assinaturas de erro em {BASELINE}', 'OK')
    else: bad('nao gravei linha de base: o servidor nem chegou no Done')
elif os.path.exists(BASELINE):
    base = set(l.lstrip('﻿').rstrip('\r\n') for l in open(BASELINE, encoding='utf8'))
    new = [s for s in sigs if s not in base]
    # o IronsLib consulta o site do autor ao ligar: site fora do ar nao e defeito do pack (docs/PROBLEMAS-CONHECIDOS.md)
    site = 'io.redspace.ironslib.IronsLib/]: Failed to handle Data response'
    if any(site in n for n in new): note('o site do autor do IronsLib nao respondeu; nao conta como falha')
    new = [n for n in new if site not in n]
    for n in new[:15]: bad(f'erro NOVO (nao existia na linha de base): {n}')
    if not new: note(f'nenhum erro novo em relacao a linha de base ({len(base)} erros conhecidos do modpack)', 'OK')
else:
    warn('sem linha de base (reports/baseline-errors.txt). Rode uma vez com o jar aprovado e --criar-baseline.')
finish(sha)
