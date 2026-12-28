# Dracônico · Sangue Vivo

Primeira etapa da linhagem vulcânica. Publicada na 1.0.128; as teclas iniciais vêm na seguinte. Nenhuma mudança nas condições de evolução, nos dados de origem, no voo do Ápice, na força das asas, nos atributos ou no custo do Impulso Alar.

## Como usar

Em Controles, procure **Rugido dracônico** e **Envolver-se em fogo**. O rugido começa em **X** e o fogo em si em **Alt+G** (até a 1.0.128 começavam sem tecla, e ninguém as encontrava). As duas aparecem na aba Poderes da tela da linhagem. Também há comandos individuais. Os avisos de custo e recarga aparecem acima da barra de atalhos.

| Ação | Comando | Custo nas glândulas | Recarga |
|---|---|---:|---:|
| Rugido | `/heartforge rugido` | 15 de 50 | 60 s |
| Envolver-se em fogo | `/heartforge aquecer` (até a mistura acabar) | o Fogo Interior, como o sopro | 2 s quando a mistura acaba |

As duas ações exigem o poder do sopro. Não exigem Ápice. O servidor verifica o fôlego, o estado da inspiração, a ignição e a expulsão das chamas. Não podem ser usadas na água, durante o sono ou em modo espectador. Uma tentativa recusada não gasta combustível. As recargas contam o tempo do mundo em ticks.

### Rugido

Antes não havia uma ação racial para afastar criaturas pelo medo. Agora até oito monstros visíveis num raio de 16 blocos perdem o alvo e tentam fugir por três segundos. O rugido impede adquirir outro alvo nesse intervalo. Não causa dano direto nem paralisa. O trajeto depende da fauna e do terreno. Um caminho já iniciado pode terminar depois do efeito.

O filtro exclui aliados, criaturas com dono reconhecidas por OwnableEntity, montarias, passageiros, criaturas sem IA, criaturas acima de 40 pontos de vida base (sem o aumento por companhia; com a vida total, um grupo de quatro deixava imune quem passasse de 25) e chefes reconhecidos por Signatures.isBoss. Só afeta a classe Monster. O rugido custa combustível mesmo sem alvos. Os efeitos sonoros usam o rugido do dragão e a descarga de fogo do Minecraft. O tom se torna mais grave a cada evolução.

### Envolver-se em fogo (antes, Expiração térmica)

É o mesmo fogo do sopro, voltado contra o próprio dragão. Primeiro se enche o Fogo Interior com **G**; depois, segurando **Alt+G**, a mistura
queima à mesma velocidade do sopro (cheia, dura 3,5 s). Soltar guarda o que sobrou.

- **Na mão:** a cada meio segundo assa três porções de comida crua, ou aquece uma peça do covil. Um Fogo Interior cheio assa 21.
- **Ao redor:** tudo a uns três blocos pega fogo, para qualquer lado que ele olhe: chão, paredes, fogueiras e velas; neve e gelo derretem.
  Dentro de casa de madeira, é incêndio. É o preço de cozinhar assim.
- **Criaturas a três blocos** queimam como no sopro. Aliados, os bichos dele e, sem combate entre pessoas, os outros não se ferem. Ele também não.
- **O sopro para a frente não cozinha nem tempera mais** o que está na mão.
- Antes custava 3 de 50 das glândulas a cada 2 s, sem fogo nenhum em volta; agora custa cerca de 33 de 50 por Fogo Interior cheio.

### Escolha de recursos

O rugido usa o combustível das glândulas; envolver-se em fogo usa o Fogo Interior, que antes saiu delas. Partindo de 50, um rugido deixa 35, o bastante para encher a garganta uma vez (cerca de 33). Depois disso não sobra para a Erupção Instintiva, que pede 30. Esses números ignoram a reposição natural.

## Aparência e som

O brilho do peito e a cauda articulada já existiam. A nova camada acelera o pulso com quatro corações ou menos e o desacelera durante o sono. A inspiração local aumenta o brilho e expande a região do peito sem peitoral. Essa animação segue a tecla local e não representa uma confirmação do servidor. A cauda muda de postura ao agachar e correr.

A até 32 blocos, o cliente identifica a linhagem pela equipe visual já existente. Há vapor ao sair da água, hálito visível no frio, fumaça em nível alto de Brasa, fagulhas ocasionais no nível máximo, respiração no sono ou com pouca vida, batida ao iniciar o planeio e poeira no pouso recente. Não há pacotes de rede adicionais para esses efeitos. Não foi medida a variação de FPS.

## Implementação

- `tier/DragonVoice.java` concentra as duas ações, custos, recargas e controle temporário de alvo.
- `tier/DragonBreath.java` compartilha as reservas existentes e o cozimento.
- `client/LivingEmbers.java`, `client/DraconicClient.java` e `client/DragonBreathClient.java` cuidam de postura, partículas, sons e atalhos.
- `ComamigosBalance.java` registra os comandos e eventos. Traduções em `lang_extra.json`, `pt_br.json` e `en_us.json`.
- [Roteiro do cliente isolado](../heartforge-pack-tools/teste/roteiros/sangue-vivo.txt). O roteiro usa comandos administrativos para montar o cenário. As duas habilidades são subcomandos de uso próprio.

## Validação

- Compilação com Java 21 concluída. SHA-256 do JAR testado `D7EB5AB7E9434C6B00B3CCBC51E0C94D668B70125C879F6C93E49D64E12FDDC3`.
- Servidor local em 26/12/2026, relatório `test-server/reports/20261226-130630.txt`. PASSOU com zero falhas e zero avisos. A checagem pontual do Overworld marcou 20 TPS e 2,869 ms por tick. O teste verifica a inicialização e o carregamento do pacote, não o comportamento em combate.

### Cliente isolado · Dracônico no Ápice

- O inventário começou com quatro carnes cruas. Após aquecer, ficou com uma crua e três assadas. Com a mão vazia, a verificação da fogueira confirmou que ela acendeu.
- O rugido registrou uma criatura. O zumbi passou de 4 para aproximadamente 7 blocos de distância horizontal, calculados pelas posições registradas. Permaneceu com 20 pontos de vida. O golem de controle manteve 100. A segunda tentativa imediata mostrou 60 segundos de recarga na faixa acima dos atalhos.
- Vi o corpo do Dracônico com Photon 1.4 ligado e desligado. As capturas registraram vapor ao sair da água e asas abertas na decolagem. O texto grande no canto das capturas de teste vem dos comandos de preparação do cenário.

## Não testei

- Grupo real, permissões de não operador, pacote completo, chefes, animais de companhia, oito alvos simultâneos, fogo amigo, velas e proteções de terrenos de terceiros.
- Duração exata do medo, persistência da recarga após morte, sincronização entre clientes e desempenho em bases grandes. Não ouvi o áudio durante o roteiro.

## O covil

Um Coração de Brasa por dragão, em qualquer lugar. Sozinho, ele é o Ninho. Cada forma maior é uma escultura que ocupa o chão em volta e
precisa de três coisas: tesouro ao redor, a era certa do mundo e uma peça temperada no fogo do próprio dragão.

| Forma | Ocupa | Era | Tesouro | Peça | Receita | Fogos cheios |
|---|---|---|---|---|---|---|
| I, Ninho | 1 bloco | II | nenhum | Coração de Brasa | 4 obsidianas, 2 blocos de magma, 2 de ouro, 1 de diamante | nenhum |
| II, Toca | 3 x 3, altura 3 | III | 100 pontos, 3 tipos | Garras de Basalto | 2 blocos de osso, 2 de ouro, 1 de diamante, 3 obsidianas | 1 |
| III, Salão | 5 x 5, altura 5 | IV | 400 pontos, 5 tipos | Costelas do Ancião | 4 blocos de osso, 2 de ouro, 1 de diamante, 1 vara de blaze, 1 barra de netherita | 4 |
| IV, Fortaleza | 7 x 7, altura 8 | VI | 1.200 pontos, 7 tipos | Crânio Acorrentado | 1 crânio de esqueleto wither, 2 barras de netherita, 2 blocos de diamante, 2 obsidianas choronas, 2 correntes | 7 |
| V, Trono | 11 x 11, altura 12 | VII | 3.000 pontos, 9 tipos | Coroa do Trono | 1 estrela do Nether, 1 cabeça de dragão, 1 bloco de netherita, 2 blocos de diamante, 2 de ouro, 2 de esmeralda | 12 |

- **Temperar:** a peça sai fria da bancada. Com ela na mão, dentro do covil, o dragão se envolve em fogo (Alt+G): um Fogo Interior cheio aquece 7 pulsos; ela perde 1 a cada 10 s.
  Pede 7, 21, 42 ou 70. Medido no jogo com as Costelas: 7, 13, 19 e pronta no quarto fogo, um a cada 14 s. Os 7 da Fortaleza e os
  12 do Trono (perto de 3 minutos sem parar, com comida à mão) são calculados a partir daí.
- **Espaço:** se algo estiver no caminho, nada é destruído nem gasto: o chão necessário aparece marcado e o que atrapalha, em chamas.
  O tesouro conta até 8 blocos do coração e 4 de altura; no Trono sobram 3 blocos de cada lado para ele.
- **Quebrar:** qualquer parte derruba tudo e devolve o coração, que lembra a forma já paga. Recolocado e tocado, ele se ergue de novo.
- **Tesouro a menos:** a escultura fica, mas o covil vale só o que o tesouro sustenta.
- **Outro dono, outra raça:** a escultura cai e o coração esfria; volta quando o dono volta a ser dragão.
- **Por dentro:** esculturas em `looks3d/covil.py`; `python looks3d/covil.py --export` grava `assets/comamigos_balance/lair/*.bin`, lidos por
  `tier/LairForm` (colisão e luz) e `client/LairClient` (desenho). Cada bloco mostra só a sua parte e entra na malha do terreno, sem custo por
  quadro. Mudar o tamanho de uma forma já publicada deixa peças soltas em mundos onde ela existe.

## Ainda pendente

Projétil de combustão, sopro concentrado, correntes térmicas, escamas temperadas e tudo do quinto estágio em diante (Senhor das Brasas), com as suas memórias e Ritos, ainda não existem. Já entraram na 1.0.128: 24 sons próprios de rugido (três por era do mundo) e as asas em repouso. O rugido não sai enquanto o personagem está montado, porque a mesma tecla faz a montaria descer. A prévia de transformação é separada e não concede poderes. A publicação depende de revisão da mudança de equilíbrio e autorização do grupo.
