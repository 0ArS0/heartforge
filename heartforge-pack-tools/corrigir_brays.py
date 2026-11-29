"""Corrige as condicoes do pacote de textura "Bray's Bow & Arrows" para o respackopts 4.x.

O pacote (v1.2.2) declara a configuracao no formato antigo (version 13) e 43 arquivos .rpo usam condicoes que nao
sao liga/desliga:
  - "braysBetterBowAndArrows.vanillaTextures" (com ou sem "!"): vanillaTextures e uma CATEGORIA inteira;
  - "!braysBetterBowAndArrows.vanillaTextures.bow": bow e uma ESCOLHA (bray / vanilla).
O respackopts 4.14 nao converte isso para verdadeiro/falso e registra um erro com rastro completo por arquivo, a cada
recarga de texturas (mais de 20 mil linhas por abertura, log de 13 MB). O pacote nao tem opcao propria para a besta,
entao essas condicoes passam a seguir a escolha do arco:
  - arquivos dentro de .../vanilla_textures/  ->  braysBetterBowAndArrows.vanillaTextures.bow.vanilla
  - os demais (estilo Bray)                   ->  braysBetterBowAndArrows.vanillaTextures.bow.bray

Mexe so nesses 43 .rpo; o resto do zip e copiado byte a byte. Pode rodar de novo: se ja estiver corrigido, nao muda nada.
Feche o jogo antes (trocar pacote de textura com o jogo aberto derruba o jogo).

uso: python corrigir_brays.py            (corrige o zip da instancia)
     python corrigir_brays.py --check    (so diz quantas condicoes estao quebradas)
"""
import glob, os, re, shutil, sys, zipfile

I = (os.environ.get('HEARTFORGE_INSTANCE') or os.path.join(os.environ.get('APPDATA', ''), 'ATLauncher', 'instances', 'HeartForge1121')).replace(chr(92), '/').rstrip('/') + '/'
P = 'braysBetterBowAndArrows.vanillaTextures'
BROKEN = re.compile(r'condition:\s*"!?' + re.escape(P) + r'(\.bow)?"')

zips = [z for z in glob.glob(I + 'resourcepacks/*.zip') if "Bray's Bow & Arrows" in z]
if not zips:
    sys.exit('pacote Bray\'s Bow & Arrows nao encontrado em ' + I + 'resourcepacks/  (defina HEARTFORGE_INSTANCE)')

for path in zips:
    with zipfile.ZipFile(path) as src:
        names = [n for n in src.namelist() if n.endswith('.rpo') and BROKEN.search(src.read(n).decode('utf8', 'replace'))]
        print(f'{os.path.basename(path)}: {len(names)} condicoes quebradas')
        if not names or '--check' in sys.argv:
            continue
        tmp = path + '.tmp'
        with zipfile.ZipFile(tmp, 'w') as dst:
            for info in src.infolist():
                data = src.read(info.filename)
                if info.filename in names:
                    want = P + ('.bow.vanilla' if '/vanilla_textures/' in info.filename else '.bow.bray')
                    data = BROKEN.sub(f'condition: "{want}"', data.decode('utf8')).encode('utf8')
                dst.writestr(info, data)
    shutil.move(tmp, path)
    print('  corrigido')
