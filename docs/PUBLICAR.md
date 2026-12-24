# Publicar

Publicar é levar a mesma versão a três lugares: o pack de atualização automática (o completo e o leve), o servidor
e os zips. Quem publica responde por deixar os três iguais. Qualquer um do grupo pode publicar, um de cada vez.

## O que você precisa ter

- Acesso de escrita ao repositório `0ArS0/heartforge` e o ramo `main` dele clonado em `heartforge-pack/`, dentro da
  pasta da oficina: `git clone --single-branch -b main https://github.com/0ArS0/heartforge.git heartforge-pack`.
- Para o pack leve não é preciso clonar nada: `publish-lite.sh` cria `heartforge-pack-lite/` (ramo `lite`) na
  primeira vez.
- O arquivo `heartforge-pack-tools/heartforge.env`, preenchido a partir de `heartforge.env.example`, com a chave do
  painel do servidor. Esse arquivo está fora do git e deve continuar fora.
- O servidor de teste local montado e a mudança já aprovada nele.

## Antes de começar

0. **Avise no grupo** que vai publicar e confirme que ninguém está no meio de outra publicação.
1. **Código no ramo `oficina`.** `git pull`, depois commit e `git push` da sua mudança, e compile de novo. O jar que
   você publica tem de sair exatamente do código que está no GitHub; senão a próxima pessoa a publicar apaga a sua
   mudança sem perceber. O comando de publicação confere isso e para se não bater.
2. **Instância limpa.** O pack é uma cópia da sua pasta da instância. Abra o jogo uma vez para sincronizar com a
   versão publicada, feche, e aplique **somente** a mudança que vai publicar. Mod de teste esquecido ali vai para
   todo mundo.
3. **Jogo fechado.** Nada é copiado para a instância com o jogo aberto.
4. **Teste aprovado.** `test-server/testar-heartforge.ps1` precisa ter passado com este jar. O fluxo confere o hash
   e para se não bater.

## Mudança só no nosso mod

```powershell
cd heartforge-pack-tools
.\atualizar-heartforge.ps1 -DryRun                                          # ensaio: mostra o que faria
.\atualizar-heartforge.ps1 -Mensagem "O salto do draconico sobe mais" -RestartServer
```

Em ordem, parando no primeiro erro: compila, copia o jar para a instância, gera o pack e envia ao GitHub, envia o
jar ao servidor e espera o servidor esvaziar para reiniciar. **Deixe a janela aberta até aparecer "Concluído".**

A mensagem vira o texto da versão que os jogadores veem. Escreva de dentro do mundo, sem aspas.

Depois, refaça os zips:

```bash
python heartforge-pack-tools/zips/make_export.py     # completo e servidor
sh heartforge-pack-tools/publish-lite.sh               # leve: refaz o zip e publica o pack leve
```

O pack leve é um segundo pack de atualização automática, no ramo `lite` do mesmo repositório (clonado à parte em
`heartforge-pack-lite/`). Ele é gerado a partir dos arquivos do próprio zip leve, então os dois nunca divergem, e
leva o mesmo número de versão do pack completo: por isso roda **depois** da publicação normal. Sem esse passo, quem
joga no leve fica na versão antiga e pode não conseguir entrar no servidor. Ensaio: `HF_ENSAIO=1 sh
heartforge-pack-tools/publish-lite.sh`. Ele não toca no `main`, no servidor nem em instância nenhuma.

Quem instala o zip leve liga a atualização uma vez, nas configurações da instância no ATLauncher (habilitar
comandos; comando antes de abrir):

```
$INST_JAVA -jar packwiz-installer-bootstrap.jar -s client https://raw.githubusercontent.com/0ArS0/heartforge/lite/pack.toml
```

O completo usa o mesmo comando com `main` no lugar de `lite`. Nunca aponte uma instância leve para `main`: ela
recebe o pack inteiro e deixa de ser leve.

## Os avisos do comando de publicação

O comando para e pergunta em dois casos. Leia o que ele mostra antes de confirmar:

- **"o código desta pasta não é o mesmo que está no ramo oficina"**: envie o seu código (ou atualize-se) e compile
  de novo. Só confirme com `HF_CONFIRMO_FONTE=1` se souber exatamente por que a diferença existe.
- **"esta publicação adiciona ou remove mods"**: confira a lista. Se for a mudança que você queria, repita com
  `HF_CONFIRMO_MODS=1`. Se aparecer mod que você não mexeu, a sua instância está diferente do pack: abra o jogo para
  sincronizar e tente de novo.

Para ver o que seria publicado sem publicar nada: `HF_ENSAIO=1 sh publish.sh "ensaio"`.

Se o envio for recusado porque alguém publicou enquanto você preparava, não force: abra o jogo para receber a versão
da outra pessoa, confira que a sua mudança continua lá e publique de novo.

## Mod adicionado ou removido

Além do acima:

1. Coloque (ou tire) o jar na sua instância, com o jogo fechado.
2. Atualize `servidor-1.21.1-mods.txt`: seção do servidor se o mod roda dos dois lados, seção "só cliente" se não.
3. Atualize `heartforge-pack-tools/zips/lite_kept.txt` se o mod é de jogabilidade.
4. Rode `python test-server/montar-servidor-teste.py` e teste de novo.
5. Envie o jar novo também ao servidor (o fluxo de um comando só envia o jar do nosso mod; mod de terceiro vai pelo
   painel, com o servidor parado). Remover um mod do servidor também é pelo painel.
6. Se removeu um mod, remova os nossos ajustes para ele no código e confira se ele deixava blocos no mundo.

## Livro de missões e configs do servidor

O livro de missões e algumas configs existem nos dois lados. Depois de gerar, a pasta `config/ftbquests` tem de ir
para a instância (entra no pack) **e** para o servidor. A lista das configs que acompanham o servidor está no fim de
`servidor-1.21.1-mods.txt`.

## Passar o pack a alguém novo

1. Envie um dos zips de `Heartforge-export/`: `Heartforge-Jogadores.zip` (completo) ou
   `Heartforge-Jogadores-LITE.zip` (leve: os mesmos mods de jogabilidade, sem 33 mods visuais, opções mais baixas).
   Não regrave os zips enquanto o envio estiver em andamento.
2. A pessoa importa o zip no ATLauncher (formato de modpack do CurseForge) e liga a atualização automática uma vez,
   com o comando da seção acima: endereço terminado em `main/pack.toml` para o completo, `lite/pack.toml` para o leve.
3. O servidor tem lista de convidados: no console do painel, `whitelist add <conta>`. Só conta original entra.
4. Avise o grupo: a companhia cresce, e as criaturas ficam mais fortes para todos enquanto a pessoa nova estiver
   ativa (jogou nos últimos sete dias), mesmo ausente.

O zip leve ainda vem com shader ligado por padrão (o da instância leve de quem gerou). Em máquina fraca, desligar em
Opções de Vídeo; a escolha fica guardada, porque as opções de vídeo nunca são sobrescritas pela atualização.

## Conferir no fim

- [ ] O pack publicou (o comando mostra a versão nova).
- [ ] O servidor reiniciou com o jar novo e respondeu.
- [ ] O pack leve foi publicado (`publish-lite.sh` terminou em "publicado o pack leve" ou "nada mudou").
- [ ] Os três zips foram refeitos e a lista de mods do servidor bate (`missing []` no fim do `make_export.py`).
- [ ] Abrindo o seu jogo, a versão nova baixa e você entra no servidor.

## Se algo der errado no meio

- **Pack publicado, servidor não atualizado:** os jogadores baixam o jar novo e o servidor está com o velho.
  Termine a parte do servidor o quanto antes (`.\atualizar-heartforge.ps1 -SkipBuild -SkipPublish -RestartServer`)
  ou volte o pack à versão anterior com `git revert` em `heartforge-pack` e publique.
- **Versão ruim no ar:** `git revert` do último commit em `heartforge-pack`, envie, e devolva o jar anterior ao
  servidor. O fluxo guarda o jar antigo do servidor com a extensão `.bak` antes de trocar.
- **Nunca** apague arquivos do servidor para "limpar". Renomeie ou mova; o que foi apagado lá não volta.
