# Balanceamento

O Heartforge é uma campanha longa para um grupo pequeno: oito eras, cada uma aberta ao forjar e comer um Coração.
A graça está em **merecer** cada degrau. Toda mudança é julgada por uma pergunta:

> Isso deixa alguém pular uma parte da aventura, ou ficar forte sem ter pagado por isso?

Se a resposta for sim, a mudança precisa de um custo, de um limite, ou não entra.

## Os princípios

1. **Sorte não pode trivializar o jogo.** Nenhum baú, drop ou troca pode entregar cedo algo que resolve uma era
   inteira. Foi por isso que o equipamento de netherita dos chefes comuns virou diamante.
2. **Todo poder tem preço.** Recarga, recurso gasto, risco ou uma fraqueza que acompanha. Poder de graça não existe.
3. **Escala em vez de bloqueio.** Preferimos "funciona pior fora da sua vocação" a "é proibido". Um berserker pode
   lançar magia; só não pode ser tão bom nisso quanto um mago. **Exceção pedida pelo dono (janeiro de 2027):** magia e
   arma de disparo acima da era do grupo não funcionam, nem pior. O porquê e a tabela estão em
   [Magias e armas de disparo acima da era](#magias-e-armas-de-disparo-acima-da-era).
4. **Cada raça e cada classe tem o seu atrativo.** Se uma opção é a única interessante, as outras estão erradas.
   Ao fortalecer uma, compare com todas.
5. **Comodidade não remove desafio.** Facilitar o chato é bem-vindo; facilitar o difícil não. O encantamento de
   demolição não quebra pedra em área justamente porque isso tornaria a mineração trivial.
6. **Recompensa modesta.** Missão nunca dá equipamento da era seguinte. Missão simples do caminho principal dá
   pouco; missão fora do caminho dá mais.
7. **Exceção é estreita.** Quando uma regra atrapalha um caso legítimo, libera-se aquele caso, não a regra. A cesta
   de lanche cabe no alforje; baús e mochilas continuam de fora.
8. **Vale para todos.** Nada de vantagem para um jogador específico. O que um pode, qualquer um na mesma situação
   pode.
9. **O mundo conta a história.** Os textos falam de dentro do mundo, em português. A mecânica aparece como algo que
   acontece ao personagem, não como regra de sistema.

## O que escrever em toda mudança que mexe em poder

Uma tabela de antes e depois, com os números que importam. Exemplo real (salto do dracônico):

| | Antes | Agora |
|---|---|---|
| Empurrão para a frente, no chão | 1,35 | 0,6 |
| Empurrão para cima, no chão | 0,75 | 1,0 |
| Altura no último estágio | ~7 blocos | ~11 blocos |
| Recarga | 20 a 35 s | igual |

E, em uma frase cada:

- **o que paga por isso** (recarga, recurso, fraqueza);
- **o que impede abuso** (não encadeia, não funciona na água, só no chão...);
- **com o que você comparou** (a habilidade equivalente de outra raça, o item equivalente de outra era);
- **o efeito colateral que você procurou** (ex.: saltar mais alto fazia a queda machucar, então o amortecimento
  aumentou junto).

Se o número veio de conta e não de medição em jogo, diga isso.

## Onde ficam os botões

| Assunto | Onde |
|---|---|
| Era em que cada equipamento libera | `gen_tiers.py` (dicionário `AUDIT` vence as regras automáticas) |
| Penalidade de usar equipamento acima da era | `tier/TierLocks.java`, `tier/TierEvents.java` |
| Magias por raridade e era | `tier/IssCompat.java` (`tierFor`); `/heartforge auditspells` lista todas com a era de cada nível |
| Força das criaturas pelo tamanho da companhia | `tier/Company.java` (quem conta como ativo; peso de quem está ausente) e `mixin/DungeonPartySizeMixin.java` |
| Regras dos chefes-chave (alcance, cura ao fugir, pressa, alimento, fúria) | `tier/BossTrial.java`, tabela `RULES` |
| Arcos: dano por era, saque e receitas | `gen_arcos.py`; a tabela para o grupo sai em `docs/ARCOS.md` |
| Quebra de blocos em área (Demolição e manopla) | `tier/AreaBreak.java` |
| Quantidade e força de monstros | `tier/SpawnBalance.java` e `config/comamigos_balance-common.toml`, seção `[spawns]` |
| Poderes das raças | `gen_balance.py`, `gen_races.py`; mecânicas em `tier/Signatures.java` e nas classes de cada raça |
| Corações tomados do Coração Caído (dom, maldição, acordes) | textos, naturezas e acordes em `gen_taken.py`; números em `tier/TakenGifts.java` (os dois têm de combinar); medidas em `docs/CORACOES-TOMADOS.md` |
| Afinidade raça + classe | `tier/RaceRules.java` e `gen_affinities.py` (os dois têm de combinar) |
| Talentos | `gen_skills.py`, `tier/TalentAffinity.java` |
| Distância e raridade de estruturas | `rebalance_spacing.py` e a configuração do mod |
| Recompensas de missão e sacolas | `gen_quests.py`, `gen_bags.py` |

## Magias e armas de disparo acima da era

Penalidade não segura o que não depende de dano direto. Espadas que seguem por dez minutos valiam a náusea; na
era I, com o dano da flecha zerado, um tiro do Vaultpiercer (era VI) ainda tirava 34 de vida, contra 7 do arco comum. Por isso quem não é apto **não lança e não dispara**.

| | Antes | Agora |
|---|---|---|
| Magia acima da era | saía com nível menor, dano de 80% a 10%, mana x1,3 a x3 e náusea | não sai; não gasta mana, pergaminho nem recarga |
| Magia comum em nível alto (ex.: Míssil Mágico 10 na era I) | caía para o nível 1 e era julgada por ele: **sem pena nenhuma** | não sai (nível 10 é lendário: era VI) |
| Invocar Espadas 1 na era I | três espadas por 10 minutos, com náusea | não sai |
| Invocação ou recarga aberta sem direito | durava até o fim | se desfaz em até um segundo |
| Peça adormecida com magia | lançava | não empresta a magia |
| Cajado adormecido na mão | dava poder mágico, mana e recarga | não dá nada |
| Arma de disparo acima da era | -25% de dano por era só na flecha; explosão, raio, sopro e dano mágico passavam inteiros (Cyroheart 30, Gravewire 28, Sopro do Dragão 28 num tiro) | não puxa, não carrega, não dispara, em nenhuma das mãos, nem besta já carregada |
| Efeito de carregar o arco (vida do Vigor Verdejante, luz do Portador da Tocha) | valia | não vale |

Quem é apto não perde nada. A era é a do nível **escrito** no livro ou pergaminho: anel de afinidade soma nível e não
tira a magia de quem já podia. A magia de nascença de uma peça única (Misery, Hellrazor, Florete de Ametista...)
responde junto com a peça, no nível que a era aguenta (75%, 55%, 40%, 25% ou 10% do nível, de uma a cinco eras de
distância). Poderes de linhagem não passam por esta regra quando não custam mana; os que custam são todos de magia
comum (era I). Tridente adormecido ainda bate de perto, como arma pesada.

### Magias: nível mais alto que cada era lança

Raridade: comum I, incomum II, rara III, épica V, lendária VI. Lido do jogo com `/heartforge auditspells` (111 magias;
só o Iron's Spells registra magia neste pack). Traço: a magia ainda não responde.

| Nível mais alto na era: I | II | III e IV | V | VI | Magias |
|---|---|---|---|---|---|
| 3 | 5 | 7 | 9 | 10 | Bênção da Vida, Cone de Frio, Círculo de Cura, Eletrocutar, Escudo, Esfera de Raio, Espinhos de Gelo, Estalactite de Gelo, Estalinho, Flecha Venenosa, Fogo-Fátuo, Fortificar, Golpe Voltaico, Golpe de Presas, Investida Flamejante, Míssil Mágico, Raio Sifão, Seta Guiada, Seta de Fogo, Sopro Venenoso, Sopro de Dragão, Sopro de Fogo, Tempestade de Chamas |
| 2 | 4 | 6 | 7 | 8 | Onda de Choque, Onda de Gelo, Orbe Ácido, Pele de Carvalho, Proteção de Presas |
| 1 | 3 | 4 | 5 | 6 | Onda de Calor |
| 1 | 2 | 3 | 4 | 5 | Arremessar, Corte Sombrio, Golpe Divino, Golpe Flamejante, Gula, Invocar Cavalo, Muralha de Fogo, Nuvem de Regeneração (desligada), Raio de Gelo |
| - | 3 | 6 | 8 | 10 | Agulhas de Sangue, Arremessar Creeper, Chamuscar, Chuva de Estrelas, Corrente de Raios, Crânio de Wither, Devorar, Enraizar, Enxame de Vaga-lumes, Lança Relâmpago, Raio de Sol, Rajada, Salpico Venenoso, Terremoto |
| - | 2 | 5 | 6 | 8 | Bomba de Magma, Curar, Tumba de Gelo |
| - | 2 | 3 | 5 | 6 | Creeper em Cadeia, Reanimar os Mortos, Saraivada de Flechas |
| - | 1 | 3 | 4 | 5 | Bola de Neve, Martelo Espectral, Passo de Sangue, Pisada, Teletransporte |
| - | 1 | 1 | 2 | 3 | Portal |
| - | 1 | 1 | 1 | 1 | Retorno |
| - | - | 4 | 7 | 10 | Acupuntura, Ascensão, Flecha Mágica, Flecha de Fogo, Invocar Urso Polar |
| - | - | 3 | 6 | 8 | Arcane Shackle, Aspecto da Aranha, Blizzard, Passo de Gelo, Praga, Tempestade de Raios |
| - | - | 2 | 4 | 6 | Bloco de Gelo, Invisibilidade |
| - | - | 2 | 3 | 5 | Barragem Flamejante, Bola de Fogo, Golpes Ecoantes, Invocar Espadas, Invocar Vex, Parada Cardíaca, Sacrifício, Talho de Sangue |
| - | - | 1 | 2 | 3 | Carga, Scapegoat, Toque de Escavação |
| - | - | 1 | 1 | 1 | Contrafeitiço, Cura Maior, Invocar Baú do Ender |
| - | - | - | 6 | 10 | Relâmpago |
| - | - | - | 4 | 8 | Redemoinho de Presas |
| - | - | - | 3 | 5 | Evasão, Geladura, Gravity Fissure |
| - | - | - | 2 | 4 | Lento, Pressa |
| - | - | - | 1 | 1 | Purificar |
| - | - | - | - | 6 | Buraco Negro |
| - | - | - | - | 5 | Asas de Anjo, Explosão Ancestral, Invocar o Inferno, Telecinese |
| - | - | - | - | 4 | Tentáculos de Sculk |
| - | - | - | - | 3 | Manto Abissal, Onda Sônica, Visão Planar |
| - | - | - | - | 1 | Dimensão de Bolso, Wololo |

### Armas de disparo por era

Os arcos do Too Many Bows, do Simply Bows e o comum estão em [ARCOS.md](ARCOS.md). As outras (a era vem de `gen_tiers.py`):

| Era | Armas |
|---|---|
| I | besta comum, besta básica do Vampirism, estilingue, canhão de batata, bacamarte |
| II | zarabatana, pistola de pregos, besta dupla básica do Vampirism, Arco de Madeira-Viva, forcado |
| III | tridente, tridentes da tempestade e da maré, besta automática, bestas técnicas e aprimoradas do Vampirism, pistola de abóbora, arcos de netúnio e de cristal |
| IV | arma de mana |
| V | arco de osso de dragão, arco amaldiçoado |
| VI | canhão e tridente do kraken |

## Depois de adicionar um mod com equipamento

Rode no servidor de teste o comando de auditoria (`/heartforge auditgear`, só para operador). Ele lista todo
equipamento e a era em que caiu. Item forte de mod novo cai, por padrão, na era I, e é aí que mora o perigo.
Classifique cada um em `gen_tiers.py` antes de publicar.

## Guardiões (O Último da Vigília, O Sino dos Afogados, O Inverno Cativo, A Fome de Palha, O Rei da Última Gota)

No código e nas notas abaixo eles seguem com os apelidos de trabalho, nessa ordem: Cavaleiro, Sineiro, Coroado, Guarda da Seara (espantalho) e Rei.

A força acompanha a era do mundo no momento em que o guardião acorda. Valores em `guardian/Guardian.java`.

| Era | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Vida | 480 | 660 | 880 | 1150 | 1450 | 1800 | 2200 | 2640 |
| Golpe (x a parte de cada golpe, de 0,6 a 1,5) | 15 | 18 | 21 | 25 | 30 | 36 | 42 | 50 |
| Antes da segunda fase: vida | 220 | 300 | 400 | 520 | 660 | 820 | 1000 | 1200 |
| Antes da segunda fase: golpe | 10 | 12 | 14 | 17 | 20 | 24 | 28 | 33 |

- Por cima vem o reforço da companhia, que já existia para toda criatura: +20% de vida e +10% de golpe por companheiro
  presente (ausente pesa 75% e 50% disso). Na era 1, numa companhia de cinco, quem vai sozinho enfrenta 768 de vida e golpe
  18 (conta); os cinco juntos, 864 e 21 (medido). Para experimentar sozinho a força de uma companhia:
  `/heartforge companhia 5` (só quem administra; vale para o que nascer depois; 0 volta à conta real).
- Ele é para a companhia. Na era 1, de armadura de ferro, dois golpes cheios derrubam. Sozinho só quem aprende os avisos.
- **Segunda fase**, na metade da vida: ele se transforma (enquanto isso nada o fere) e ganha três golpes, anda 12% mais
  rápido e descansa menos. Cavaleiro: Salto do Farol (cai onde você vai estar, anel de fogo), Foice de Brasa (leque de
  brasa que corre pelo chão), Três Luas (o terceiro golpe espera). Sineiro: Carrilhão (três ondas fora de ritmo), Arrasto
  (o badalo puxa até o punho), Os que ficaram (a água borbulha sob cada um 0,8 s antes de subir).
- **Golpes pesados**: quem é pego em cheio cai de corpo mole (a mesma queda que o Minotauro do Asterion dá). Cavaleiro:
  o golpe de cima, o coice, a investida, o Salto do Farol e o fim das Três Luas. Sineiro: o martelo, o sino nas costas e
  o punho do fim do Arrasto. Todos os outros só ferem e empurram. O dano não mudou. O preço é o tempo no chão: 4,3 s no
  máximo, menos para quem se debate. Em troca: quem está caído recebe metade do dano e não é arremessado, ele prefere
  quem está de pé (peso 0,25), ninguém cai de novo antes de 4 s de pé, a queda em si não fere, e o escudo erguido
  segura a queda. Sem o Asterion, o golpe só empurra, como antes.
- **O que ele percebe**: quem come ou bebe (interrompe o descanso e prefere o que chega longe); quem se esconde atrás do escudo
  (prefere o que quebra escudo); quem atira de longe (salta, investe ou manda fogo); quem está quase caído; o golpe que
  já funcionou com aquela pessoa. Nunca a vida real de ninguém: só o que ele sentiu e viu. Mira onde a pessoa vai estar e emenda até 3 golpes (4 na segunda fase).
- **Quem ele escolhe** (`guardian/Focus.java`; vale para os cinco, só quando há mais de uma pessoa a até 21 blocos). Primeiro a
  pessoa, depois o golpe. Pesa: a parte do dano recente que vem dela (0,7 a 2,8 vezes; esquece metade em 6 s); quanto ele
  acredita já ter tirado dela (até 2,6 vezes; esquece metade em 35 s, e bem mais depressa se a vê comer ou beber); comer ou
  beber agora (1,6); estar caída (0,25); estar no alto ou atrás de algo (0,6); golpes seguidos que não a feriram (até 0,58);
  a distância além do braço dele. Do terceiro golpe seguido na mesma pessoa em diante o interesse cai. Se quem importa está
  nas costas, ele gira (até 0,7 s) ou começa um golpe de aviso longo girando: o aviso continua inteiro. Antes: só a distância,
  com pouco peso para quem feria, e na hora do golpe escolhia ao acaso entre quem já estava na frente. Conta com cinco em
  volta (400 lutas no papel): todos iguais, 19 a 20% dos golpes em cada um; um parado na frente e outro batendo por trás, 4%
  e 69%; quem nunca se fere, 13%; quem leva o dobro do dano, 32%, e 22% se ele se cura. Visto no cliente
  leve com quatro companheiros de mentira: um parado e outro batendo mais, 7 de 9 golpes do Cavaleiro e 5 de 6 do Coroado foram em
  quem batia. Sozinho, nada muda.
- **Raiva** (0 a 1, `Guardian.anger`): sobe com a vida que perde (40% da vida = raiva cheia), com cada golpe que acerta (+0,03)
  e com o tempo de perto; desce devagar longe e sem alvo; na segunda fase nunca abaixo de 0,35. É só a distância da morada
  até onde ele persegue: 44 blocos calmo, 84 furioso (antes: 44 sempre). Quem está ao alcance dos golpes de perto nunca é
  largado. Quem ele não alcança é largado depois de 8 a 20 s (antes: 8).
- **Quem sobe em blocos**: cada golpe só é escolhido se chega àquela altura (medido no movimento, `Reach.java`). O salto
  sobe até 8 blocos e, contra quem subiu, vale já na primeira fase e volta 60% mais cedo. Sem golpe possível, ele toma
  distância ou um lugar mais alto e salta; folhas naturais não seguram o salto (obedece à regra de estragar blocos). Cavaleiro:
  golpe novo, Arranca (lâmina 1,0, haste 0,7), só contra quem está acima: alcança até 9 blocos e puxa para baixo. O
  Sineiro faz a água subir sob quem subiu já na primeira fase; o Rei toma a distância do machado. Visto no cliente leve, 20 s em
  cada altura: Cavaleiro a 3, 4, 5, 6 e 7 blocos, 3 a 6 golpes, quase todos certeiros; Coroado e Guarda a 3 e 6, 4 a 6; Sineiro a
  3, 5 e 7, 1 a 3; Rei a 3, 5 golpes, e a 6 e 8, 2 golpes (o menos perigoso para quem sobe).
- **Chamar de novo (a Vigília)**: cada guardião deixa o coração quando cai. Ou se come (dom e preço), ou vira chamado. A Candeia
  custa o coração, 4 blocos de osso, 2 blocos de ouro, 1 lanterna das almas e 1 corrente, já sai com uma carga (500 de sangue) e
  nunca se gasta. O sangue guarda de quem é (componente `oleo_de`), e é esse guardião que se levanta; sangues diferentes não se
  misturam. Um coração esmagado na prensa do Create dá 1000 de sangue, **duas cargas**. Conta: cada volta gasta meio coração e
  devolve um, sobra meio; antes gastava dois e devolvia um. O freio passa a ser a espera: 5 dias do mundo (1 h 40) por candeia
  depois de uma vigília cumprida, 10 minutos depois de uma que falhou (a carga fica). Mais candeias encurtam a espera, e cada
  uma custa um coração. Durante a vigília a Candeia está no chão, no meio das chamas; no fim volta para a mão de quem a
  acendeu, ou espera no chão sem sumir. Só à noite, sob o céu, em chão plano, a mais de 64 blocos de camas e do ponto
  inicial, e de 128 de outro guardião. O sangue anda em cano, em balde (1000) ou em frasco (500, uma carga): garrafa de vidro na bacia, no tanque ou no bico do Create; não se derrama no mundo.
- **Os cinco são obrigatórios, um por era**: cada coração de era pede um frasco do sangue de um deles (meio coração, 500).

  | Coração | III | IV | V | VI | VII |
  |---|---|---|---|---|---|
  | Sangue de | Cavaleiro | Sineiro | Coroado | Fome de Palha | Rei |
  | Vida dele nessa luta (uma pessoa) | 660 | 880 | 1150 | 1450 | 1800 |

  No III ele substitui a presa de troll; nos outros é uma peça a mais, nada saiu. Uma vitória basta para o grupo (a era é do mundo), e o
  segundo frasco do mesmo coração é uma carga de Candeia. O VIII pede o do Peso do Céu (vida 2200); só o II não pede nenhum. O vidro vazio volta. A Bússola da Forja acha as cinco
  moradas: bloco de ouro, sino, bloco de neve, fardo de feno, elmo de ouro. Distância medida pela bússola, terreno do pack:
  torre 602 a 5342 (19 pontos, metade abaixo de 2250), capela 1182 a 3768 (3 pontos), círculo 901 a 6325, seara 647 a 4050, poço 2730 a 5013
  (estes de 3 a 4 pontos cada: é ordem de grandeza, não média).
- **Ovos geradores** dos oito; dos seis que dão sangue, uma Candeia, um frasco e um balde de cada um: só no criativo.
- **Cavaleiro, primeira fase mais dura**: ficar na frente batendo e recuar um passo não custava nada. Duas causas: golpe
  só com aviso longo e uma zona morta (a ceifada era escolhida a partir de 1,4 bloco e só acertava a partir de 3,5).
  Entraram golpes de aviso curto (0,32 a 0,44 s): mordida (0,5 do golpe), patada de quem cola no peito (0,8), ombrada de
  quem cola à direita (0,75), estocada que vai atrás de quem recua (0,8) e Os Dois Juntos (mordida 0,45 e lâmina 0,9). Na
  escudada o cavalo inteiro salta para cima de quem está à esquerda. O cabo da lança fere de perto (0,6). Nenhum dos novos
  derruba. Descanso: de 1,2 a 1,95 s para 1,0 a 1,65 s.
- **Ele interrompe o descanso** de quem o aproveita demais: depois de 2 ou 3 acertos seguidos, ou ao ver quem bateu dar as
  costas, responde com um golpe curto. No máximo duas vezes seguidas; depois vem sempre um descanso inteiro.
- **O mesmo golpe não cai sempre no mesmo instante**: em 38% das vezes ele segura a arma no alto por 0,2 a 0,5 s a mais, em
  17% solta 0,1 s antes (Cavaleiro; na segunda fase, metade disso).
- Medido no cliente de teste, era 1, 40 s da mesma luta parada, em golpes cheios recebidos: colado batendo, 1,4 antes e 13,0
  agora; batendo e recuando, 7,2 e 8,7. Uma rodada de cada, sem ninguém desviando: serve para comparar, não é a luta real.
- **Cavaleiro, o cavalo cai antes**: o golpe mirado no cavalo (ou a flecha que entra nele) tira da vida do Cavaleiro como
  antes e também de uma reserva só do cavalo, de 30% da vida total (era 1: 144 de 480). Não há vida a mais nem a menos:
  a luta inteira custa o mesmo, só muda em que corpo ele a termina. Zerada a reserva, o cavalo desaba (5 s, em que nada
  o fere; até 02/01/2027 havia 1,9 s de dano 1,3x nessa cena) e ele luta a pé até o fim.
  A pé: mais baixo e estreito (1,4 x 3,7 blocos; montado 2,3 x 3,9), vira mais rápido (9 graus por instante no golpe,
  contra 6,5), corre a 7,6 blocos/s, para a 2,4 blocos. Golpes (parte do dano dele): Talho 1,0; Talho e revés 0,9 + 0,9;
  Pontada 0,8; Escudo 0,75; Salto da Lua 1,4 (pesado); Roda do Chão 1,1 em volta (pesado); cabo da arma 0,6. Depois da
  metade: Foice de Brasa, Queda do Farol 1,5 (pesado) e uma sequência de quatro golpes, o último pesado.
  Sem mirar, quem fica de frente e olha para o Cavaleiro acerta o Cavaleiro, mesmo com o pescoço do cavalo no caminho.
  Se ele volta para a morada e se recupera, o cavalo volta com ele.
- **Fúria** (todos os guardiões, segunda fase): da metade da vida até o fim, sem degrau. No fim: descanso de 0,45 a 0,7 s
  (era 0,9 a 1,45), emenda até 6 golpes (era 4) com 84% de chance (era 62%), cada golpe volta 40% mais cedo, recompõe-se
  até 1,6 s antes entre golpes emendados, anda 14% mais rápido. O dano de cada golpe não muda, todo aviso continua do mesmo
  tamanho e sobra sempre ao menos 1,1 s depois do último golpe da sequência. Medido em 25 s, a 45%, 20% e 5% da vida:
  Cavaleiro 6, 9 e 9 golpes; Sineiro 4, 6 e 7; Coroado 5, 9 e 9.
- **Sineiro, mais perigoso** (mesma vida e mesmo golpe da tabela). Era o único sem golpe de aviso curto, e por isso também nunca
  interrompia o descanso; andava a 1,4 bloco/s e todo golpe caía sempre no mesmo instante. Entraram: Mão aberta (parte 0,6,
  aviso 0,36 s), Pisão (0,5 em volta, até 3,8 blocos, aviso 0,42 s), Ombrada, que vai atrás de quem recua (0,8, aviso 0,40 s) e
  Queda do Sino (1,5, pesado, aviso 1,75 s): salta de 5,5 a 15,5 blocos, também contra quem subiu, e cai de costas. Preço: uns 3 s
  caído, com o sino cobrindo o lado de onde a pessoa veio e a frente dele aberta do outro. Segunda fase: Ressaca (0,6 + 0,6 + 1,0 e
  uma onda), e a Queda do Sino também solta uma onda (0,7). Corre a 3,4 blocos/s quando a pessoa está a mais de 6. Gira 3,2
  graus por instante andando e 5,6 no golpe (antes 2,4 e 4,5); segura ou apressa martelo, arrasto, giro, punho e sentada;
  recompõe-se até 0,3 s antes. O arrasto só é escolhido até 6,7 blocos (era 8,6, onde não chegava).
  Medido no cliente leve, primeira fase, 25 s de cada, antes e agora, em golpes cheios recebidos: parado batendo 5,1 e 7,8;
  andando em volta 4,7 e 4,8; batendo e recuando 4,4 e 6,0; a 11 blocos 1,8 e 4,8. Total: 21 e 32 golpes, 18 e 30 acertos.
  Uma rodada de cada, sem ninguém desviando: serve para comparar, não é a luta real.
- **Inverno Cativo** (mesma vida e mesmo golpe da tabela). Nove blocos de ponta a ponta: a cabeça e a garupa também
  recebem golpe. Parte do dano de cada golpe: dentada 0,7; mordida para cada lado 0,8; cabeçada que salta atrás de quem recua 0,85;
  bocada 1,1 (fecha e sacode); galhada que ara o chão 1,4 (pesado); cauda 0,9 (todo o lado de trás); inverno (pancada 1,0 e uma fila de gelo
  que nasce do chão, 0,8); investida 1,35 (pesado); nevasca (onda 0,9, passa por baixo de quem pula, e dois anéis de gelo).
  Segunda fase: bote 1,4 (pesado), fúria de três golpes (duas mordidas de 0,9 e a galhada de 1,5, pesada) e sopro (0,35 por vez, no máximo
  a cada meio segundo, varrendo de um lado ao outro; atrás de uma pedra não há vento).
  As mordidas tomaram o lugar das patadas com o mesmo dano e os mesmos avisos (0,38 e 1,0 s); contra quem está colado no peito ele
  salta até 2,4 blocos para trás antes de morder. A mordida curta agora existe para os dois lados (a patada, só à esquerda).
  Frio: cada golpe dele gela quem acerta (o mesmo congelar da neve fofa: lentidão, e meio coração a cada 2 s quando cheio).
  Passa com o tempo ou perto do fogo, e roupa de couro protege, como sempre. Alcance medido sem zona morta de 1 a 5,5 blocos.
  Prêmio igual ao dos outros, com gelo compacto no lugar do ferro e um chifre ou um sino.
  Quando ele cai, a neve do Círculo derrete e o chão floresce (só no Círculo, uma vez).
- **Fome de Palha, a Guarda da Seara** (mesma vida e mesmo golpe da tabela). Mantém todos no comprimento da foice, e onde ele não está, sai do
  chão. Parte do dano: foices da mão 0,7; estaca 0,75 (quem cola nele); cabo 0,7; ceifada 1,05; ceifa e revés 0,9 e 1,0;
  debulha 1,45 (pesado, e a foice puxa quem ficou por perto); roda 1,25 (pesado); lança 0,7 a 0,9, na ida e na volta; cinco
  corvos 0,4 cada (cegam por instantes); some na terra e brota ao lado de alguém, 1,3 (pesado), com o chão mexendo antes.
  Segunda fase: o trigo das costas pega fogo e os golpes largos queimam; redemoinho 1,1, salto da estaca 1,5 e fúria de
  quatro golpes. Os corvos fogem do fogo: nessa fase não há mais corvos. Quando ele cai, o trigo da Seara amadurece: cerca
  de 1.700 pés, uma vez só. É comida que qualquer horta daria, não é item de era seguinte.
- **Rei da Última Gota** (mesma vida e mesmo golpe). Carregado por nove: lento e de alcance enorme. Mão 0,75;
  estocada 0,85; ceifada 1,05; ceifada e recurso 0,9 e 1,05; espada de cima 1,5 (pesado); o andor que bate no chão 1,5 (pesado, e a
  onda passa por baixo de quem pula); volta do cortejo 1,25 (pesado); investida 1,35 (pesado); jarros 0,75; Sede: puxa todos,
  dá lentidão e fome. Enquanto é carregado ele não morre: o andor precisa cair primeiro. Segunda fase: sem pernas, rastejando, mais rápido:
  garra 0,75, dois cortes 0,85 e 0,95, martelo 1,5, bote 1,4, Sorve (puxa 2 s e estoura, 1,3 a 2,2, só perto dele) e fúria de cinco golpes.
  Quando ele cai, um palmo de água volta ao poço.
- Os dois pagam como os outros: 4 a 8 esmeraldas, uma maçã dourada, um livro (15 a 25), fardos de feno ou 3 a 6 barras de ouro, e uma lembrança.
- **Os três últimos** (`guardian/Last.java`; mesma tabela de vida e golpe, na era em que acordam). Cada um tem uma ideia só, e tudo sai dela.

  | | Peso do Céu | O Que Dormia na Pedra | A Forja de Corações |
  |---|---|---|---|
  | Era | VII | VIII | VIII |
  | Vida, uma pessoa | 2200 | 2508 (0,95x) | 3300 (1,25x) |
  | Golpe | 42 | 50 | 50 |
  | Fases | 2 (muda a 50%) | 2 (50%) | 3 (66% e 33%) |
  | Onde | matas claras | onde o Obsidilith cai | dimensão própria, pela rachadura |

  Antes, a campanha acabava no Obsidilith, e a era VII não tinha guardião. Agora a vitória é da Forja; o Obsidilith no Tier VIII só abre a pedra.
  Nenhum golpe tira mais de 8% da vida além do ponto em que a fase muda: as fases não são puladas.
  - **Peso do Céu**: a estrela puxa quem está a até 15 blocos; flecha atirada perto dela cai dentro e volta. Chute 0,45; tapa 0,95; pisão 1,4
    (pesado); estrela no chão 1,7 (pesado); empurra a estrela rolando 1,5 (pesado). "Peso" levanta todos e solta. Na segunda fase ele larga a estrela:
    duas mãos livres, a estrela voa aonde ele aponta (cometa 1,8), chuva de pedras e poço que suga.
  - **O Que Dormia na Pedra**: quem está sob o olhar anda devagar; o olhar queima e é lento, pedra grossa o segura. Bloco posto perto dela na luta é
    arrancado e atirado em quem o pôs; pérola do Ender cai na frente dela; a jaula prende uma pessoa e os outros a quebram. Segunda fase: a boca engole
    quem foge, e o horizonte varre tudo em volta (atrás de parede, ou das lajes dela caídas no chão, não pega).
  - **A Forja**: o chão pula com o coração dela. Aprende o tipo de dano que mais a fere e passa a receber só 60% dele até mudarem (lâmina, peso, flecha,
    feitiço, fogo; aviso na tela). Prende com corrente quem está mais longe (os outros batem na corrente para soltar); atira um coração que pode ser devolvido com um golpe. Segunda fase: tira do fogo as armas dos outros
    guardiões. Terceira: luta com o coração na mão; o crescendo só para se a companhia tirar 5% da vida dela a tempo.
  - **Alcance** (medido no movimento): os golpes de perto acertam de 1 a 8 blocos. Os de braço longo não pegavam quem colava no corpo (olho até 3,5
    blocos, Forja até 4,5): agora eles recuam enquanto erguem a mão.
  - **Não trava ninguém**: a rachadura nunca se fecha; quem morre lá volta por ela. Na dimensão da Forja não se constrói, não se quebra e nada explode; quem cai volta
    à porta. Três dias do mundo depois de vencida, sem ninguém lá dentro, ela acende de novo para quem não estava. Todo Obsidilith vencido no Tier VIII abre a pedra outra vez.
  - **O que pagam**: Peso 6 a 12 esmeraldas, 1 a 2 maçãs douradas, um livro (20 a 30), 2 a 4 blocos de ferro e obsidiana ou ametista; Pedra 8 a 14 esmeraldas, maçãs, um livro
    (25 a 30), obsidiana chorosa e pérolas; Forja 14 a 24 esmeraldas, uma maçã dourada encantada, dois livros (30), 2 a 4 fragmentos de netherite e 6 a 10 diamantes. Nada de era
    seguinte: depois da VIII não há outra.
  - **Corações tomados**: Peso (queda agachada vira pancada de 3 corações, a cada 30 s; preço: salto menor, queda comum +30%), Pedra (devolve um projétil a cada 8 s;
    preço: 4 s quase cego e lento), Forja (até +18% de dano batendo sem parar, dentro do teto de 20%; preço: 6 s com -15% ao perder o ritmo). O sangue do Peso alimenta a Candeia; os outros dois não dão sangue.
- **A janela de quem luta**: depois da sequência ele respira de 1,2 a 2 s (0,9 a 1,5 s na segunda fase). Toda onda e toda
  brasa passa por baixo de quem pula. Cada pessoa que cai devolve 8% da vida dele: mandar gente morrendo não o vence.
- **Não desiste**: a regra que faz sumir a criatura que mata a mesma pessoa duas vezes em 4 minutos não vale para eles.
  Perder e voltar faz parte da luta; quem tira o guardião de cima de alguém é a distância (44 a 84 blocos da morada, conforme a raiva).
- Comparado com: Yeti 250 de vida e 18 de golpe, Helvar 280 e 13, Verme de Areia 200 e 10, Kraken 500 e 10, Wither 300.
- O que paga: 4 a 8 esmeraldas, uma maçã dourada, um livro encantado (força de mesa, 15 a 25), um punhado de ferro ou
  cobre. Nada da era seguinte.
- O que impede abuso: cada guardião morre uma vez e a morada fica vazia; além de 44 a 84 blocos, conforme a raiva, ele volta para casa e se
  cura; quem ataca de onde ele não alcança não é perseguido para sempre.
- Como se vence: todo golpe é avisado pelo corpo antes de sair. Tirar 20% da vida dele quebra a guarda, e por um tempo
  ele recebe 1,3 vez o dano. No Sineiro, o sino nas costas segura quase tudo (um quarto do dano): é preciso ir de frente.
- Por quanto tempo a guarda fica quebrada: um quarto menos do que nasceu (`Motion.DOWN = 0.75`), igual para todos. O tombo e o
  levantar seguem no mesmo passo; só o tempo caído encurta. A vida a tirar para quebrar (20%) e o dano a mais (1,3 vez) não mudaram.

  | Guardião | Guarda aberta, antes | Agora |
  |---|---|---|
  | Cavaleiro montado / a pé | 3,45 s / 2,80 s | 2,59 s / 2,10 s |
  | Sineiro | 3,85 s | 2,89 s |
  | Coroado | 3,95 s | 2,96 s |
  | Guarda da Seara | 3,75 s | 2,81 s |
  | Rei, primeira / segunda metade | 3,75 s / 3,15 s | 2,81 s / 2,36 s |
  | Peso do Céu, com a esfera / solto | 3,80 s / 3,15 s | 2,85 s / 2,36 s |
  | O que dormia na pedra, primeira / segunda metade | 3,60 s / 3,10 s | 2,70 s / 2,33 s |
  | Forja de Corações, armada / nua | 3,50 s / 3,10 s | 2,63 s / 2,33 s |
