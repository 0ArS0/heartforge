# Cliente de teste por roteiro

O mod tem um operador de testes embutido, adormecido no jogo normal. Ele só acorda quando o Minecraft é aberto com
`-Dheartforge.photo=<arquivo de roteiro>`; é isso que `cliente-leve.sh` faz. Acordado, ele cria um mundo plano,
executa o roteiro passo a passo, tira as fotos pedidas e fecha o jogo.

```bash
bash cliente-leve.sh <roteiro.txt> <minutos máximos> [pedaço do nome de um mod]...
bash cliente-leve.sh roteiros/morte-e-bussola.txt 6 corpse-neoforge
bash cliente-leve.sh roteiros/alforje-troca.txt 6 supplementaries-1 moonlight emi-1.1
```

Só entram no teste o nosso jar e os mods cujo nome de arquivo contém um dos pedaços informados. Lembre das
dependências: um mod sem a biblioteca dele derruba a abertura.

Resultados em `_cliente/game/`: fotos em `screenshots/`, registro em `logs/latest.log`. As linhas do operador
começam com `PHOTO`; as mensagens do chat aparecem como `[CHAT]`.

## Passos do roteiro

Um por linha. Linha vazia ou começada por `#` é ignorada. O tempo é em ticks (20 por segundo).

| Passo | O que faz |
|---|---|
| `cmd <comando>` | executa um comando como o jogador de teste (sem a barra) |
| `wait <ticks>` | espera |
| `shot <nome>` | fecha a tela aberta e tira uma foto |
| `shotgui <nome>` | tira uma foto com a tela que estiver aberta |
| `inv` | abre o inventário |
| `view <0\|1\|2>` | câmera: 0 primeira pessoa, 1 por trás, 2 pela frente |
| `hold on` / `hold off` | segura ou solta o botão de usar (comer, puxar arco, usar item) |
| `sneak on` / `sneak off` | agacha ou levanta |
| `use` | clica com o botão direito no bloco sob a mira |
| `break` | quebra o bloco sob a mira (criativo) |
| `swing` | balança a mão |
| `clickchat <n>` | abre o chat e clica na linha n a contar de baixo (0 = a mais nova); registra o que havia para clicar |
| `tip` | escreve no registro a descrição do item na mão, linha por linha |
| `food` | escreve no registro fome e saturação |
| `hud off` / `hud on` | esconde ou mostra a interface (esconde também as mãos) |
| `shaders on` / `shaders off` | liga ou desliga o shader (só no pack completo) |
| `fps <nome>` | mede quadros por segundo por 100 ticks e registra |
| `satchelswap` | troca a barra de atalhos com o alforje |
| `key <nome>` | aperta uma vez o atalho com esse nome interno (ex.: `key.hoofprint.open`) |
| `tap <nome>` | igual a `key`, sem esperar depois: para começar uma sequência de fotos no mesmo instante |
| `burst <nome> <n>` | tira n fotos em quadros seguidos, sem parar o jogo: para movimento rápido, como trocar de mão |
| `mate <nome> <ângulo> <blocos> <dano> <vida>` | um companheiro de mentira em volta do guardião mais próximo, batendo uma vez por segundo; não aparece nas fotos. `mate off` tira todos |
| `scroll <n>` | gira a roda do mouse no meio da tela aberta (positivo aproxima, negativo afasta) |
| `join <endereço>` | sai do mundo solo e entra num servidor sem fechar o jogo (ex.: `join 127.0.0.1:25599`, o servidor de teste) |
| `quit` | fecha o jogo; todo roteiro termina com este |

## Dicas que economizam tempo

- Comece com `view 0` e uma espera de uns 130 ticks: o mundo precisa terminar de carregar.
- **Proteção de chegada:** até o primeiro passo ou ação, nada fere o jogador de teste. Faça um `hold on` /
  `hold off` com qualquer item antes de testar dano ou morte.
- Use posições fixas (`cmd tp @s 0.5 -60 0.5`): o ponto de nascimento varia a cada mundo.
- As mensagens do chat somem da tela em 10 segundos; para foto limpa, espere 240 ticks.
- Para comparar duas situações, tire as duas fotos no mesmo roteiro e monte lado a lado.
- Cada `shot` custa uns 5 ticks.
- Precisa de um passo que não existe? Ele é acrescentado em `client/PhotoRig.java`, numa linha.
