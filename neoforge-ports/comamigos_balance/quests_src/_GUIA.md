# Guia para escrever os capítulos "Guias dos Mods" do Heartforge

Cada arquivo `quests_src/<modulo>.py` vira um capítulo do livro de quests (FTB Quests).
Escreva **só os seus arquivos**. Não edite `gen_quests.py`, `gen_mod_quests.py` nem os módulos de outras pessoas.

## O que o usuário pediu

1. **Imersivo.** O texto deve soar como lore, uma crônica do mundo de Heartforge (RPG medieval/steampunk).
   - Nada de "o jogador", "player", "quest", "mod", "jogo", "clique para completar".
   - O narrador é um cronista, ou a voz de um mestre ferreiro, alquimista ou caçador.
2. **Mostrar TUDO.** Cada capítulo cobre o mod inteiro, para ninguém precisar abrir a wiki: máquinas, blocos-chave, ferramentas, armaduras, armas, rituais, criaturas, bosses, estruturas, dimensões e mecânicas importantes.
   - A referência de cobertura são os livros de grandes modpacks (resumos em `scratchpad/refquests/summary_*.md`).
   - O seu deve ter **cobertura igual ou maior**, com texto **original**: nunca copie frases desses resumos.

## Formato de cada quest

```python
Q('chave_unica', tier, 'Título curto',
  lore=['Frase de lore 1.', 'Frase de lore 2.'],          # cinza itálico, imersivo, 1-3 linhas
  goal=['O que fazer, concreto e claro.', 'Linha extra opcional.'],  # aparece como "Objetivo:"
  tasks=[item('mod:id', 4)],                               # como a quest se completa
  deps=['chave_anterior'],                                 # progressão dentro do capítulo
  tip=['Dica prática opcional (onde achar, atalho).'],      # cinza escuro, opcional
  optional=False)                                          # True para conteúdo paralelo/colecionável
```

**Lore** (1 a 3 linhas): o "porquê" no mundo.
- Exemplo: *"Os anões dizem que o mythril canta quando está perto da superfície. Só os surdos o ignoram."*

**goal**: o "como", em português direto e no imperativo impessoal ("Forje", "Encontre", "Coloque").
- Deve ser completo o bastante para dispensar a wiki: receita resumida, onde achar, que máquina usar, condição especial.
- Pode citar controles quando for indispensável ("agachado, use o item sobre o bloco").

**tip** (opcional): onde encontrar, armadilha comum, sinergia com outro mod do pack.

**Títulos:** curtos e evocativos (até cerca de 30 caracteres).

**Cores** (use pouco): `&6` itens/conceitos-chave, `&c` perigo, `&b` magia, `&a` natureza. A lore já sai em cinza; a cor volta ao normal com `&7`.

## Tasks (todos os ids são validados contra o pack real)

| Task | Uso |
|---|---|
| `item('ns:id', n)` | Preferido: detecta sozinho no inventário. |
| `adv('ns:path')` | Quando o mod tem conquista para aquela ação (virar vampiro, abrir portal...). |
| `kill('ns:entity')` | Bosses e criaturas importantes. |
| `check()` | Só quando nada acima serve (leitura, lore pura). Evite. |

- Para muitos itens equivalentes (16 cores, variantes de madeira), use **um** representativo.
- Quest com várias tasks: todas precisam ser cumpridas.

**Ferramentas de consulta** (rode na pasta `comamigos_balance`):

```
python quest_tools/lookup.py items <namespace> [filtro]   # id | nome em inglês | tier do Heartforge
python quest_tools/lookup.py advs <namespace>             # conquistas: id | título | descrição
python quest_tools/lookup.py entities <namespace>
python quest_tools/lookup.py bosses                       # bosses.json: tier, entidade, coração de troféu
```

## Tiers (o coração do Heartforge)

O servidor tem **8 tiers compartilhados pelo grupo**. Para subir, forja-se e come-se o **Coração do Tier**, com o coração do boss-chave mais um item de cada mod, nas máquinas do Create:
- Mixer no Tier I;
- Mechanical Crafter no Tier II;
- Sequenced Assembly do III em diante.

O `tier` de cada quest é o tier em que aquilo fica **disponível ou relevante**. O capítulo é dividido em blocos por tier, e cada bloco abre sozinho quando o grupo chega lá.

| Tier | O que libera | Boss-chave |
|---|---|---|
| I Andarilho | ferro, cobre/prata, mythril básico, magias comuns | Rei Anão Esqueleto (Dwarf's Tyranny) |
| II Aprendiz | diamante, black steel, Terrible armor, trolls/deathworm, magias incomuns, Mechanical Crafter | Capitã Cornelia (Aquamirae) |
| III Cavaleiro | bone reptile, tide/dragonscale, abyssal, magias raras, Sequenced Assembly | Rei Morto (Iron's Spells) |
| IV Herói | **Nether de verdade** (antes disso o "Ar Escaldante" cozinha quem entra), netherite só pelo Create, Ignitium | Wither |
| V Campeão | dragonbone, dragonsteel, cursium, magias épicas, terrasteel, Gaia I | Dragão adulto (Ice and Fire) |
| VI Lenda | armas de fusão do Cataclysm, Simply Swords únicas, magias lendárias | Scylla (Cataclysm) |
| VII Mito | **abre o End** (Stellarity), Gaia II | Dragão do Fim |
| VIII Divino | equipamento final | Obsidilith (boss final = vitória) |

Regras de tier:
- **Item numa task não pode ter tier maior que a quest.** O validador avisa com `WARN`, e todos os avisos precisam ser corrigidos, movendo a quest para o tier certo.
- Use `lookup.py items` para ver o tier de cada item.
- Bosses: use o tier do `bosses.json`. Pela função `BOSSES('ns')` você recebe uma lista de dicts com `tier`, `entity`, `name`, `heart` (ícone do coração de troféu), `key` e `id`.
- Todo boss deixa um **coração de troféu** (comestível, com buffs/debuffs). Mencione isso.

Outras mecânicas do Heartforge que podem aparecer na lore:
- equipamento acima do tier pode ser usado, mas com penalidade (menos dano/proteção, lentidão, desgaste rápido);
- comer um Coração do Tier deixa uma **maldição**, curada só pelo **Elixir Purificador** (suporte de poções);
- raças das origens (NeoOrigins).

## Estrutura e tamanho

- A lista `QUESTS` deve estar na ordem da progressão: uma dependência sempre vem antes de quem depende dela.
- `deps` usam chaves do mesmo capítulo. **Não** use dependências para outros capítulos.
- Faça ramos: várias quests podem depender da mesma anterior, e o layout monta a árvore sozinho.
- Uma quest sem dependência no mesmo tier se pendura no portão do tier.
- Tamanho-alvo: igual ou maior que o das referências.
  - mod grande (Create, Botania, Iron's Spells, Ice and Fire, Cataclysm): **80 a 150 quests**;
  - mod médio: 40 a 80;
  - mod pequeno: 15 a 40.
- Conteúdo colecionável ou paralelo leva `optional=True`.
- Recompensas: deixe o padrão (XP por tier). Só use `rewards=[give('id', n)]` para coisas pequenas e úteis. Nunca dê equipamento de tier acima.

## CHAPTER

```python
CHAPTER = dict(key='botania', title='&aBotania', icon='botania:lexicon', order=20,
               subtitle='A magia das flores', intro_title='O Lexicon',
               intro=['Página de abertura em lore (3 a 6 linhas).', 'Termine dizendo por onde começar.'])
```

## Validar (obrigatório antes de terminar)

```
python gen_quests.py --check --only <modulo>[,<outro>]
```

- `ERROR` (id inexistente, dependência desconhecida, chave duplicada) e `WARN` (item acima do tier) precisam zerar.
- Se aparecer erro de sintaxe em `gen_quests.py`, outra pessoa pode estar editando o arquivo: espere e rode de novo.

---

# VERSÃO 3: MARCOS CONTEXTUAIS (vale por cima de tudo acima)

O usuário achou as quests "faça um bloco" demais. A partir de agora:

## 1. Cada quest é um MARCO com história e várias tasks

- Um marco é um objetivo do mundo, não um item. Exemplos:
  - **"O Coração de Vapor"** (Create): tanque de fluido, queimador de blaze, motor a vapor e bomba mecânica, tudo para pôr a primeira caldeira para girar.
  - **"O Primeiro Moinho"**: roda d'água, eixos, engrenagens e engrenagem grande.
  - **"Sangue Novo"** (Vampirism): ser mordido, beber o primeiro sangue, fazer garrafas de sangue e o guarda-chuva.
- **3 a 8 tasks por marco**, todas apontando para o mesmo objetivo. Um item isolado só vale quando é um momento grande por si só (um boss, um item lendário).
- **lore**: 2 a 5 frases que contam a história do marco. Diga o que é aquilo no mundo e por que importa. Seja um cronista e narre: *"Os engenheiros de Heartforge descobriram que o vapor de uma caldeira bem alimentada move mais que mil rodas d'água..."*.
- **goal**: os passos em ordem, um por linha, numerados (`'1. Forje...'`, `'2. Coloque...'`), cobrindo cada task do marco com a receita resumida, a máquina e onde achar. Quem lê não deve precisar da wiki.
- **tip**: o que dá errado com frequência, sinergias, atalhos.

## 2. Menos quests, mesma cobertura

- O número total de quests deve cair para algo como **25 a 40% do atual**, mas **todo alvo de task da versão anterior** (itens, conquistas, bosses) tem que continuar existindo como task em algum marco.
  - A versão anterior está em `quests_src_v2/<modulo>.py`. Ela é a sua lista de cobertura.
  - Confira com `python quest_tools/coverage.py <modulo>`: a linha `LOST` precisa dar 0. Alvos realmente redundantes podem sair; explique quais no relatório final.
- Colecionáveis (artefatos, espadas únicas, cosméticos) viram **marcos de coleção opcionais** temáticos, por exemplo "Relíquias do Mar" com 4 a 8 itens. Não faça uma quest por item.
- Bosses continuam sendo marcos próprios, com a lore do boss, como chegar e como vencer. Use o coração de troféu como ícone.

## 3. Subseções: o capítulo de cada mod virou um GRUPO

- `tier=0` vai para o capítulo **Prólogo** do mod: a abertura, como o sistema funciona, escolhas (facção), sem trava de tier.
- `tier=1..8` vai para o capítulo **Tier N** do mod. Cada um abre sozinho quando o grupo chega lá.
- Dê um nome a cada capítulo de tier no `CHAPTER`, com `tiers={1: 'O Primeiro Vapor', 2: 'Latão e Precisão', ...}`. O nome aparece como "Tier I - O Primeiro Vapor".
- Dependências entre tiers do mesmo mod funcionam normalmente (use a chave). A árvore de cada capítulo é montada sozinha.
- Mantenha 5 a 15 marcos por capítulo de tier, o que fica legível na tela.

## 4. Validação

```
python gen_quests.py --check --only <modulo>      (CHECK OK, sem WARN)
python quest_tools/coverage.py <modulo>            (LOST 0)
```
