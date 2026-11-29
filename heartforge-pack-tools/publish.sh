#!/bin/sh
# Regenerates the packwiz pack from the ATLauncher instance and pushes it to 0ArS0/heartforge (the friends'
# ATLauncher pulls it before each launch). usage: sh publish.sh "mensagem do commit" [versao]
#
# Several people publish, so three checks run first. Each one stops with an explanation; repeat with the variable it
# names once the person publishing has read it and still wants to go on:
#   HF_CONFIRMO_FONTE=1  publish although the workshop source here is not the same as origin/oficina
#   HF_CONFIRMO_MODS=1   publish although mods are being added to or removed from the pack
#   HF_ENSAIO=1          rehearsal: generate, show what would change, publish nothing
set -e
TOOLS="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$TOOLS/.." && pwd)"
REPO="$TOOLS/../heartforge-pack"
MSG="${1:-Atualizacao do pack}"

# ---- 1. the source everyone else will build from must already be on origin/oficina
if git -C "$ROOT" rev-parse --abbrev-ref HEAD >/dev/null 2>&1 && [ "$(cd "$(git -C "$ROOT" rev-parse --show-toplevel)" && pwd)" = "$ROOT" ]; then
  GIT_TERMINAL_PROMPT=0 git -C "$ROOT" fetch -q origin oficina 2>/dev/null || echo "aviso: nao consegui consultar origin/oficina"
  DIRTY=$(git -C "$ROOT" status --porcelain | head -5)
  LOCAL=$(git -C "$ROOT" rev-parse HEAD); REMOTE=$(git -C "$ROOT" rev-parse -q --verify origin/oficina || echo none)
  if [ -n "$DIRTY" ] || [ "$LOCAL" != "$REMOTE" ]; then
    echo ""
    echo "ATENCAO: o codigo desta pasta nao e o mesmo que esta no ramo oficina do GitHub."
    [ -n "$DIRTY" ] && { echo " Mudancas ainda nao enviadas (primeiras linhas):"; echo "$DIRTY" | sed 's/^/   /'; }
    [ "$LOCAL" != "$REMOTE" ] && echo " Seu commit: $(echo "$LOCAL" | cut -c1-10)   oficina no GitHub: $(echo "$REMOTE" | cut -c1-10)"
    echo " Se voce publicar assim, a proxima pessoa compila a partir do codigo antigo e a sua mudanca"
    echo " SOME do jogo de todo mundo na publicacao dela, sem erro nenhum. Ou o contrario: voce esta atrasado"
    echo " e vai desfazer a mudanca de alguem."
    echo " O certo: git pull, depois commit e git push para oficina, compilar de novo e so entao publicar."
    if [ "$HF_CONFIRMO_FONTE" = "1" ]; then echo " Confirmado (HF_CONFIRMO_FONTE=1): seguindo mesmo assim."; else echo " Tem certeza? Para publicar mesmo assim, repita com HF_CONFIRMO_FONTE=1."; exit 1; fi
  fi
fi

# ---- 2. start from the pack as it is published now (somebody else may have published since your last one)
# heartforge-pack only ever holds generated files: leftovers of an interrupted or rehearsed run are dropped first
git -C "$REPO" reset -q --hard && git -C "$REPO" clean -fdq
if ! GIT_TERMINAL_PROMPT=0 git -C "$REPO" pull -q --ff-only origin main; then
  echo "nao consegui atualizar heartforge-pack a partir do GitHub (git pull --ff-only falhou): resolva antes de publicar"; exit 1
fi
CUR=$(grep -m1 '^version' "$REPO/pack.toml" | sed 's/.*"\(.*\)"/\1/')
if [ -n "$2" ]; then NEW="$2"; else NEW=$(echo "$CUR" | awk -F. '{printf "%d.%d.%d", $1, $2, $3+1}'); fi
PACK_VERSION="$NEW" python "$TOOLS/gen_packwiz.py" "$REPO"
cd "$REPO"
git add -A
if git diff --cached --quiet; then echo "nada mudou"; exit 0; fi

# ---- 3. the pack is a copy of YOUR instance: mods entering or leaving must be meant
MODS=$(git diff --cached --name-status --diff-filter=AD -- mods | sed 's/\.pw\.toml$//; s/\tmods\//  /')
if [ -n "$MODS" ]; then
  echo ""
  echo "ATENCAO: esta publicacao adiciona (A) ou remove (D) mods do pack de todo mundo:"
  echo "$MODS" | sed 's/^/   /'
  echo " O pack e uma copia da SUA instancia. Mod de teste esquecido ali vai para todos; mod que falta ai some"
  echo " do jogo de todos. Mod que roda no servidor tambem precisa ser colocado ou tirado do servidor, senao"
  echo " ninguem entra."
  if [ "$HF_CONFIRMO_MODS" = "1" ]; then echo " Confirmado (HF_CONFIRMO_MODS=1): seguindo."; else git reset -q --hard; git clean -fdq; echo " Tem certeza? Se e isso mesmo, repita com HF_CONFIRMO_MODS=1."; exit 1; fi
fi
echo "resumo: $(git diff --cached --shortstat)"
if [ "$HF_ENSAIO" = "1" ]; then git diff --cached --stat | tail -15; git reset -q --hard; git clean -fdq; echo "ensaio: nada foi publicado (versao seria $NEW)"; exit 0; fi

git -c core.autocrlf=false commit -q -m "$MSG ($NEW)

Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>"
GIT_TERMINAL_PROMPT=0 git push -q origin main
echo "publicado $NEW"
