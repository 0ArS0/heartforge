"""Monta (ou atualiza) o servidor de TESTE local nesta pasta, a partir da sua instancia do Heartforge.

O que faz:
  1. instala o servidor NeoForge 21.1.265 aqui, se ainda nao existir (baixa o instalador oficial);
  2. deixa a pasta mods igual a lista do servidor real (servidor-1.21.1-mods.txt), copiando da sua instancia;
  3. copia config/ e defaultconfigs/ da instancia na primeira vez (use --configs para copiar de novo);
  4. cria server.properties de teste (so 127.0.0.1, porta 25599, mundo plano) e rcon.env com uma senha local sorteada.

Nao aceita o EULA por voce: abra eula.txt e troque para eula=true depois de ler https://aka.ms/MinecraftEULA.
Depois rode:  powershell -ExecutionPolicy Bypass -File testar-heartforge.ps1

uso: python montar-servidor-teste.py [--configs]
Precisa de Java 21 (JAVA_HOME ou "java" no PATH) e uns 2 GB de disco.
"""
import os, secrets, shutil, subprocess, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__)).replace(chr(92), '/') + '/'
ROOT = os.path.abspath(HERE + '..').replace(chr(92), '/') + '/'
INST = (os.environ.get('HEARTFORGE_INSTANCE') or os.path.join(os.environ.get('APPDATA', ''), 'ATLauncher', 'instances', 'HeartForge1121')).replace(chr(92), '/').rstrip('/') + '/'
NEO = '21.1.265'
INSTALLER = f'https://maven.neoforged.net/releases/net/neoforged/neoforge/{NEO}/neoforge-{NEO}-installer.jar'
JAVA = os.path.join(os.environ['JAVA_HOME'], 'bin', 'java') if os.environ.get('JAVA_HOME') else 'java'

if not os.path.isdir(INST + 'mods'):
    sys.exit('instancia nao encontrada: ' + INST + '  (defina HEARTFORGE_INSTANCE)')

# ---- 1. NeoForge
if not os.path.exists(HERE + f'libraries/net/neoforged/neoforge/{NEO}/win_args.txt'):
    jar = HERE + '_downloads/neoforge-installer.jar'
    os.makedirs(HERE + '_downloads', exist_ok=True)
    print('baixando o instalador do NeoForge', NEO)
    with urllib.request.urlopen(urllib.request.Request(INSTALLER, headers={'User-Agent': 'heartforge-pack-tool'}), timeout=300) as r, open(jar, 'wb') as f:
        shutil.copyfileobj(r, f)
    print('instalando o servidor (alguns minutos)')
    subprocess.run([JAVA, '-jar', jar, '--installServer', HERE.rstrip('/')], check=True, cwd=HERE)
else:
    print('NeoForge', NEO, 'ja instalado')

# ---- 2. mods = lista do servidor real
wanted, section = [], None
for line in open(ROOT + 'servidor-1.21.1-mods.txt', encoding='utf8'):
    line = line.strip()
    if line.startswith('Mods do SERVIDOR'):
        section = 'server'
    elif line.startswith('NAO colocar'):
        section = 'client'
    elif section == 'server' and line.endswith('.jar'):
        wanted.append(line)
os.makedirs(HERE + 'mods', exist_ok=True)
have = {f for f in os.listdir(HERE + 'mods') if f.endswith('.jar')}
removed = sorted(have - set(wanted))
for f in removed:
    os.remove(HERE + 'mods/' + f)
missing, copied = [], 0
for f in wanted:
    src = INST + 'mods/' + f
    if not os.path.exists(src):
        missing.append(f)
    elif f not in have or os.path.getsize(src) != os.path.getsize(HERE + 'mods/' + f):
        shutil.copy2(src, HERE + 'mods/' + f)
        copied += 1
print(f'mods: {len(wanted)} na lista, {copied} copiados, {len(removed)} removidos')
if missing:
    print('FALTAM na sua instancia (abra o jogo uma vez para o pack se atualizar):')
    for f in missing:
        print('  ' + f)

# ---- 3. configs
for d in ('config', 'defaultconfigs'):
    if os.path.isdir(INST + d) and (not os.path.isdir(HERE + d) or '--configs' in sys.argv):
        shutil.copytree(INST + d, HERE + d, dirs_exist_ok=True)
        print('copiado', d)

# ---- 4. arquivos do servidor de teste
if not os.path.exists(HERE + 'rcon.env'):
    pw = secrets.token_urlsafe(18)
    open(HERE + 'rcon.env', 'w', encoding='utf8', newline='\n').write(f'RCON_HOST=127.0.0.1\nRCON_PORT=25598\nRCON_PASSWORD={pw}\n')
    open(HERE + 'server.properties', 'w', encoding='utf8', newline='\n').write('\n'.join([
        'server-ip=127.0.0.1', 'server-port=25599', 'online-mode=false', 'white-list=false', 'enforce-whitelist=false',
        'level-type=minecraft\\:flat', 'motd=HeartForge LOCAL TEST (nao e o servidor real)', 'max-tick-time=60000',
        'enable-rcon=true', 'rcon.port=25598', 'rcon.password=' + pw, 'broadcast-rcon-to-ops=false', 'view-distance=6',
        'simulation-distance=4', 'max-players=4', '']))
    print('criados server.properties e rcon.env (senha local sorteada, fora do git)')
if not os.path.exists(HERE + 'eula.txt') or 'eula=true' not in open(HERE + 'eula.txt', encoding='utf8', errors='ignore').read():
    if not os.path.exists(HERE + 'eula.txt'):
        open(HERE + 'eula.txt', 'w', encoding='utf8', newline='\n').write('# leia https://aka.ms/MinecraftEULA e troque para true se concordar\neula=false\n')
    print('\nFALTA VOCE: abra test-server/eula.txt e troque para eula=true (o servidor nao sobe sem isso).')
print('\npronto. Teste com:  powershell -ExecutionPolicy Bypass -File testar-heartforge.ps1')
