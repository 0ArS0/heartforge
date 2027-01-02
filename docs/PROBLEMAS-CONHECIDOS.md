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
- **Esquema grande demais num canhão de esquemas.** O servidor caiu duas vezes (19 e 20/12/2026) assim que o dono da
  base entrava: o canhão do Create tentava abrir um esquema de 200 KB, o servidor ficava preso mais de 60 segundos
  num único instante e se derrubava (`ServerHangWatchdog`, com `SchematicannonBlockEntity` no relatório). Com a área
  carregando a cada entrada, vira ciclo. Saída sem apagar nada: com o servidor vazio, renomear o arquivo em
  `/schematics/uploaded/<conta>/` para `.bak`; o canhão passa a ver um esquema vazio e a pessoa consegue entrar e
  tirá-lo. Esquema desse tamanho tem de ser dividido em pedaços.
- **Motor de física das aeronaves na porta da voz.** O `sable` (base do Create Aeronautics) abre um canal UDP na
  porta do servidor, a mesma que o bate-papo por voz usa quando está com `port=-1` (é o caso do servidor real). A
  voz não sobe (`Failed to run voice chat at UDP port`). No servidor de teste isso aparece como três erros novos do
  `voicechat`; não é outro jogo aberto ocupando a porta. Ou se desliga o canal (`disable_udp_pipeline = true` em
  `sable-common.toml`, com mais atraso nas naves, segundo o próprio mod), ou a voz ganha uma porta separada na
  hospedagem. As aeronaves saíram da publicação de 20/12/2026 por isso; o ramo `aeronautica-equilibrio` guarda as
  receitas.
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

- **O comando de origem aceita uma raça ausente da seleção.** Confira a lista `origins` de `origin_layers/origin.json` dentro do jar. A lista `exclude_random` só exclui do sorteio. Testar com `origin set` sozinho não valida o menu.

- **`gen_affinities.py` está atrás dos textos publicados.** As linhas de afinidade e interdito foram melhoradas direto nos
  JSON e o gerador devolve as antigas. Depois de rodá-lo, restaure com `git checkout` os `afinidade_*`, `interdito_*` e
  `elf.json` que não eram o alvo da mudança.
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
- **Complemento com dados malformados reprova o servidor de teste.** O `sablephysicscompat` 1.3.0 traz a tag
  `sable:bouncy` e uma tabela de materiais flutuantes que não carregam (uma lista onde o `sable` espera um objeto).
  O servidor sobe, mas são dois erros novos a cada rodada. Leia os erros de um mod novo antes de regravar a linha de
  base: aqui o certo foi deixar o complemento de fora.
- **`sable` + ModernFix: erro de conferência no servidor.** Ao terminar de carregar, a conferência de ajustes do
  ModernFix tropeça num ajuste do `sable` que só existe no cliente (`LocalPlayer for invalid dist`). O erro é
  capturado e o servidor segue a 20 TPS, mas aparece como erro novo e às vezes não aparece (depende de o servidor
  ficar no ar tempo bastante). Para as aeronaves voltarem, esse entra na linha de base.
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
- **Barra de armadura acima de 20 parecia quase vazia (resolvido).** A barra detalhada jogava fora a primeira
  fileira e desenhava só o excedente: 24 de armadura parecia 4. Agora `ArmorLayersMixin` mantém a primeira fileira e
  `ArmorLayers` pinta as seguintes por cima (laranja, vermelho, violeta), com "2x", "3x" ao lado. Vale mesmo com
  `toggleArmorOverflow` ligado na config de cada um. Para testar no cliente leve (roteiro `barra-armadura.txt`), a
  barra detalhada exige o EclipseUI, e passar de 30 de armadura exige o AttributeFix, com Bookshelf e Prickle.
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
- **Instância leve apontada para o pack completo.** O pack leve tem endereço próprio (ramo `lite`). Se o comando
  de atualização de uma instância leve usar o endereço de `main`, ela baixa os mods visuais pesados e as
  configurações do completo, e deixa de ser leve sem aviso nenhum.
- **Esquecer o pack leve depois de publicar.** `publish-lite.sh` é um passo separado. Sem ele, quem joga no leve
  fica com o jar antigo e o servidor pode recusar a entrada.
- **Zip regravado no meio de um envio.** O navegador acusa "arquivo ilegível" quando o zip muda enquanto sobe para
  o Drive. `make_export.py`, `make_lite.py` e `publish-lite.sh` regravam os zips: combine antes com quem está
  enviando.
- **A instância não liga a atualização sozinha.** Importar o zip não basta: o comando que roda antes de o jogo
  abrir é configurado à mão na instância (está em `docs/PUBLICAR.md`). Sem ele, a pessoa fica na versão do zip.
- **O ensaio para no aviso de mods antes de mostrar o resumo.** Se a publicação adiciona ou remove mod, o
  `HF_ENSAIO=1` termina no aviso e você não vê os outros arquivos que iriam junto (livro de missões regravado pelo
  jogo, configs). Para ver o resumo inteiro sem publicar: `HF_ENSAIO=1 HF_CONFIRMO_MODS=1 sh publish.sh "ensaio"`.

## Ambiente de teste

- **Jogador recém-chegado é intocável.** Há uma proteção de chegada: até o primeiro passo ou ação, nada fere o
  jogador. No cliente de teste isso faz parecer que o dano "não funciona". Ande ou use um item antes.
- **Jogador sem raça escolhida não toma dano** no pack completo. Para testar morte, escolha a raça primeiro ou use o
  cliente leve sem o mod de raças.
- **Cliente leve fecha em 5 segundos no Windows.** `Unsupported major.minor version 65.0`: o `JAVA_HOME` da
  máquina aponta para um Java 17. Exporte o Java 21 do ATLauncher antes de chamar o script (e antes do gradle):
  `export JAVA_HOME="$APPDATA/ATLauncher/runtimes/minecraft/java-runtime-delta/windows-x64/java-runtime-delta"`.
- **"Passos do roteiro registrados: 0".** O jogo abriu mas parou na tela de erro de dependência: faltou um mod de
  que algum dos indicados precisa. Procure `Missing or unsupported mandatory dependencies` no registro e acrescente
  o nome que falta à chamada (a barra de armadura detalhada, por exemplo, pede `EclipseUI`).
- **O mundo do cliente leve é pacífico.** Criatura hostil invocada some na hora ("No entity was found"). Ponha
  `cmd difficulty normal` no começo do roteiro que precisa de monstro ou chefe.
- **Cura instantânea fere o Demônio.** `effect give @s instant_health` num roteiro mata quem ainda está com esse sangue: troque a linhagem
  antes de curar.
- **O mundo do cliente leve está no primeiro patamar.** Equipamento de patamar mais alto rende menos ali (diamante
  completo dá 15 de armadura, não 20). Conte com isso ao comparar números com o servidor.
- **O Colosso de Ferro não aceita dano por comando.** O Ferrous Wroughtnaut só é ferido logo depois do próprio
  ataque; `/damage` é recusado sempre (0 de 400 tentativas). Por isso a fúria dele (`tier/BossTrial.java`) nunca
  foi exercitada num roteiro: só lutando de verdade.
- **O cliente leve não substitui o pack inteiro.** Ele prova a lógica do nosso mod; conflito com outros mods, shader
  e pacotes de textura só aparecem no pack completo.
- **Servidor de teste no Linux: 7 erros do Quark.** Montado no Linux, o servidor de teste registra
  `Entity quark:<crab|forgotten|foxhound|shiba|stoneling|toretoise|wraith> has no attributes`, com qualquer jar
  (o publicado também). Não aparece nos clientes nem no servidor real (log de 07/12/2026). No Windows aparece às vezes,
  com o PC ocupado e a subida lenta (26/12 e 28/12/2026, 8 minutos): rode de novo, sem gravar na linha de base. Esses 7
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

- **Dois testes locais simultâneos podem trocar o jar durante a partida.** Antes de rodar testar-heartforge.ps1, confira se outro teste já iniciou na mesma pasta. A porta ainda pode estar livre durante o carregamento. Se houver sobreposição, descarte o resultado e repita isoladamente com o jar correto.

- **"Target is invulnerable" no cliente leve.** O NeoOrigins protege quem ainda não terminou a escolha na tela, mesmo com a
  raça dada por comando. Para testar golpes recebidos, ligue `[skip_initial_selection] enabled` no `gameplay.toml` do
  cliente de teste.

- **As asas do Dracônico são nossas, o voo é do Fantastic Wings.** O desenho vem de `looks3d/drac_wings.py` (exportado por
  `looks3d/export_beyond.py draconico` para `heartforge_wings/`) e é posto no corpo por `client/DragonWings`; `LayerWingsMixin`
  esconde o modelo do outro mod nele. Ao mexer em asa, confira que só um par aparece, parado e voando, nas etapas 0 a 3.

- **Cliente leve com linhagens.** O NeoOrigins abre o seletor de classe por cima da tela até as duas escolhas existirem: dê
  também a classe por comando, ou conclua o seletor com `click`. Dormir só passa a noite com `doDaylightCycle true`. Fechar
  o cliente anterior é obrigatório antes do seguinte; o número em `_cliente/pid` nem sempre é o do jogo, confira a linha de
  comando do `java.exe` (`teste/_cliente/args.txt`).
- **Prova "de uma só vez" precisa de um fim escrito.** A noite fria do Dracônico guardava a contagem depois do amanhecer e
  se completava em pedaços. Ao criar prova nova em `LineageTrials`, teste também o que deve zerá-la.
- **Servidor de teste e cliente de teste ao mesmo tempo.** O servidor roda com prioridade baixa: com um jogo medindo FPS ao
  lado, o carregamento das missões de outro mod passou de 60 s e o vigia derrubou o servidor. Rode um de cada vez. O erro do
  Iron's Lib "Failed to handle Data response" é o site dele fora do ar ou o servidor já desligando: repita o teste.
- **Ao medir FPS, troque uma coisa por vez.** O peito com o coração do Barão custava 11%, e a culpa caiu nas faces do desenho. Com um
  décimo delas a queda continuou: era o vampiro que o Barão faz, e não o coração. Meça também com outro coração, de dia e de noite, em três idas e voltas
  (`roteiros/coracoes-tomados-custo.txt`).
- **Item 3D nosso na mão, em primeira pessoa, só vale visto no pack completo.** O Punchy deita na palma tudo o que se segura; no cliente leve o coração
  aparecia de pé. `TakenClient.stand` o levanta quando esse mod está presente.
- **Tela que cobre tudo não pode pagar pelo que está atrás.** A tela da linhagem derrubava o FPS de 79 para 38 no pack completo:
  o mundo seguia sendo desenhado por trás e o corpo (até 40 mil faces) era refeito a cada quadro. `LineageCoverMixin` não
  desenha o mundo enquanto ela está aberta, e `LineageScreen.paint` pinta o corpo à parte, cerca de 30 vezes por segundo. Ao
  mexer nela, rode `roteiros/linhagem-tela-fps.txt`; o cliente leve guarda o shader ligado da última vez, então confira qual é.
- **Névoa curta sem shader.** Sem shader, quem decide a distância da névoa é o Atmospherics
  (`config/ambientfog/biome_fog.json`), não o Voxy nem o Sodium: por bioma, com valores separados para a noite, que já
  valem no entardecer. Com 250 a 300 blocos o terreno distante vira uma mancha. O Roxy estica esse fim no terreno
  distante, mas não o bastante. O jogo regrava o arquivo: só mexa nele com o jogo fechado. O arquivo lista só os 60 biomas do
  jogo base: afastar a névoa neles (testado em 27/12/2026) não mudou uma montanha que parece ser de outro mod.
- **Abertura lenta: meça antes de culpar a quantidade de mods.** O `latest.log` traz a conta em "ModifyBakingResult ... took".
  Em 27/12/2026, numa abertura de 356 s, o `foundation` (dentro do Wildernature) gastava 55 s montando todos os modelos do
  jogo só para embrulhar os blocos imitadores, e o More Culling uns 30 s calculando formas de blocos que ninguém ia ver.
  Ver `FoundationMimicSpeedMixin` e `MoreCullingShapesLaterMixin`.
  Os ~70 s de tela parada depois do "atlas/chest.png" são o Entity Model Features lendo as animações das criaturas; um terço
  disso eram exceções descartadas (`ModelMathSpeedMixin`). Para achar algo assim, tire vários `jcmd <pid> Thread.print`.
- **"zip END header not found" ao abrir o jogo** é jar cortado: copiado no meio de um build ou de um download. O cliente de teste recusa
  jar assim. Na instância de alguém, apague o jar cortado e abra de novo: o atualizador baixa outro.
- **Personagem que não perde vida no cliente de teste.** Numa pasta `_cliente` nova, o NeoOrigins deixa invulnerável quem ainda tem escolha
  de origem pendente. Antes de concluir que um golpe não fere, tire a dúvida com `cmd damage @s 5`. E o ofício de minerador já quebra pedra
  com a mão: prova de mineração usa outro ofício.
- **`isDay()` ao acordar ainda diz noite.** O jogo muda a hora, acorda todos e só depois recalcula a claridade. No evento de acordar, use a hora.
- **Texto com `%` em `I18n.get`** sai com "Format error:" na frente. Use `Component.translatable(...).getString()`.
- **Fechar à força o cliente de teste abre a janela do Crash Assistant**, que parece um crash do jogo da pessoa. Tire esse
  jar da cópia de teste. Ao medir, confira também a memória: com `-Xmx` justo, a entrada no mundo fica 10 vezes mais lenta.
- **O pack leve não cabe em 8 GB de RAM.** Medido em 27/12/2026, num mundo plano: 5,7 GB realmente em uso e 11,4 GB no
  processo, com limite de 8 GB. Com limite de 6 GB ele abre o menu e fica sem memória ao entrar no mundo.
- **Tecla que manda comando expulsa quem a segura.** Tecla presa repete o clique umas 30 vezes por segundo, e cada comando
  pesa 20 na contagem do servidor (limite 200): "Kicked for spamming". Aconteceu com o rugido na 1.0.129. Tecla nova que
  usa `sendCommand` passa por `CommandKey`. No mundo solo e para operador a expulsão não acontece, então o teste não acusa.

## Camada de brilho vira quadrado preto com shader

`RenderType.eyes` soma a luz: sem shader, pixel preto não aparece. Com shader, o pixel preto opaco é pintado de preto. Deixe transparente
(alfa 0) o que não brilha. E cor clara somada sobre céu ou pele estoura para branco e rosa: desenhe a cor sólida e some só um pouco.

## "Failed to handle Data response" do IronsLib no teste de servidor

O mod busca um cache no site do autor ao ligar. Site fora do ar ou resposta tardia, com o servidor de teste já fechando, viram erro no registro.
Não é o nosso jar. Desde 28/12/2026 o teste avisa e não reprova por essa mensagem, e só por ela; qualquer outro erro novo ainda reprova.

## "Timed out" uns 30 segundos depois de entrar

O PC que congela ao montar o mundo não responde, e o jogo derruba quem fica 30 s sem responder. Até a 1.0.130 isso expulsava quem tem PC
lento logo depois de "joined the game". `SlowEntryKeepAliveMixin` e `SlowEntryReadTimeoutMixin` (servidor) dão 90 s nos três primeiros
minutos da conexão; depois volta o limite normal, para quem cai no meio de uma luta não ficar parado apanhando. Para repetir o teste,
suspenda o processo do cliente logo depois da entrada, num servidor de verdade: no mundo solo esse limite não existe.

## "Não acho nenhum dragão" (e quase todos os que aparecem estão mortos)

O Ice and Fire espalha ossadas de dragão como enfeite: nos arquivos do mundo são entidades `*_dragon` com `ModelDead: 1`. Em 28/12/2026 havia
701 ossadas e 27 vivos. O nosso pack espaça tocas e ninhos em 96 chunks (o original usa 18 e 15), e a chance de 30% do próprio mod se soma a
isso. Mudar o espaçamento só vale para terra nova. Dragão selvagem não some sozinho, mesmo com `canDespawn: true`: ele se declara permanente.

## Livro escrito com título de mais de 32 letras expulsa quem o recebe

O jogo recusa o título ao mandar o item pela rede ("Failed to encode") e a pessoa cai; o item também não é salvo. Livro criado por código
passa por `BossCompassItem.title`. No mundo solo nada acontece, porque ali o item não atravessa a rede.

## Ícone de item que desenha uma criatura derruba o FPS

As estátuas de chefe desenhavam a criatura inteira, com animação, em cada espaço da bolsa e em cada quadro: um baú cheio delas eram 48 chefes
na tela. `BossStatueClient` esculpe cada chefe uma vez, no máximo 4 ms por quadro, e daí em diante o ícone é uma imagem pronta e o bloco é
uma malha parada. Item novo que mostra criatura segue o mesmo caminho.

## Item na mão muda de eixo por um quadro ao trocar de mão

O punchy desenha a nossa mão com os contextos de terceira pessoa, então "é a minha mão?" não se responde pelo contexto. Responder pela distância
até a câmera também falha: durante a troca a mão se afasta e, por um quadro, o item é tratado como o de outra pessoa e deita. `TakenClient.mine()`
pergunta se há um corpo sendo desenhado (`RenderLivingEvent`). Para ver esse tipo de defeito use o passo `burst`; numa foto só ele não aparece.

## "Internal Exception" e queda do servidor ao ouvir um som

Alguns sons do servidor chegam aos mods na linha de execução da rede, não na do desenho. Mod que guarda o som numa lista comum quebra quando as
duas mexem nela ao mesmo tempo, e um erro ali derruba a conexão. Aconteceu com o snappy_blocks (`Pops.sound`): só apanhar o erro esperado não
bastou, porque ele muda de forma (`ConcurrentModificationException` em 02/12/2026, `NullPointerException` em 28/12/2026).
`SnappySoundGuardMixin` passa o som para a linha do desenho. Proteção nova desse tipo faz o mesmo. A pilha fica em `debug/disconnect-*.txt`.

## O jogo fecha ao entrar no servidor depois de um mundo solo (ou o contrário)

Os números internos dos blocos mudam entre um mundo solo e o servidor. O Roxy guarda uma tabela de cores por número, feita uma vez só
(`RoxyColorBridge.MAPPERS`), e depois da troca o terreno distante pergunta a cor ao mod errado: `Cannot get property ... does not exist in Block{...}`
com `ModelBakerySubsystem` na pilha (21/11, 03/12 e 31/12/2026). O bloco e o mod que aparecem no erro não têm culpa. `VoxyColorIds` esvazia a tabela
quando os números mudam. Sem ele, o contorno é fechar o jogo antes de trocar. Outro mod que guarde coisas pelo número do bloco terá o mesmo defeito.

Conferido em 2026-12-31 no pack completo, com um bloco de cada tipo dos mods em volta do ponto de chegada: sem o conserto o
jogo fechou ao entrar (`Cannot get property ... create:packager`); com ele, entrou e seguiu. Para repetir: roteiro
`solo-para-servidor.txt` com o servidor de teste ligado.

## Criatura pintada com a imagem de outra coisa (dragão sem corpo, asas em placas douradas)

O arquivo está certo e o mod pede o certo; quem está errada é a imagem guardada na placa de vídeo sob o número daquela textura. Aconteceu com o
dragão de fogo em 28/12/2026, no meio de uma sessão longa, vivo e morto, com e sem shader e com o Voxy desligado. No pack completo recém-aberto as
12 cores saem certas, na 1.0.135 e na seguinte: não adianta procurar no arquivo nem fotografar um mundo novo. Trocar a textura de propósito
(`spoil` no roteiro `textura-trocada.txt`) dá exatamente a mesma imagem. **Quem faz a troca ainda não é conhecido.**

`TextureWatch` mede a textura das criaturas à vista contra o arquivo e recarrega a certa quando o tamanho não bate. Quando isso acontece, o
`latest.log` ganha uma linha `Texture ... on the card and ... in its file`, e a imagem intrusa fica em `debug/heartforge-textura-*.png`: peça os
dois a quem viu, porque são a pista do culpado. Ele só percebe troca por imagem de outro tamanho, e só olha a textura principal da criatura.

## Comida que é chave de progresso não funciona para algumas linhagens

A dieta da linhagem (`OffDiet`) já apagou os efeitos bons da comida errada, e com eles o Terceiro Olho da fruta do Sonho
do Demônio, sem o qual o Occultism não anda. Hoje a comida errada só não alimenta e dá enjoo; os efeitos ficam. Ao mexer
na dieta, lembre que há comidas que são chave de progresso, não alimento.

## Uma abelha solta do frasco vira quatro

O Realistic Bees dá companheiras a toda abelha que vê pela primeira vez e só reconhece a origem das que nascem na natureza:
as do frasco (Buzzier Bees) e do ovo também ganhavam, e o ciclo pegar e soltar multiplicava abelhas sem fim. `LoneBees`
marca as que não vieram da natureza. Mod novo que guarde e solte criaturas: teste pegar e soltar uma abelha e conte.

## Não coloque o Jade no servidor: derruba

O Jade desenha no cliente, mas o que só o servidor sabe (abelhas dentro da colmeia, conteúdo de baú) viria do Jade
instalado no servidor. Em 31/12/2026 ele foi colocado lá e o servidor caiu em 15 minutos: ao olhar para um bloco que
guarda líquido, o ajuste do Thirst Was Taken (`jade.MixinFluidView`) falha em servidor dedicado (`Critical injection
failure`) e para o servidor inteiro. Ele liga sem erro nenhum; só cai quando alguém olha. Por isso o Jade fica na lista
"só cliente", e informação que depende do servidor tem de ser enviada pelo nosso mod. Confira esse tipo de coisa
entrando num servidor de teste, não só no mundo solo.

Colmeia e abelha já funcionam assim: `tier/BeeSight` pergunta ao servidor e `client/BeesOnSight` só desenha a resposta.
O roteiro `abelhas-servidor.txt` entra num servidor de teste e fotografa as duas, mais blocos com líquido.

## Construção grande com parede reta perto de lago

O preenchimento de terreno do próprio jogo (`terrain_adaptation`, nas construções do tipo `jigsaw`) trabalha na caixa
quadrada da construção. Numa construção de 70 blocos à beira de um lago, o resultado é uma parede reta de dezenas de
blocos. As moradas dos guardiões usam um tipo nosso (`guardian/Place.java`): a terra sai da borda redonda em rampa, para
cima ou para baixo, e o lugar é recusado se for lago ou encosta. A forma da borda está em dois lugares que têm de dizer
a mesma coisa: `Place.java` e `looks3d/lugar.py`.

## Guardião parado atrás de uma pedra

No mundo plano de teste a luta ia bem; dentro da própria morada o guardião ficava preso, trocando passo por corrida a cada
instante: cada troca recomeça o arranque, e ele nunca ganhava velocidade nem para se dar conta de que estava preso. Hoje ele
guarda por um tempo que esbarrou e contorna (`around` em `Guardian.java`). Todo chefe novo tem de ser testado **dentro da
construção dele** (`circulo-luta.txt`), e a construção não deve nascer em bioma que planta blocos depois dela (os espinhos
de gelo brotavam no meio da arena).

## Teste de luta em que nada acontece

Três motivos que não são defeito da criatura, todos já encontrados: o mundo do cliente leve nasce no pacífico (use
`cmd difficulty normal` no roteiro); quem ainda não escolheu origem é intocável (`[skip_initial_selection] enabled =
true` em `_cliente/game/config/neoorigins/gameplay.toml`); e o teste de servidor mostra "has no attributes" para as
criaturas de todos os mods, porque a checagem roda antes do registro (as nossas são provadas invocando cada uma).

## Queda de corpo mole (golpe pesado) que não acontece

O corpo mole é do Asterion, e ele só o aceita dentro do próprio labirinto: fora de lá o servidor marca a queda e o
cliente a ignora, sem erro nenhum. `mixin/AsterionFallMixin` abre a exceção só enquanto uma queda pedida pelo servidor
está começando. Ele também solta o corpo de quem está a menos de 12 blocos do fundo do mundo: no mundo plano de teste
(chão em -60) nada acontece, então os roteiros `guardioes-derruba*` constroem um chão alto. Sem o nosso limite
(`Felled.DOWN`, 86 batidas), quem não aperta nada ficaria caído para sempre.

## Equipamento comum sumia ao se gastar

O `ItemStack.hurtAndBreak` tem duas versões no NeoForge: a que recebe `ServerPlayer` só repassa para a que recebe
`LivingEntity`, e ataque, mineração e armadura chamam esta direto. A regra "nada quebra de vez" estava na primeira, e espada
de madeira, pedra, ferro ou ouro sumia no deployer. Ajuste em método com várias versões: confira no código qual delas o
jogo chama, e teste gastando o item até o fim. O que não tem conserto (lixa, supercola) fica na lista
`gasta_ate_o_fim`; sem isso, uma lixa num deployer nunca acabaria.

Confira também se há uma cópia antiga do nosso jar com outro nome em `test-server/mods`: o teste pode carregar a errada.

## Botão do meio do mouse fechava o jogo perto de uma caixa de ferramentas do Create

Mirando em pessoa ou criatura que não tem item correspondente, o `ToolboxHandlerClient.onPickItem` do Create 6.0.10 recebe
`null` e usa mesmo assim. O nosso `ToolboxPickMixin` troca por pilha vazia. Roteiro de teste: `caixa-de-ferramentas.txt`.
Se o Create for atualizado, rode o roteiro sem o ajuste antes de removê-lo.

## Plantação de construção gerada some em parte do terreno

Trigo e outras plantas perguntam quanta luz há antes de aceitar o lugar. Na geração do mundo a luz ainda não foi
calculada, e o encaixe do modelo no terreno faz cada bloco se conferir: o que está longe do centro é arrancado. No
mundo plano, posto por comando, tudo aparece. Saída: `setKnownShape(true)` ao pôr o modelo (ver `guardian/Place.java`),
com os encaixes de cerca e escada já certos no arquivo. Confira sempre a construção no terreno gerado (`HF_TERRENO`).

## Escolher a raça de novo apaga o que a evolução dava ao corpo

Ao escolher de novo a mesma raça, o NeoOrigins (`ActiveOriginService.applyOriginPowers`) devolve só os poderes da raça, não os
dos estágios: a pessoa continua no estágio, sem a vida e a força dele. Visto num arquivo de jogador do servidor depois de
duas mortes seguidas de nova escolha; quem morreu e não escolheu de novo não perdeu nada. Sair e entrar conserta.
`tier/LineageBody.java` confere a cada 2 s e devolve o que faltar.

## Golpe de criatura que não olha a altura

Escolher golpe só pela distância no plano deixa qualquer pessoa em cima de três blocos a salvo. Todo golpe novo de guardião
tem de responder a `Reach.finds`, e o salto a `Blow.air`.

## "Não nasce troll"

Quatro freios somados: o Ice and Fire só deixa a 10 blocos ou mais abaixo da superfície, no escuro; o pack subiu o limite de
distância do começo do mundo de 1000 para 2500 (`dangerousDistanceLimit`, que também segura dragões); nós baixamos o peso de
60 para 6; e a era 1 corta metade dos nascimentos. Agora o peso é o original, 60, em grupos de 1 a 2 (o original ia a 3) e o troll volta a valer a partir de
1000 blocos (`tier/SpawnBalance.java`); dragões continuam a 2500. Roteiro de contagem: `trolls.txt`. O cliente leve usa a config
de fábrica de cada mod, não a do pack: antes de medir, confira a config em `_cliente/game/config`.

## Procurar estrutura rara para o servidor

`findNearestMapStructure` (o `/locate` e a bússola antiga) roda na linha do servidor: para uma morada rara foram perto de dois
minutos com o mundo parado. A Bússola da Forja agora procura fora dela (`guardian/PlaceSearch.java`), anel por anel, e só confere os
candidatos no servidor. Estrutura que não aparece nunca: confira os ids dos biomas na etiqueta. Com `required: false`, um id errado
não dá erro nenhum, só some (foi o caso de `allium_fields` e `amaranth_fields`).

## "Está limpo" medido por cápsula

A foice da Fome de Palha passava nas medições e atravessava palha, chapéu, capa e corvos no jogo: o corpo era medido por 20 cápsulas, com
folga. Agora `looks3d/espantalho_livre.py` e `.js` usam o corpo inteiro em pontos, com o pano se mexendo, e escrevem a correção da
pegada em `espantalho_foice.js`. Mudou um movimento dele, a escultura ou os ossos: gere de novo, meça com `mede`, e só então `assar`.

## Janela do Crash Assistant aparecendo sozinha

É o cliente de teste, não o jogo da pessoa: a janela mostra o limite de memória (3g). Nome de mod com espaço na lista do
`cliente-leve.sh` vira dois filtros, e um filtro curto como "1" carrega o pack quase inteiro.

## Árvore nascendo dentro de uma morada

A mata é plantada depois das construções: todo bloco de grama ou terra a céu aberto dentro da arena pode receber uma árvore. Em
`looks3d/lugar.py`, `square()` cobre a terra da arena com tapete de musgo e pedra musgosa. Terreno plano não mostra isso: confira com
`HF_TERRENO`.

## O jogo cai ao abrir com `duplicate key`

`Map.ofEntries` e `Map.of` não aceitam a mesma chave duas vezes, e isso só aparece ao carregar, não ao compilar. Antes de acrescentar um
chefe em `BossTrial` ou `Wake`, procure o nome dele no arquivo.

## O Obsidilith deixa um pilar onde morre

O que sai da pedra (`guardian/Rift.java`, `wakes`) não pode nascer no mesmo ponto: o pilar de obsidiana cresce dentro dele. Ele aparece
até seis blocos na direção da pessoa mais perto.

## A Forja de Corações depois da vitória

A dimensão `a_forja` tem uma sala só. Ela volta a acender 72000 tiques depois da queda, e só quando não há ninguém lá dentro. Quem sai
volta ao ponto em que entrou; se não houver registro, vai para onde acordaria.

## Ninguém toma dano, nem de chefe nem de outra pessoa

Veja `active_effects` em `world/playerdata` (ou `/data get entity <nome> active_effects`): Resistência de nível 255, sem ícone, com duração
perto de 2147483647. A entrada do Kraken dá 5 s disso a todos em volta, a cada tique, e o objeto é sempre o mesmo (estático). O poder do
clérigo (NeoOrigins, `mod_potion_duration`) dobra a duração mexendo no próprio objeto: em 25 tiques ela bate no teto, para todo mundo. Desde
02/01/2027 cada pessoa recebe uma cópia só dela (`OwnEffectMixin`), e quem ainda carrega a antiga a perde ao entrar (`EndlessWard`). Na
hora, leite ou `/effect clear` resolve. Serve para qualquer efeito guardado em campo estático por outro mod.

## Magia fora da era que saía sem pena nenhuma

A pena era calculada no fim, com a raridade do nível, depois de o nível já ter sido reduzido. Míssil Mágico 10 virava nível 1, que é comum,
e a conta dava zero. Ao julgar uma magia, use o nível escrito no item (`getBaseLevel` de `ModifySpellLevelEvent`), nunca o que chega nos
eventos seguintes.

## Reduzir o dano não segura arma com poder próprio

Cortar o dano da flecha não toca em aura, explosão, campo, invocação nem no que o item faz só de estar na mão (`inventoryTick`). Se alguém
não deve usar uma peça, barre o uso na entrada (`RightClickItem`, prioridade mais alta: o Iron's Spells lança magia nesse mesmo evento) e o
tique do item, em vez de descontar no fim.

## Roteiro que lança magia

Com o botão preso (`hold on` e espera), o roteiro clica de novo a cada quatro tiques, e o segundo clique cancela a magia que estava sendo
conjurada: parece que ela foi barrada. Dê um clique só (`hold on` seguido de `hold off`) e espere a conjuração. Os atalhos do Iron's Spells
só respondem a `holdkey <nome>`, não a `key`. E a mana volta depressa demais para provar gasto se o máximo for alto.
