# Problemas que já encontramos

Cada item aqui custou tempo de alguém. Leia antes de mexer na área correspondente. Ao encontrar um problema novo,
acrescente-o aqui no mesmo pull request que o corrige.

## Coisas que derrubam o jogo ou o servidor

- **Trocar arquivo com o jogo aberto.** Copiar jar, zip de textura ou config para a instância com o jogo rodando
  derruba o jogo. O pacote de aparência das raças chegou a corromper assim. Feche o jogo antes; use
  `heartforge-pack-tools/teste/jogo-aberto.sh` para conferir.
- **Sobrescrever jar com o servidor ligado.** Sempre parar, trocar, ligar. E só com o servidor vazio.
- **O mesmo mod duas vezes.** Dois jars com o mesmo id (uma versão velha esquecida na pasta) derrubam o jogo na
  abertura. Duas versões de um mesmo pacote de textura ligadas juntas deram ícones pretos.
- **Mod só de cliente no servidor.** Já quebrou o livro de missões. Confira o lado do mod antes de mandar ao
  servidor e registre na seção certa de `servidor-1.21.1-mods.txt`.
- **Mod de jogabilidade fora da lista do pack leve.** Quem usa o pack leve deixa de conseguir entrar. Já aconteceu.
  Todo mod novo entra em `servidor-1.21.1-mods.txt` e em `heartforge-pack-tools/zips/lite_kept.txt`.
- **Mod que troca blocos do mundo.** Mods que substituem blocos (neve acumulada, por exemplo) são caminho sem volta:
  ao remover o mod, os blocos somem. Só com o grupo de acordo e teste em cópia do mundo.
- **Versão lançada ontem.** Prefira versões com pelo menos duas semanas. Versão de um dia costuma ter correção de
  emergência logo depois.
- **Builds marcados como abandonados.** Leia a página do mod. Um deles dizia "não use" na própria versão 1.21.1 e
  só descobrimos no crash.

## Coisas que quebram em silêncio

- **Pacote de textura com condições antigas do respackopts.** O Bray's Bow & Arrows v1.2.2 usa, em 43 arquivos,
  condições que o respackopts 4.x não aceita (uma categoria ou uma escolha tratada como liga/desliga). Não quebra o
  visual, mas cada recarga de texturas registra um erro com rastro completo por arquivo: mais de 20 mil linhas por
  abertura e log de 13 MB, que escondem os erros de verdade. `heartforge-pack-tools/corrigir_brays.py` corrige o zip
  da instância (rode de novo se o pacote for trocado ou baixado outra vez). Ao atualizar um pacote com `.rpo`, rode o
  jogo e procure `respackopts` no log.

- **Comando de jogador atrás de permissão de operador.** O comando raiz `/heartforge` estava restrito, e todos os
  comandos de jogador embaixo dele falhavam com "comando desconhecido" para quem não era operador. Quem testava era
  sempre operador, então ninguém via. **Teste comandos e habilidades com um jogador sem permissão.** A restrição
  vai em cada subcomando de administração, nunca na raiz.
- **Funciona no mundo solo, falha no servidor.** No mundo solo você é operador e cliente e servidor são o mesmo
  processo. Diferenças de permissão e de sincronização só aparecem em servidor dedicado.
- **Item recusado por ter marca de recipiente.** O alforje recusa recipientes para ninguém guardar baú em bolsa.
  Alguns itens ganham essa marca depois de colocados no chão como bloco e passam a ser recusados sem aviso.
- **Config antiga vence padrão novo.** Mudar um valor padrão no código não muda nada para quem já tem o arquivo de
  config: o arquivo antigo continua valendo. Mude o arquivo também.
- **Config de mod vence datapack.** Vários mods têm config própria que passa por cima dos dados (raridade de vila,
  ajustes de poderes de raça). Se o seu dado "não pega", procure a config do mod.
- **Mensagem de commit com aspas.** A mensagem de publicação passa por vários programas no caminho; aspas dentro
  dela quebram o comando. Escreva sem aspas.

## Geradores

- **A ordem importa.** `gen_balance.py` reescreve arquivos de raça que `gen_races.py` também escreve, e
  `gen_affinities.py` lê o resultado dos dois. A ordem é: `gen_balance` → `gen_ent` → `gen_races` →
  `gen_affinities`. Rodar fora de ordem apaga as assinaturas das raças sem erro nenhum.
- **Textos corrigidos à mão são sobrescritos.** Alguns textos de poderes foram reescritos direto nos arquivos
  gerados. Rodar o gerador de novo traz o texto antigo de volta. Sempre confira o `git diff` depois de gerar e
  recupere o que não devia ter mudado. O ideal é levar a correção para dentro do gerador.
- **Regras em dois lugares.** As proibições de raça e classe existem no código (`RaceRules`) e nos dados
  (`gen_race_rules.py`). Mudou um, mude o outro.
- **Missões: valide antes de gerar.** `python gen_quests.py --check` confere cada item, criatura e conquista contra
  o que existe de fato no pack. Depois de adicionar ou remover mod, atualize a lista de ids com `/heartforge dumpids`
  no servidor de teste.
- **Livro de missões: `&` solto vira erro de formatação**, e os textos têm de ir para os dois idiomas do arquivo,
  porque há jogadores com o jogo em inglês.
- **Caminhos do computador.** Nenhum script deve ter caminho fixo de uma máquina. Use `hfpaths.py`.

## Mods e dados de outros mods

- **Leia o código antes de culpar um mod.** Já acusamos o mod errado por ler a config ao contrário (ele punha loot
  normal em baús de mods, não o inverso).
- **Integração com outro mod não pode ser obrigatória.** Classes que tocam em outro mod só podem carregar quando ele
  está presente. Ajustes em código de outros mods usam `@Pseudo` e `require = 0` quando são proteção, `require = 1`
  quando a falha tem de aparecer.
- **Ao remover um mod, remova os nossos ajustes para ele.** E confira se ele adicionava blocos ou itens que já estão
  no mundo.
- **Receitas do Create só aparecem no livro de receitas com o JEI instalado junto.**
- **Poderes de raça têm pegadinhas no formato de dados.** Uma lista vazia de criaturas significou "todas as
  criaturas"; certas condições são ignoradas em certos tipos de poder. Teste o poder no jogo, não confie na leitura.
- **Estrutura rara demais ou colada na outra.** A regra de distância mínima só vale para pedaços novos do mundo. O
  mundo do servidor já está gerado numa área grande: mudança de geração só aparece além dela.

- **Corpse: "Transfer Items" e acessórios.** O Corpse devolve a armadura aos slots, mas os acessórios (que voltam
  como itens extras do corpo) iam para a mochila. O nosso mod os veste no primeiro slot vazio que os aceita (respeita
  as travas de tier); o que não couber vai para a mochila como antes. O Corpse também não avisava o cliente da
  armadura devolvida, que parecia sumida até o inventário sincronizar; agora o inventário é reenviado na hora.

## Visual

- **Teste com shader ligado.** Sob shader, itens na mão são desenhados sem transparência (vidro vira leitoso) e
  modelos com emissão de luz ganham um halo. O que fica bonito sem shader pode ficar errado com ele.
- **A pose do braço do jogador não é nossa.** Mods de animação controlam os braços; mexer no modelo do jogador pelo
  caminho comum não tem efeito visível.
- **Ordem dos pacotes de textura.** O pacote "Heartforge - Ajustes" tem de ficar acima dos pacotes que ele corrige.
- **Mostre antes de instalar.** Item 3D novo: gere as imagens e mostre ao grupo antes de pôr no pack. O estilo é
  escultura em voxel pintada como pixel art; malha lisa e caixa simples já foram recusadas.
- **Flechas são desenhadas pelo nosso mod (`client/Arrow3D`).** Toda flecha com o desenho padrão de flecha vira 3D
  a partir da própria textura. O pacote "trabens-3d-arrows" (EMF) fazia isso antes e deixava flechas invisíveis em
  alguns clientes (as das Sombras Gêmeas em todos); agora ele não alcança essas flechas. Se uma flecha nova sumir ou
  sair estranha, confira se o renderizador dela tem desenho próprio: esses são deixados como o mod os fez.

- **Tela de carregamento: a barra anda pelo tempo medido em cada PC.** A barra do Minecraft conta etapas, não
  tempo, e a última etapa (modelos das criaturas do Entity Model Features e formatos dos blocos) leva cerca de um
  minuto sem desenhar nada: a barra antiga enchia cedo e ficava parada. Agora o jogo anota quanto cada abertura
  levou em `config/heartforge/carregamento.properties` e, da segunda abertura em diante, a barra anda por esse tempo,
  mostra a porcentagem e é redesenhada no meio dessa etapa longa. Sem tempo anotado (primeira abertura), fica a
  barra antiga. Para medir de novo, apague o arquivo.

## Publicação

- **O pack é gerado a partir da instância de quem publica.** Tudo o que estiver na sua pasta da instância vai para
  todo mundo: mod de teste esquecido, config mexida, pacote de textura a mais. Antes de publicar, abra o jogo uma vez
  (para sincronizar), aplique só a mudança, e leia o resumo do que mudou.
- **Quem abre o jogo logo depois da publicação pode ver "Failed file downloads".** O GitHub guarda cópias dos
  arquivos por até 5 minutos: o jogo recebe o índice novo e o jar antigo, o hash não bate e o jar é recusado. Não é
  erro do pack. Quem viu o aviso fecha e abre de novo depois de alguns minutos. Ao avisar o grupo, peça para esperar
  5 minutos antes de abrir.
- **Arquivos pessoais não são sobrescritos.** Opções de vídeo, controles e afins são instalados uma vez e nunca mais.
  Mudar isso para todos exige outro caminho (o mod aplica na primeira abertura).
- **Limite de 100 MB por arquivo no GitHub.** Mod grande que não está no Modrinth vai por link em
  `heartforge-pack-tools/cf_urls.json`, não como arquivo.
- **Arquivo com senha dentro da pasta de config.** Um mod grava ali uma senha de editor web. Os geradores já pulam
  esse arquivo; não tire da lista de exclusão.
- **Tarefa que espera o servidor esvaziar morre com o terminal.** Se você fechar a janela, a espera acaba e o
  servidor fica sem a atualização que o pack já publicou. Deixe a janela aberta até o fim, ou rode desanexado.
- **"Não consegui contar os jogadores" a cada 3 minutos, sem fim.** O servidor mudou de endereço na hospedagem
  (em 12/2026 foi de `sp-20` para `sp-15.raze.host`) e a espera consulta o endereço antigo: o painel diz "ligado", a
  porta recusa, e o reinício nunca acontece. Confira o endereço que o jogo usa para entrar e ponha em
  `RAZE_GAME_HOST` no `heartforge.env`; depois `.\atualizar-heartforge.ps1 -SoReiniciar`.
- **O ensaio para no aviso de mods antes de mostrar o resumo.** Se a publicação adiciona ou remove mod, o
  `HF_ENSAIO=1` termina no aviso e você não vê os outros arquivos que iriam junto (livro de missões regravado pelo
  jogo, configs). Para ver o resumo inteiro sem publicar: `HF_ENSAIO=1 HF_CONFIRMO_MODS=1 sh publish.sh "ensaio"`.

## Ambiente de teste

- **Jogador recém-chegado é intocável.** Há uma proteção de chegada: até o primeiro passo ou ação, nada fere o
  jogador. No cliente de teste isso faz parecer que o dano "não funciona". Ande ou use um item antes.
- **Jogador sem raça escolhida não toma dano** no pack completo. Para testar morte, escolha a raça primeiro ou use o
  cliente leve sem o mod de raças.
- **O cliente leve não substitui o pack inteiro.** Ele prova a lógica do nosso mod; conflito com outros mods, shader
  e pacotes de textura só aparecem no pack completo.
- **Servidor de teste no Linux: 7 erros do Quark.** Montado no Linux, o servidor de teste registra
  `Entity quark:<crab|forgotten|foxhound|shiba|stoneling|toretoise|wraith> has no attributes`, com qualquer jar
  (o publicado também). Não aparece no Windows, nos clientes nem no servidor real (log de 07/12/2026). Esses 7
  entram na linha de base do teste no Linux. Ali também não há PowerShell: use `python3 test-server/testar-heartforge.py`,
  que faz as mesmas checagens do `testar-heartforge.ps1` com a mesma linha de base e os mesmos relatórios.
- **Erro intermitente do Amendments no servidor de teste.** Às vezes a tag `amendments:wall_lanterns`, que o
  Amendments gera na hora, não existe ainda quando as tags carregam, e caem junto `minecraft:mineable/pickaxe`,
  `minecraft:dragon_immune` e `artifacts:mineable/digging_claws` (aparecem como 3 erros "novos"). Em 08/12/2026
  aconteceu numa rodada e não se repetiu nas três seguintes, nem com o jar publicado. Rode o teste de novo antes de
  culpar a sua mudança; se repetir, aí é real.
- **Cliente leve no Linux.** `cliente-leve.sh` roda no Linux com `HEARTFORGE_ATLAUNCHER=~/.local/share/atlauncher`,
  `HEARTFORGE_INSTANCE=<pasta da instância>` e `JAVA_HOME` apontando para um Java 21 (o do ATLauncher fica em
  `runtimes/minecraft/java-runtime-delta/linux/java-runtime-delta`).
