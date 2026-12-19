"""Mede o que esta pesando no Minecraft que esta ABERTO agora, sem instalar nada nele.

Le: o processo do jogo (amostras das threads com o jstack do Java; uso da placa de video pelos contadores do Windows).
Escreve: um relatorio na tela e em heartforge-pack-tools/teste/_desempenho/<data>.txt. Nao muda nada no jogo.

uso:  python medir-desempenho.py [segundos=20]
Fique dentro do mundo, no lugar que trava, olhando para o que trava, enquanto ele mede. Cada amostra pausa o jogo
por alguns milesimos, entao durante a medicao ele fica um pouco pior do que o normal.

Como ler:
 - "placa de video" perto de 100% e a thread de desenho esperando  -> o limite e a placa (shader, terreno distante,
   resolucao). Mod de logica nao e o culpado.
 - thread de desenho ocupada quase o tempo todo e placa folgada    -> o limite e o processador; a lista "quem aparece
   na thread de desenho" mostra o codigo de quem.
 - "Server thread" ocupada (mundo solo)                             -> e o mundo (criaturas, maquinas), nao o desenho.
"""
import collections, datetime, os, re, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
SECS = int(sys.argv[1]) if len(sys.argv) > 1 else 20
EVERY = 0.5
WIN = os.name == 'nt'


def ps(cmd):
    return subprocess.run(['powershell', '-NoProfile', '-Command', cmd], capture_output=True, text=True, errors='replace').stdout


def find_game():
    """(pid, caminho do executavel java) do cliente aberto."""
    if WIN:
        out = ps("Get-CimInstance Win32_Process -Filter \"Name='javaw.exe' or Name='java.exe'\" | Where-Object { $_.CommandLine -match "
                 "'net\\.minecraft\\.client\\.main|cpw\\.mods\\.bootstraplauncher|neoforgeclient' } | ForEach-Object { \"$($_.ProcessId)|$($_.ExecutablePath)\" }")
    else:
        out = ''
        for line in subprocess.run(['ps', '-eo', 'pid,args'], capture_output=True, text=True).stdout.splitlines():
            if re.search(r'net\.minecraft\.client\.main|bootstraplauncher|neoforgeclient', line) and 'medir-desempenho' not in line:
                pid, args = line.strip().split(None, 1)
                out += f'{pid}|{args.split()[0]}\n'
    rows = [l.strip().split('|', 1) for l in out.splitlines() if '|' in l]
    return (int(rows[0][0]), rows[0][1]) if rows else (None, None)


def find_jstack(java_exe):
    cands = []
    if java_exe:
        cands.append(os.path.join(os.path.dirname(java_exe), 'jstack' + ('.exe' if WIN else '')))
    if os.environ.get('JAVA_HOME'):
        cands.append(os.path.join(os.environ['JAVA_HOME'], 'bin', 'jstack' + ('.exe' if WIN else '')))
    cands.append(shutil.which('jstack') or '')
    for c in cands:
        if c and os.path.isfile(c):
            return c
    return None


def gpu_sample(pid):
    """(% da placa usada por este processo, MB de memoria de video dedicada) ou (None, None)."""
    if not WIN:
        return None, None
    out = ps("$u=(Get-Counter '\\GPU Engine(pid_%d_*)\\Utilization Percentage' -ErrorAction SilentlyContinue).CounterSamples | "
             "Group-Object { ($_.InstanceName -split 'engtype_')[1] } | ForEach-Object { ($_.Group | Measure-Object CookedValue -Sum).Sum } | "
             "Measure-Object -Maximum; $m=((Get-Counter '\\GPU Process Memory(pid_%d_*)\\Dedicated Usage' -ErrorAction SilentlyContinue).CounterSamples | "
             "Measure-Object CookedValue -Sum).Sum; \"$([int]$u.Maximum)|$([int]($m/1MB))\"" % (pid, pid))
    m = re.search(r'(\d+)\|(\d+)', out)
    return (int(m.group(1)), int(m.group(2))) if m else (None, None)


HEAD = re.compile(r'^"([^"]+)".*?cpu=([\d.]+)ms elapsed=([\d.]+)s')
FRAME = re.compile(r'^\s+at ([\w.$/]+)\(')
MIXIN = re.compile(r'\$(?:[a-z0-9]{3}\d{3})\$([a-z0-9_]+)\$')
BASE = ('java.', 'jdk.', 'sun.', 'javax.', 'com.sun.', 'org.lwjgl.', 'it.unimi.', 'com.google.', 'org.spongepowered.', 'cpw.mods.',
        'net.neoforged.fml', 'net.neoforged.bus', 'org.joml.', 'com.mojang.datafixers', 'io.netty.', 'org.apache.', 'kotlin.',
        'org.objectweb.', 'com.llamalad7.', 'org.slf4j.')
MINECRAFT = ('net.minecraft.', 'com.mojang.')


def owner(frame):
    """Nome curto de quem e o codigo deste quadro da pilha (mod, 'minecraft' ou None para Java/bibliotecas)."""
    m = MIXIN.search(frame)
    if m:
        return m.group(1) + ' (enxerto)'
    if frame.startswith(BASE):
        return None
    if frame.startswith(MINECRAFT):
        return 'minecraft'
    if frame.startswith('net.neoforged.'):
        return 'neoforge'
    parts = frame.split('.')
    skip = {'net', 'com', 'org', 'dev', 'io', 'me', 'de', 'team', 'mod', 'mods', 'github', 'gitlab', 'common', 'neoforge', 'forge', 'fabric'}
    names = [p for p in parts[:4] if p not in skip and p[:1].islower()]
    return '.'.join(names[:2]) if names else parts[0]


def group(name):
    return re.sub(r'[-#\s]*\d+$', '', re.sub(r'\d+', '#', name)).strip() or name


pid, java_exe = find_game()
if not pid:
    sys.exit('Nenhum Minecraft aberto. Abra o jogo, entre no mundo que trava e rode de novo.')
jstack = find_jstack(java_exe)
if not jstack:
    sys.exit('Nao achei o jstack do Java (defina JAVA_HOME apontando para um Java completo).')

print(f'Medindo o jogo (processo {pid}) por {SECS} s. Fique no lugar que trava...')
cpu_first, cpu_last, t_first, t_last = {}, {}, None, None
render_state = collections.Counter(); render_top = collections.Counter(); render_any = collections.Counter(); render_leaf = collections.Counter()
other_any = collections.Counter()
gpu, vram, n = [], [], 0
end = time.time() + SECS
while time.time() < end:
    t0 = time.time()
    r = subprocess.run([jstack, str(pid)], capture_output=True, text=True, errors='replace')
    if r.returncode != 0:
        sys.exit('O jstack nao conseguiu ler o jogo: ' + (r.stderr.strip()[:300] or 'sem mensagem'))
    n += 1
    blocks = re.split(r'\n\s*\n', r.stdout)
    for b in blocks:
        lines = b.strip().splitlines()
        if not lines:
            continue
        h = HEAD.match(lines[0])
        if not h:
            continue
        name, cpu = h.group(1), float(h.group(2))
        cpu_first.setdefault(name, cpu); cpu_last[name] = cpu
        frames = [m.group(1) for m in (FRAME.match(l) for l in lines[1:]) if m]
        owners = [o for o in (owner(f) for f in frames) if o]
        if name == 'Render thread':
            st = re.search(r'java\.lang\.Thread\.State: (\w+)', b)
            leaf = frames[0] if frames else ''
            waiting = bool(re.search(r'glfw(SwapBuffers|WaitEvents|PollEvents)|Thread\.(sleep|yield)|LockSupport\.park|nglFinish|glClientWaitSync', ' '.join(frames[:3])))
            render_state['esperando a placa/limite de quadros' if waiting else (st.group(1) if st else '?')] += 1
            mods = [o for o in owners if o not in ('minecraft', 'neoforge')]
            render_top[mods[0] if mods else 'minecraft'] += 1
            for o in set(owners):
                render_any[o] += 1
            render_leaf['.'.join(leaf.split('.')[-2:])] += 1
        elif frames and not re.search(r'LockSupport\.park|Object\.wait|Thread\.sleep|EPoll|WEPoll|Net\.poll|SocketDispatcher|ReferenceQueue|ForkJoinPool\.awaitWork', ' '.join(frames[:4])):
            mods = [o for o in owners if o not in ('minecraft', 'neoforge')]
            if mods and 'State: RUNNABLE' in b:
                other_any[(group(name), mods[0])] += 1
    if t_first is None:
        t_first = time.time()
    t_last = time.time()
    if n % 4 == 1:
        g, v = gpu_sample(pid)
        if g is not None:
            gpu.append(g); vram.append(v)
    time.sleep(max(0.0, EVERY - (time.time() - t0)))

wall = max(0.001, t_last - t_first)
by_group = collections.Counter()
for name in cpu_last:
    by_group[group(name)] += max(0.0, cpu_last[name] - cpu_first.get(name, cpu_last[name]))
cores = os.cpu_count() or 1
out = []
out.append(f'MEDICAO de {datetime.datetime.now():%d/%m/%Y %H:%M}: {n} amostras em {wall:.0f} s, {len(cpu_last)} threads, {cores} nucleos logicos')
out.append('')
out.append('PLACA DE VIDEO (so este jogo)')
if gpu:
    out.append(f'  uso: media {sum(gpu) / len(gpu):.0f}%, pico {max(gpu)}%   memoria de video: {max(vram)} MB   ({len(gpu)} leituras)')
else:
    out.append('  nao consegui ler (so ha contador no Windows)')
out.append('')
out.append('PROCESSADOR, por grupo de threads (100% = um nucleo inteiro ocupado)')
tot = 0.0
for g, ms in by_group.most_common(14):
    pct = ms / (wall * 10.0); tot += pct
    if pct >= 1.0:
        out.append(f'  {pct:6.0f}%  {g}')
out.append(f'  total do jogo: {sum(by_group.values()) / (wall * 10.0):.0f}% de {cores * 100}%')
out.append('')
rs = sum(render_state.values()) or 1
out.append('THREAD DE DESENHO: o que ela estava fazendo em cada amostra')
for s, c in render_state.most_common():
    out.append(f'  {100 * c / rs:5.0f}%  {s}')
out.append('  codigo mais proximo do topo da pilha que nao e do jogo base:')
for s, c in render_top.most_common(12):
    out.append(f'  {100 * c / rs:5.0f}%  {s}')
out.append('  quem aparece em qualquer ponto da pilha (um quadro pode contar varios):')
for s, c in render_any.most_common(14):
    out.append(f'  {100 * c / rs:5.0f}%  {s}')
out.append('  funcao exata no topo:')
for s, c in render_leaf.most_common(8):
    out.append(f'  {100 * c / rs:5.0f}%  {s}')
out.append('')
out.append('OUTRAS THREADS trabalhando (amostras em que estavam ocupadas, por dono do codigo)')
for (g, o), c in other_any.most_common(14):
    out.append(f'  {c:5d}  {g}  <-  {o}')
text = '\n'.join(out)
print('\n' + text)
d = os.path.join(HERE, '_desempenho'); os.makedirs(d, exist_ok=True)
p = os.path.join(d, f'{datetime.datetime.now():%Y%m%d-%H%M%S}.txt')
open(p, 'w', encoding='utf8').write(text + '\n')
print('\nrelatorio salvo em', p)
