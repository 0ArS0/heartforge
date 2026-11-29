# Publicar (só para quem tem a chave do servidor)

Publicar é levar a mesma versão a três lugares: o pack de atualização automática, o servidor e os zips. Quem
publica responde por deixar os três iguais.

## O que você precisa ter

- Acesso de escrita ao repositório `0ArS0/heartforge` e o ramo `main` dele clonado em `heartforge-pack/`, dentro da
  pasta da oficina: `git clone --single-branch -b main https://github.com/0ArS0/heartforge.git heartforge-pack`.
- O arquivo `heartforge-pack-tools/heartforge.env`, preenchido a partir de `heartforge.env.example`, com a chave do
  painel do servidor. Esse arquivo está fora do git e deve continuar fora.
- O servidor de teste local montado e a mudança já aprovada nele.

## Antes de começar

1. **Instância limpa.** O pack é uma cópia da sua pasta da instância. Abra o jogo uma vez para sincronizar com a
   versão publicada, feche, e aplique **somente** a mudança que vai publicar. Mod de teste esquecido ali vai para
   todo mundo.
2. **Jogo fechado.** Nada é copiado para a instância com o jogo aberto.
3. **Teste aprovado.** `test-server/testar-heartforge.ps1` precisa ter passado com este jar. O fluxo confere o hash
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
python heartforge-pack-tools/zips/make_lite.py       # leve
```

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

## Conferir no fim

- [ ] O pack publicou (o comando mostra a versão nova).
- [ ] O servidor reiniciou com o jar novo e respondeu.
- [ ] Os três zips foram refeitos e a lista de mods do servidor bate (`missing []` no fim do `make_export.py`).
- [ ] Abrindo o seu jogo, a versão nova baixa e você entra no servidor.

## Se algo der errado no meio

- **Pack publicado, servidor não atualizado:** os jogadores baixam o jar novo e o servidor está com o velho.
  Termine a parte do servidor o quanto antes (`.\atualizar-heartforge.ps1 -SkipBuild -SkipPublish -RestartServer`)
  ou volte o pack à versão anterior com `git revert` em `heartforge-pack` e publique.
- **Versão ruim no ar:** `git revert` do último commit em `heartforge-pack`, envie, e devolva o jar anterior ao
  servidor. O fluxo guarda o jar antigo do servidor com a extensão `.bak` antes de trocar.
- **Nunca** apague arquivos do servidor para "limpar". Renomeie ou mova; o que foi apagado lá não volta.
