# Coração Caído

Raça `comamigos_balance:fallen_heart`. Implementação local, sem publicação. Textos e dados saem de `gen_fallen.py`; as
regras ficam em `tier/FallenHeart.java`. Os números existem nos dois lugares e têm de ser mudados juntos.

## Onde a raça está

Oco, Fragmentado, Devorador e Nexus equivalem à base e às três primeiras evoluções das outras raças. Depois vêm seis etapas,
uma por era (III a VIII), até o Coração Primordial: aparecem na tela da linhagem como caminho que ainda dorme, sem regra nenhuma.
Em aberto: as eras mínimas de cada prova (2, 5 e 8) foram mantidas, mas deixam a raça mais lenta que as outras, que não dependem
da era. Os números de cada forma ainda não passaram por lutas de verdade.

## O que muda

O percurso é pessoal e separado da evolução comum das raças, como pede o Sistema de Linhagens. Nenhuma prova conta
abates. O resto segue a estrutura das outras raças: essência numa barra própria (como a hidratação do Ent), fraqueza
permanente, afinidade com uma classe, interditos e textos no painel.

| Forma | Prova para chegar (era mínima) | Corações | Essência | Vazio | Cura recebida |
|---|---|---:|---:|---|---:|
| Oco | início | 7 | 24 | 4 blocos, 4 s | 50% |
| Fragmentado | controle (II): sustentar o Vazio até a última batida com um inimigo dentro, 3 espécies | 8 | 36 | 5 blocos, 6 s | 60% |
| Devorador | defesa (V): ser ferido por quem está preso no Vazio e fechá-lo antes do fim, 3 espécies | 9 | 48 | 6 blocos, 8 s | 70% |
| Nexus | resposta (VIII): ser ferido por grande chefe com o Vazio aberto, fechar antes do fim e revidar em 5 s, 2 chefes | 11 | 60 | 7 blocos, 10 s | 80% |

Fechar antes do fim pede duas batidas e 3 de essência guardada. Agachar e chamar o Vazio fechado mostra o que falta.
A morte esvazia a essência e preserva forma, lembranças e recargas.

## Por quê

O protótipo contava abates em duas das três provas, e o grupo decidiu que mortes não são progresso. Cada prova agora
ensina uma parte do Vazio: segurar, aguentar e responder.

## Balanceamento

Valores calculados, antes de defesas. Dano por alvo numa abertura completa:

| Forma | Custo | Dano no protótipo | Dano agora |
|---|---:|---:|---:|
| Oco | 12 | 2 | 4 |
| Fragmentado | 18 | 3 | 6 |
| Devorador | 24 | 4 | 12 |
| Nexus | 30 | 10 | 15 |

- O dano subiu porque a raça ganhou uma fraqueza que não tinha: a Falsa Cura reduz comida, poção e magia em todas as formas.
- 7, 8, 9 e 11 corações ficam abaixo dos 10, 11, 12 e 13 da maioria das raças.
- Abate comum: 3 de essência por morte. Grande chefe: 12. Antes, depois de um abate, os 3 s seguintes não rendiam nada: vinte
  mortos de um só golpe davam 3. Agora dão 60, até o teto da forma (24, 36, 48 ou 60). O que segura o abuso é o teto e a recarga
  de 90 s do Vazio, que gasta no máximo 30 por abertura; quem matava um inimigo a cada 3 s já juntava 90 nesse tempo.
- Afinidade Deicida (Bruxo): 1 de essência por golpe em grande chefe, uma vez a cada 2 s.
- Interditos: Paladino, acólito, vampiro e lobisomem.
- O Vazio não toca criaturas neutras que não estejam atrás do personagem e não empurra os alvos.
- Recarga do Vazio 90 s; Reconstituição 6 de essência por meio coração; Último Batimento 36 por 2 corações, 180 s.

## O Vazio aberto na tela

O servidor manda `VoidBeat` a cada batida (quem, alcance, presos) para quem está por perto; `client/VoidClient.java` desenha com
as formas de `client/VoidShape.java`: chão que escurece e racha, luz correndo para dentro a cada batida, labaredas negras na borda
do alcance e fios dos presos até o peito. `VoidShape` não usa nada do jogo, então dá para desenhar uma prévia fora dele. Sem
batida por 32 ticks o desenho se fecha sozinho. Roteiro: `heartforge-pack-tools/teste/roteiros/vazio-aberto.txt`.

## Testei

Roteiro `heartforge-pack-tools/teste/roteiros/fallen-heart.txt`, cliente leve, 26/12/2026. Abates e golpes foram
simulados por comando.

- As três provas em sequência, do Oco ao Nexus. A evolução comum no Ápice não mudou a forma nem os corações.
- Zumbi de 20 para 16 no Oco, sem sair do lugar. Porco e enderman intactos.
- Cura de 4 rendeu 2 no Oco. Último Batimento com 4 pontos de vida deu 4 de proteção.
- Reconstituição de 4 para 6 pontos em 6,5 s agachado. Troca de raça removeu os corações da raça.
- A barra de essência aparece acima dos corações e mostrou 3 depois de ganhar 15 e gastar 12.
- 27/12/2026, `vazio-aberto.txt`: dois mortos no mesmo instante deram 6 de essência; mais vinte encheram os 24 do Oco. O Vazio aberto
  no Oco (4 blocos), com e sem shader (Photon): chão, rachaduras, labaredas, fios, degrau de pedra e fechamento. FPS sem limite, no
  cliente leve com shader: 403 sem ele e 400 com ele aberto.

## Não testei

O Vazio aberto nas formas maiores (até 7 blocos), visto por outra pessoa, e no pack completo.

Luta real, chefes do pack, morte e reconexão, grupo sem permissões, a afinidade Deicida, os interditos na tela de
escolha, a posição da barra com armadura e com o pack completo. O visual por forma existe para as quatro
primeiras (`looks3d/fallen.py`), sem teste com o pack completo. As
ressonâncias, passivas e maldições da ficha 0.2 ficaram fora.
