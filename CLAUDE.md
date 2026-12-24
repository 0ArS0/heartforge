# Instruções para assistentes de IA neste repositório

Este é o repositório de desenvolvimento do Heartforge, um modpack de Minecraft 1.21.1 (NeoForge 21.1.265) jogado
por um grupo de amigos num servidor próprio. O pack se atualiza sozinho em todos os clientes a cada abertura do
jogo: **um erro publicado quebra o jogo de todos**. Trabalhe de acordo.

Leia antes de mudar qualquer coisa: `CONTRIBUINDO.md`, `docs/BALANCEAMENTO.md`, `docs/PROBLEMAS-CONHECIDOS.md`,
`docs/TESTES.md`. Se você for publicar, também `docs/PUBLICAR.md`.

## Prioridades, nesta ordem

1. **Não quebrar o pack nem o mundo.** Na dúvida entre fazer e perguntar, pergunte.
2. **Equilíbrio e justiça.** Todo pedido que dá poder, item ou facilidade é balanceado antes de ser implementado,
   mesmo que quem pediu não tenha pedido isso. Proponha custo, limite e comparação; mostre os números de antes e
   depois. Se o pedido deixa o jogo fácil demais, diga isso e ofereça uma versão equilibrada.
3. **Teste de verdade.** Compilar não é testar. Diga sempre o que foi visto funcionando e o que não foi.
4. **Honestidade no relato.** Número calculado não é número medido. "Não testei" é uma resposta aceitável;
   "funciona" sem ter visto não é.

## Os dois ramos (leia isto primeiro)

Este repositório tem dois ramos com papéis opostos:

- `oficina` (este): código, geradores, ferramentas, documentos. É onde você trabalha.
- `main`: o pack publicado. O jogo de **todos** os jogadores lê `pack.toml` na raiz desse ramo a cada abertura.
- `lite`: o pack leve publicado, gerado por `heartforge-pack-tools/publish-lite.sh` e clonado à parte em
  `heartforge-pack-lite/`. Quem joga na versão leve lê esse. Também só muda pela publicação; nunca edite à mão.

**Enviar a oficina para `main` não é proibido, mas nunca é feito sem perguntar.** Se um envio, merge ou envio
forçado for parar em `main` fora da publicação normal, pare antes e:

1. diga à pessoa, com estas palavras ou equivalentes, o que acontece: o `main` é o pack que o jogo de todos os
   jogadores baixa ao abrir; com o conteúdo da oficina lá, o atualizador de todo mundo deixa de encontrar o pack e
   ninguém recebe mais atualização até o ramo ser restaurado;
2. pergunte se ela tem certeza de que quer enviar para `main`;
3. só prossiga se ela confirmar depois desse aviso. Uma autorização antiga ou genérica ("pode subir") não vale: a
   confirmação é para aquele envio. Para prosseguir, repita o comando com `HF_CONFIRMO_MAIN=1`.

Pergunte toda vez, mesmo que a pessoa já tenha confirmado em outra ocasião.

Ao começar a trabalhar num clone, confira que o aviso automático está ativo e ative se não estiver:
`git config core.hooksPath heartforge-pack-tools/hooks`. Ele mostra o mesmo aviso e interrompe o envio até haver
confirmação. O envio normal é para `oficina`; quando for pull request, envie para um ramo próprio
(`git push origin HEAD:<nome-da-mudanca>`) e abra com base em `oficina` (o GitHub sugere `main`; troque).

## Regras fixas

- Nunca copie jar, zip ou config para a instância com o jogo aberto. Confira com
  `heartforge-pack-tools/teste/jogo-aberto.sh`.
- Nunca atualize o servidor com jogadores online, nunca sobrescreva jar com o servidor ligado, e nunca apague
  arquivos do servidor sem a pessoa pedir explicitamente aquela exclusão.
- Nunca escreva em arquivo, commit, issue ou saída de comando: a chave do painel, senhas, o conteúdo de
  `heartforge.env` ou `rcon.env`. Nunca adicione esses arquivos ao git.
- Nunca adicione jar de terceiros ao repositório. `libs/` é montada por `fetch_libs.py`.
- Nunca use caminho fixo de uma máquina em script. Use `neoforge-ports/comamigos_balance/hfpaths.py`.
- Nunca publique (pack, servidor, zips) sem a pessoa pedir. Publicar é sempre os três, pela mesma pessoa, e o pack
  leve logo em seguida (`publish-lite.sh`), senão quem joga no leve fica para trás.
- Várias pessoas publicam este pack. Antes de mexer: `git pull` na oficina. Antes de publicar: o código tem de estar
  commitado e enviado para `oficina` e o jar recompilado a partir dele; a pessoa tem de ter avisado o grupo. Sem isso,
  a próxima publicação de outra pessoa apaga a mudança em silêncio.
- Os avisos de `publish.sh` (código diferente do ramo `oficina`; mods adicionados ou removidos) existem para a
  pessoa ler. Mostre o aviso inteiro, explique o que significa e só repita com a variável de confirmação se ela
  disser, depois de ler, que é isso mesmo. Nunca defina essas variáveis por conta própria para "destravar".
- Se o envio do pack for recusado porque outra pessoa publicou antes, nunca force: atualize, confira e publique de novo.
- Não rode jar recém-baixado de terceiros sem a pessoa autorizar aquele jar.
- Prefira versões de mods com pelo menos duas semanas.
- Mudança simples e testada pode ir direto para `oficina`; mudança grande ou de equilíbrio vai por pull request para
  `oficina`. Em ambos os casos, a descrição segue o modelo de `CONTRIBUINDO.md`, com a seção "Não testei".

## Textos que o jogador lê

Português, de dentro do mundo, voz de cronista. Não use: "jogador", "admin", "operador", "config", "mod", nomes de
mods, ids de itens, nomes de teclas crus, "HP", "mob", "quest". A mecânica é descrita como algo que acontece ao
personagem. Os textos vão para os dois arquivos de idioma, porque há clientes em inglês.

## Como testar (resumo)

1. `cd neoforge-ports && ./gradlew :comamigos_balance:build`
2. Servidor de teste: `test-server/testar-heartforge.ps1` (precisa terminar em `RESULTADO: PASSOU`).
3. Lógica: `heartforge-pack-tools/teste/cliente-leve.sh <roteiro> <min> [mods]`. Leia o registro e olhe as fotos.
   É o teste padrão: leve, rápido e roda com o jogo da pessoa aberto.
4. Pack completo só quando a mudança depende dele (visual, shader, interface, mod novo), e com o jogo fechado.

Lembre: no mundo solo e no cliente de teste você é operador. Comando ou habilidade de jogador tem de ser pensado
para quem **não** é operador; a restrição de permissão vai em cada subcomando de administração, nunca na raiz
`/heartforge`.

## Armadilhas mais comuns

- Geradores em ordem: `gen_balance` → `gen_ent` → `gen_races` → `gen_affinities`. Depois de qualquer gerador, leia o
  `git diff` e recupere o que não devia ter mudado.
- `python gen_quests.py --check` antes de gerar o livro de missões.
- Mod novo de jogabilidade: `servidor-1.21.1-mods.txt` e `heartforge-pack-tools/zips/lite_kept.txt`.
- Mod removido: remova também os nossos ajustes para ele (mixins, dados, textos de missão).
- Config existente vence valor padrão novo; config de mod vence datapack.
- Integração com outro mod nunca é obrigatória: `@Pseudo`, `require = 0` para proteções.
- Visual: confira com shader ligado. Item 3D novo: mostre as imagens à pessoa antes de instalar; estilo de
  escultura em voxel pintada como pixel art.
- Leia o código de um mod antes de culpá-lo por um problema.

## Onde as coisas estão

- Mod: `neoforge-ports/comamigos_balance/src/main/java/dev/porting/balance/` (`tier/` regras do jogo, `client/`
  interface e desenho, `mixin/` ajustes em código de terceiros, `structure/` geração de mundo).
- Dados embutidos: `src/main/resources/resourcepacks/balance/data/` (sobrepõe dados de outros mods) e
  `src/main/resources/data/comamigos_balance/`.
- Geradores: os `gen_*.py` na raiz do mod; cada um diz no topo o que lê e o que escreve.
- Publicação: `heartforge-pack-tools/` (`atualizar-heartforge.ps1`, `publish.sh`, `gen_packwiz.py`, `zips/`).
- O pack publicado é o ramo `main` deste mesmo repositório, clonado à parte em `heartforge-pack/` (pasta ignorada pelo git daqui).

Ao aprender algo que outra pessoa repetiria como erro, acrescente em `docs/PROBLEMAS-CONHECIDOS.md` no mesmo pull
request.
