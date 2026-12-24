# Atualizar o HeartForge em um comando

`atualizar-heartforge.ps1` faz, em ordem, parando no primeiro erro:

1. **Build**: `gradlew :comamigos_balance:build` em `neoforge-ports`, depois copia
   `heartforge-neoforge-1.21.1-1.0.0.jar` para `ATLauncher\instances\HeartForge1121\mods`
   (o jar antigo vai para `mods_backup_ports`). Para se o Minecraft estiver aberto.
2. **Publish**: roda `publish.sh` pelo Git Bash (gera o packwiz, sobe a versão, commit e push para
   `0ArS0/heartforge`). Os amigos recebem ao abrir o jogo.
3. **Server**: pela API do painel da Raze Host, renomeia o jar atual de `/mods` para `.bak`, envia o
   novo e confere o tamanho. Com `-RestartServer`, depois do upload o script fica esperando o servidor esvaziar: confere os jogadores em `sp-15.raze.host:25604` (ou no endereço de `RAZE_GAME_HOST` em `heartforge.env`) a cada 3 minutos (`-IntervaloMin`), registra cada checagem no log e, quando der 0 jogadores duas vezes seguidas (30 s de intervalo), reinicia sozinho. Se a consulta falhar, tenta de novo na próxima checagem. Deixe a janela aberta enquanto ele espera. `-EsperaMaxHoras` limita a espera (0 = sem limite) e `-SoReiniciar` faz só a espera e o reinício, para quando o jar já foi enviado.

## Como rodar

Abra o PowerShell nesta pasta:

```powershell
.\atualizar-heartforge.ps1 -DryRun                                  # ensaio, não muda nada
.\atualizar-heartforge.ps1 -Mensagem "Sopro do Draconic cozinha 3"  # fluxo completo
.\atualizar-heartforge.ps1 -SkipPublish -SkipServer                 # só build + instância
.\atualizar-heartforge.ps1 -RestartServer                           # e reinicia o servidor
```

Se o Windows bloquear o script: `powershell -ExecutionPolicy Bypass -File .\atualizar-heartforge.ps1 ...`

Cada execução grava um log em `logs\`.

## Credenciais

| O quê | Onde | Status |
|---|---|---|
| Chave da API do painel Raze Host (`ptlc_...`) | `heartforge.env` | preenchida |
| Acesso de push ao GitHub `0ArS0/heartforge` | credencial do Git já salva no Windows | já usada pelo publish.sh |
| Chave do Facebook | `heartforge.env` (`FACEBOOK_API_KEY`) | vazia, nenhuma etapa usa ainda |

`heartforge.env` fica nesta pasta, que não é repositório Git, e só a sua conta do Windows consegue lê-lo.
Nunca copie esse arquivo para `heartforge-pack`.


## Teste local obrigatório

As etapas PUBLISH e SERVER só rodam se o jar tiver passado no servidor de teste local (`..\test-server\testar-heartforge.ps1`). O script confere o hash do jar com `test-server\last-pass.json` e para se não bater. Feche o Minecraft antes de testar, porque o servidor de teste precisa de uns 6 GB de RAM.

## Pack leve

Depois do fluxo acima, rode `sh publish-lite.sh` nesta pasta: ele refaz o zip leve e publica os mesmos arquivos como o pack leve (ramo `lite`), com o número de versão do pack completo. Ensaio: `HF_ENSAIO=1 sh publish-lite.sh`. Detalhes em `docs/PUBLICAR.md`.
