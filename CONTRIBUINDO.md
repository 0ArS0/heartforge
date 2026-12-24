# Como uma mudança chega ao pack

O Heartforge se atualiza sozinho: cada jogador recebe a versão nova ao abrir o jogo. Isso significa que **um erro
publicado quebra o jogo de todo mundo na próxima abertura**. As regras abaixo existem por causa disso.

## Os dois ramos

| Ramo | O que é | Quem mexe |
|---|---|---|
| `oficina` | código, geradores, ferramentas e documentos (este conteúdo) | todos |
| `main` | o pack publicado, que o jogo de cada jogador baixa ao abrir | só a publicação |

**Enviar a oficina para o `main` quebra a atualização automática de todo mundo.** Por isso:

- ative o aviso depois de clonar: `git config core.hooksPath heartforge-pack-tools/hooks`. Ele não proíbe: explica o
  que acontece e pede confirmação antes de qualquer envio da oficina para o `main`;
- o seu envio normal é para `oficina` (ou para um ramo seu, quando for abrir pull request);
- ao abrir o pull request, **troque a base para `oficina`**: o GitHub sugere `main` por padrão.

## As três coisas que precisam andar juntas

Toda mudança no mod ou na lista de mods tem de chegar a três lugares, com **o mesmo jar**:

1. **o pack de atualização automática** (repositório `0ArS0/heartforge`), que os jogadores baixam: o completo no
   ramo `main` e o leve no ramo `lite`;
2. **o servidor**, onde o mundo roda;
3. **os zips** de instalação (completo, leve e servidor), para quem instala do zero.

Se o cliente recebe um jar e o servidor fica com outro, ninguém entra, ou entra e vê coisas diferentes do que o
servidor calcula. Por isso cada publicação é feita por **uma pessoa só, de ponta a ponta**, e uma de cada vez.

## Quem publica

Todos do grupo podem publicar. Cada um tem a chave do painel do servidor no seu próprio arquivo
`heartforge-pack-tools/heartforge.env` (copie de `heartforge.env.example` e preencha). Esse arquivo nunca entra em
repositório, mensagem de commit, issue ou print. Se a chave vazar, avise o grupo na hora para ela ser trocada.

Como várias pessoas publicam, três coisas podem dar errado em silêncio. As regras abaixo existem para cada uma:

| O que dá errado | Por quê | Regra |
|---|---|---|
| A mudança de alguém some na publicação seguinte | o jar é compilado do código de quem publica; se o código dele está atrasado, o jar sai sem a mudança do outro | `git pull` antes de mexer; **commit e push para `oficina` antes de publicar** |
| Um mod some ou aparece no jogo de todos | o pack é uma cópia da pasta da instância de quem publica | abra o jogo uma vez antes (ele se atualiza), feche, aplique só a sua mudança |
| Duas publicações se atropelam | duas pessoas publicando ao mesmo tempo | **avise no grupo antes de publicar** e espere quem estiver no meio |

O comando de publicação confere as duas primeiras sozinho: se o seu código não é o mesmo do ramo `oficina`, ou se a
publicação vai adicionar ou remover mods, ele para, explica e pergunta se é isso mesmo.

## O caminho de uma mudança

1. **Combine antes, se for grande.** Mod novo, mod removido, mudança de regra de progressão ou qualquer coisa que
   mexa no mundo: fale com o grupo antes de programar.
2. **Atualize-se.** `git pull` na oficina e abra o jogo uma vez, para a sua instância estar igual ao pack publicado.
3. **Faça a mudança pequena.** Um assunto por vez. Mudança pequena é fácil de testar e de desfazer.
4. **Passe pelo balanceamento** ([docs/BALANCEAMENTO.md](docs/BALANCEAMENTO.md)). Se a mudança dá poder, facilidade
   ou item a alguém, escreva os números de antes e depois.
5. **Teste** ([docs/TESTES.md](docs/TESTES.md)). No mínimo: compila, e o servidor de teste local passa.
6. **Envie o código para `oficina`**, com a descrição no modelo abaixo. Mudança simples e testada pode ir direto;
   mudança grande ou de equilíbrio vai por pull request, para o grupo opinar antes.
7. **Avise no grupo e publique** ([docs/PUBLICAR.md](docs/PUBLICAR.md)): pack, servidor (vazio) e zips.
8. **Confira**: abra o jogo, veja a versão nova baixar, entre no servidor.

## Modelo de descrição (commit ou pull request)

```
## O que muda
(uma ou duas frases, do ponto de vista de quem joga)

## Por quê
(o problema ou pedido que originou a mudança)

## Balanceamento
(números de antes e depois; o que impede abuso; ou "não mexe em poder, item nem dificuldade")

## Testei
- [ ] compila (gradlew :comamigos_balance:build)
- [ ] servidor de teste local passou (cole a linha RESULTADO)
- [ ] cliente de teste / jogo de verdade (diga qual e o que viu)

## Não testei
(seja direto: o que você não conseguiu ver funcionando)

## Precisa ir junto
- [ ] servidor (jar novo, mod novo, config, livro de missões)
- [ ] lista de mods (servidor-1.21.1-mods.txt e zips/lite_kept.txt)
- [ ] nada além do jar
```

A seção **Não testei** é obrigatória e não é vergonha nenhuma. O que causa problema é dizer que funciona sem ter
visto funcionar.

## Regras que não se negociam

- **Nunca** publique com o servidor ocupado. O servidor só é atualizado vazio.
- **Nunca** publique código que não está no ramo `oficina`: a próxima publicação apagaria a sua mudança.
- **Nunca** publique sem avisar o grupo; uma publicação de cada vez.
- **Nunca** troque jar, zip de textura ou config com o jogo aberto. O jogo cai, às vezes corrompendo o arquivo.
- **Nunca** suba a chave do painel, senhas, o `heartforge.env` ou o `rcon.env`.
- **Nunca** coloque jar de outro mod neste repositório.
- **Sempre** adicione mod novo de jogabilidade também à lista do servidor e à lista do pack leve; senão quem usa o
  pack leve não entra mais.
- **Sempre** escreva os textos que o jogador lê em português e dentro do mundo: sem falar em "jogador", "admin",
  "config", nome de mod, id de item ou tecla crua.
- **Sempre** rode os geradores na ordem certa e confira o `git diff` depois (ver problemas conhecidos).

## Mexendo só em dados, sem programar

Muita coisa do pack é gerada por scripts Python em `neoforge-ports/comamigos_balance/`. Cada script tem no topo um
comentário dizendo o que lê e o que escreve. Os mais usados:

| Para mudar | Mexa em | E rode |
|---|---|---|
| Missões do livro | `quests_src/<mod>.py`, `gen_quests.py`, `gen_mod_quests.py` | `python gen_quests.py --check`, depois `python gen_quests.py` |
| Em que era cada equipamento libera | o dicionário `AUDIT` em `gen_tiers.py` | `python gen_tiers.py` |
| Poderes e textos das raças | `gen_balance.py`, `gen_races.py`, `gen_affinities.py` | os três, **nessa ordem** |
| Receitas dos Corações e do Create | `gen_recipes.py`, `gen_create_gate.py` | o script alterado |
| Árvore de talentos | `gen_skills.py` | `python gen_skills.py` |
| Chefes, corações de chefe, bússola | `bosses.json`, `boss_compass.json` | `gen_assets.py`, `gen_compass.py` |
| Textos e ajustes de pacotes de textura | `ajustes_pack/`, `make_ajustes_pack.py` | `python make_ajustes_pack.py` (jogo fechado) |

Depois de rodar um gerador, olhe o `git diff`: se ele mudou arquivos que você não esperava, pare e entenda antes de
seguir. É assim que se pega um gerador apagando o trabalho de outro.
