# Heartforge: oficina do pack

Aqui fica tudo o que é preciso para **modificar** o Heartforge: o código do nosso mod, os geradores de conteúdo
(missões, raças, receitas, texturas), as ferramentas de publicação e os testes.

Quem só quer **jogar** não precisa de nada daqui: o pack se atualiza sozinho pelo repositório
[`0ArS0/heartforge`](https://github.com/0ArS0/heartforge). Há dois packs publicados: o completo, no ramo `main`, e o
leve, no ramo `lite`, para máquinas mais fracas. Como entregar o pack a alguém novo está em
[docs/PUBLICAR.md](docs/PUBLICAR.md).

> **ATENÇÃO com o ramo `main`.**
> O `main` deste repositório é o pack que o jogo de todos os jogadores baixa ao abrir. Se o conteúdo da oficina for
> parar lá, o atualizador de todo mundo deixa de achar o pack e ninguém recebe mais atualização até alguém restaurar o
> ramo. A oficina vive no ramo `oficina`; o `main` normalmente só muda pela publicação
> ([docs/PUBLICAR.md](docs/PUBLICAR.md)). Não é proibido enviar para lá, mas o git vai avisar e pedir confirmação
> antes. Ative esse aviso logo depois de clonar (está nos passos abaixo).

## Antes de mexer em qualquer coisa

Leia, nesta ordem:

1. [CONTRIBUINDO.md](CONTRIBUINDO.md): o caminho de uma mudança, do seu PC até os outros jogadores.
2. [docs/BALANCEAMENTO.md](docs/BALANCEAMENTO.md): as regras de equilíbrio. Toda mudança passa por elas.
3. [docs/PROBLEMAS-CONHECIDOS.md](docs/PROBLEMAS-CONHECIDOS.md): os erros que já cometemos, para ninguém repetir.
4. [docs/TESTES.md](docs/TESTES.md): como testar sem quebrar o jogo de ninguém.

Se você usa um assistente de IA para programar, ele deve ler o [CLAUDE.md](CLAUDE.md) antes de tocar em qualquer
arquivo. As mesmas regras estão lá, escritas para ele.

## O que tem aqui

| Pasta | O que é |
|---|---|
| `neoforge-ports/comamigos_balance/` | O mod Heartforge (id `comamigos_balance`): código Java, dados, texturas e os geradores em Python |
| `neoforge-ports/worldgen_cycle_fix/` | Mod pequeno nosso que evita o mundo travar em 0% ao gerar |
| `heartforge-pack-tools/` | Publicação: gera os packs de atualização automática (completo e leve), envia ao servidor, monta os zips |
| `heartforge-pack-tools/teste/` | Cliente de teste leve, que roda um roteiro e tira fotos |
| `test-server/` | Scripts do servidor de teste local (o servidor em si cada um monta o seu) |
| `servidor-1.21.1-mods.txt` | A lista oficial: quais mods vão no servidor e quais são só do cliente |
| `docs/` | Regras, problemas conhecidos, testes e publicação |

O que **não** está aqui, de propósito:

- jars de outros mods (são de outras pessoas; o pack os baixa das fontes oficiais);
- a chave do painel do servidor (`heartforge.env`), que só o responsável pelo servidor tem;
- o servidor de teste montado, mundos, backups e zips.

## Preparar o seu computador (uma vez)

Você precisa de:

- **o Heartforge instalado no ATLauncher** e aberto pelo menos uma vez, para os mods estarem na pasta da instância;
- **Git** (com o Git Bash), **Python 3.12+** com `pip install pillow numpy`, e **Java 21** (Temurin serve);
- uns 6 GB de RAM livres para o servidor de teste.

Clone numa pasta de **caminho curto** (por exemplo `C:\hf`). Os arquivos de dados têm nomes compridos e o Windows
recusa caminhos acima de 260 caracteres; se o clone reclamar de "Filename too long", rode
`git config --global core.longpaths true` e clone de novo num lugar mais curto.

```bash
git clone --single-branch -b oficina https://github.com/0ArS0/heartforge.git hf
cd hf
git config core.hooksPath heartforge-pack-tools/hooks    # o aviso: pede confirmação antes de enviar a oficina para o main

cd neoforge-ports/comamigos_balance
python fetch_libs.py            # copia da sua instância os jars usados só para compilar
cd ..
./gradlew :comamigos_balance:build
```

O jar pronto sai em `neoforge-ports/comamigos_balance/build/libs/heartforge-neoforge-1.21.1-1.0.0.jar`.

Se a sua instância não se chama `HeartForge1121`, ou o ATLauncher não está no lugar padrão, defina a variável de
ambiente `HEARTFORGE_INSTANCE` com o caminho da pasta da instância. Todos os scripts respeitam essa variável
(detalhes em `neoforge-ports/comamigos_balance/hfpaths.py`).

Só quem publica precisa também do pack em si, clonado dentro desta pasta (ele é ignorado pelo git daqui):
`git clone --single-branch -b main https://github.com/0ArS0/heartforge.git heartforge-pack`

Para montar o servidor de teste: `python test-server/montar-servidor-teste.py` e siga o que ele imprimir.

## Versões

Minecraft 1.21.1, NeoForge 21.1.265, Java 21. Não troque nenhuma das três sem combinar com o grupo: muda para
todo mundo e para o servidor ao mesmo tempo.
