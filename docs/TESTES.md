# Testes

Compilar não é testar. Uma mudança só está testada quando alguém a viu funcionar no lugar onde ela vai rodar.
Há quatro degraus; suba até o que a sua mudança exige e **diga no pull request até onde foi**.

| Degrau | Prova o quê | Quanto custa | Obrigatório para |
|---|---|---|---|
| 1. Compila | Não há erro de código | 1 min | tudo |
| 2. Servidor de teste local | O pack inteiro sobe com o jar novo, sem erro novo no registro | 3 min, ~6 GB de RAM | tudo que muda o jar, dados ou lista de mods |
| 3. Cliente leve | A lógica da mudança funciona de verdade, com fotos | 90 s, ~3 GB | toda mecânica nova ou alterada |
| 4. Pack completo | Convive com os outros mods, shader e texturas | 5 min ou uma sessão de jogo | visual, interface, mod novo, qualquer coisa que toque outro mod |

## 1. Compilar

```bash
cd neoforge-ports
./gradlew :comamigos_balance:build
```

Para os geradores de missões: `python gen_quests.py --check` (não escreve nada, só valida).

## 2. Servidor de teste local

Montar uma vez: `python test-server/montar-servidor-teste.py`. Ele instala o NeoForge, copia da sua instância
exatamente os mods da lista do servidor e cria um servidor que só escuta no seu próprio computador.

Testar um jar:

```powershell
cd test-server
powershell -ExecutionPolicy Bypass -File testar-heartforge.ps1
```

O script sobe o servidor, confere que o nosso datapack está ativo, roda comandos de verificação, desliga e varre o
registro atrás de crash, erro de mixin, dependência faltando, receita quebrada e **erro novo em relação à linha de
base**. Termina com `RESULTADO: PASSOU` ou `FALHOU` e grava o resultado com o hash do jar.

- A linha de base é o conjunto de avisos que o pack sempre emite (são centenas, de outros mods). O que importa é
  erro **novo**. Depois de uma versão aprovada, regrave com `-CriarBaseline`.
- Para checar algo específico: `-Extra "comando=>texto esperado na resposta"`.
- Feche o Minecraft antes: o servidor precisa de uns 6 GB.
- A publicação se recusa a enviar um jar que não passou aqui.

Depois de adicionar ou remover mod, rode `montar-servidor-teste.py` de novo para a pasta de mods acompanhar a lista.

## 3. Cliente leve

`heartforge-pack-tools/teste/cliente-leve.sh` abre um Minecraft separado, só com o nosso mod e os mods que você
indicar, executa um roteiro e fecha. Não toca na sua instância, então pode rodar com o seu jogo aberto.

```bash
cd heartforge-pack-tools/teste
bash cliente-leve.sh roteiros/morte-e-bussola.txt 6 corpse-neoforge
```

O roteiro é uma lista de passos (comandos, esperas, fotos). A referência dos passos e exemplos prontos estão em
[heartforge-pack-tools/teste/LEIA-ME.md](../heartforge-pack-tools/teste/LEIA-ME.md).

Use para: confirmar que uma mensagem aparece, que um item vai para onde devia, que um efeito liga e desliga. Leia o
registro (`_cliente/game/logs/latest.log`) e olhe as fotos; não assuma.

Limite importante: no cliente leve você é operador de um mundo solo. **Problema de permissão não aparece aqui.**

## 4. Pack completo

Necessário quando a mudança pode interagir com o resto: interface, visual, câmera, mod novo, shader.

- Feche o seu jogo, instale o jar na instância, abra e jogue a parte afetada.
- Para visual, confira **com shader ligado e desligado**.
- Para mod novo, confira no registro se algum mod reclamou dele e meça o tempo de abertura contra o anterior.
- Para qualquer comando ou habilidade de jogador, teste **sem ser operador**, de preferência no servidor.

## O que anotar

No pull request, separado em duas listas:

- **Testei:** o que você viu funcionando, e em qual degrau.
- **Não testei:** o que ficou sem prova. Número que veio de conta e não de medição entra aqui.

## Ao encontrar um erro

1. Reproduza no degrau mais barato que mostre o erro.
2. Ache a causa antes de mexer. Contornar sem entender costuma criar o próximo problema.
3. Corrija, repita o mesmo teste e veja passar.
4. Anote em [PROBLEMAS-CONHECIDOS.md](PROBLEMAS-CONHECIDOS.md) se foi algo que outra pessoa repetiria.
