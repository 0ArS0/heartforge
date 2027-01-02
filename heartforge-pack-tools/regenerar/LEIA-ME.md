# Regenerar a terra sem construção

Faz renascer todo chunk em que ninguém construiu, mesmo os visitados, e mantém o resto. Serve para o que entrou depois
no pack (moradas dos guardiões, estruturas novas) aparecer em terra já gerada.

Nada aqui apaga sozinho. A decisão é tomada numa cópia, conferida num mapa, e só então vira uma ordem que o servidor lê
ao ligar.

## Os passos

Da raiz do repositório, numa pasta fora do git (a cópia tem posição, inventário e base de quem joga):

```
C=<pasta da copia>; R=heartforge-pack-tools/regenerar
python $R/traz.py $C                          # copia do servidor, só leitura; na segunda vez, só o que mudou
java -Xmx3g $R/Varre.java $C $C/resumo 6 $C/postos.tsv
python $R/decide.py $C $C/resumo overworld $C/decisao
python $R/mapa.py $C/resumo $C/decisao        # mapa.html, mapa.png, mapa-perto.png
```

Confira o mapa com quem joga. Se faltar ou sobrar lugar, escreva em `decisao/ajustes.tsv` e rode `decide.py` e `mapa.py` de novo:

```
fica 1234 -567 80
renasce -890 120 200
```

(o que fazer, x, z, raio em blocos; valem na ordem em que estão)

`decide.py` deixa pronta a ordem: `heartforge_regen_lista.bin` (os chunks) e `heartforge_regen_lista.txt` (`simular` e o SHA-256).

Para executar, com a autorização de quem manda no servidor **para aquela limpeza**:

1. Servidor vazio. Rode os quatro comandos de novo, para a cópia ser recente.
2. Desligue o servidor e faça um backup no painel. Espere terminar: é a única volta.
3. Envie os dois arquivos da ordem para `world/` e ligue. Leia `world/heartforge_regen_lista_relatorio.txt`: diz quantos
   renasceriam. Nada foi tocado.
4. Desligue. Crie `heartforge_regen_lista.txt` de novo, com `apagar` no lugar de `simular`, e ligue. O relatório diz o que foi feito.
5. Entre e olhe as bases antes de chamar o grupo.

## O que protege o mundo

- A lista diz o que **pode** ir. O que não está nela fica.
- Cada chunk da lista leva a hora em que foi salvo. Se alguém mexeu depois da cópia, a hora mudou, e ele fica.
- Fica também tudo a 4 chunks de onde alguém está ou acorda na hora em que o servidor liga.
- Lista cortada, trocada, de outro mundo, ou em que menos de 60% ainda confere: recusa sem escrever nada.
- A ordem é guardada com outro nome depois de lida. Não roda duas vezes.

## Como se sabe que alguém construiu

- **Bloco que não nasce ali.** Os chunks em que ninguém parou dizem o que a terra e cada estrutura geram, por faixa de altura
  e quantidade. Bloco fora disso foi alguém que pôs.
- **Registro de blocos postos à mão**, que existe desde a versão 1.0.113 (22/11/2026).
- Máquinas, baús sem tesouro, camas e fornalhas fora de estrutura; marcos de viagem; portais; corpos com pertences; bichos com
  dono ou nome; lugar em que se ficou uma hora ou mais.

Folga: 4 chunks em volta de cada construção, 6 nas casas grandes.

Não reconhece: abrigo só de terra, pedra ou pedregulho, de antes de 22/11/2026, onde se ficou menos de uma hora. Caminho de
tochas, pilar e mina sem nada dentro renascem de propósito.

## O que muda para quem joga

- O relevo volta igual. Estruturas, baús, chefes e minérios voltam inteiros, também nos lugares já saqueados.
- Morada que nasceria cortada ao meio por terra que fica não nasce. Morada já visitada fica como está.
- A terra volta a ser gerada na hora em que alguém chega. Se o servidor engasgar com quem voa, gere antes com o Chunky.
- O desenho do que está longe e o mapa mostram a terra antiga até alguém passar por lá.
