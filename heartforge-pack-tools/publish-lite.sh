#!/bin/sh
# Publishes the LIGHT pack: the same files as Heartforge-Jogadores-LITE.zip, as a second packwiz pack on the branch
# "lite" of 0ArS0/heartforge. A light instance updates itself from it before each launch, without ever receiving the
# heavy visual mods of the full pack. Run it after publish.sh (it takes the version number from the published pack).
# usage: sh publish-lite.sh ["mensagem do commit"]
#
# The zip is rebuilt first (zips/make_lite.py) and the pack is generated from the zip's own files, so the two can
# never disagree. Nothing here touches the branch main, the server or any game instance.
#   HF_CONFIRMO_MODS=1   publish although mods are being added to or removed from the light pack
#   HF_ENSAIO=1          rehearsal: generate, show what would change, publish nothing
set -e
TOOLS="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$TOOLS/.." && pwd)"
MAIN="$ROOT/heartforge-pack"
REPO="$ROOT/heartforge-pack-lite"
ZIP="$ROOT/Heartforge-export/Heartforge-Jogadores-LITE.zip"
BRANCH=lite

# ---- 1. the version is the one of the full pack as published now
GIT_TERMINAL_PROMPT=0 git -C "$MAIN" fetch -q origin main || { echo "nao consegui consultar o pack publicado (origin/main)"; exit 1; }
NEW=$(git -C "$MAIN" show origin/main:pack.toml | grep -m1 '^version' | sed 's/.*"\(.*\)"/\1/')
[ -n "$NEW" ] || { echo "nao achei a versao do pack publicado"; exit 1; }
MSG="${1:-$(git -C "$MAIN" log -1 --format=%s origin/main | sed 's/ ([0-9.]*)$//')}"

# ---- 2. the local copy of the branch lite (first time: created empty, with no history in common with main)
if [ ! -d "$REPO/.git" ]; then
  URL=$(git -C "$MAIN" remote get-url origin)
  if GIT_TERMINAL_PROMPT=0 git ls-remote --exit-code --heads "$URL" "$BRANCH" >/dev/null 2>&1; then
    GIT_TERMINAL_PROMPT=0 git clone -q --single-branch --branch "$BRANCH" "$URL" "$REPO"
  else
    git init -q "$REPO"
    git -C "$REPO" remote add origin "$URL"
    git -C "$REPO" checkout -q --orphan "$BRANCH"
  fi
fi
# files go out byte for byte: the index carries their hashes, so git must not touch line endings
git -C "$REPO" config core.autocrlf false
[ -f "$REPO/.gitattributes" ] || printf '* -text\n' > "$REPO/.gitattributes"
[ -f "$REPO/README.md" ] || printf '# Heartforge Lite\n\nPack leve do Heartforge, gerado por heartforge-pack-tools/publish-lite.sh no ramo oficina. Nao edite a mao.\n' > "$REPO/README.md"
FIRST=1
if GIT_TERMINAL_PROMPT=0 git -C "$REPO" ls-remote --exit-code --heads origin "$BRANCH" >/dev/null 2>&1; then
  FIRST=0
  git -C "$REPO" reset -q --hard && git -C "$REPO" clean -fdq
  if ! GIT_TERMINAL_PROMPT=0 git -C "$REPO" pull -q --ff-only origin "$BRANCH"; then
    echo "nao consegui atualizar heartforge-pack-lite a partir do GitHub (git pull --ff-only falhou): resolva antes de publicar"; exit 1
  fi
fi

# ---- 3. rebuild the zip and generate the pack from the zip's own files
python "$TOOLS/zips/make_lite.py"
TMP=$(mktemp -d)
trap 'rm -rf "${TMP:?}"' EXIT
command -v cygpath >/dev/null 2>&1 && TMPW=$(cygpath -m "$TMP") || TMPW="$TMP"
python -c "
import sys, zipfile
z = zipfile.ZipFile(sys.argv[1])
z.extractall(sys.argv[2], [n for n in z.namelist() if n.startswith('overrides/')])
" "$ZIP" "$TMPW"
HEARTFORGE_INSTANCE="$TMPW/overrides" PACK_NAME="Heartforge Lite" PACK_VERSION="$NEW" python "$TOOLS/gen_packwiz.py" "$REPO"
cd "$REPO"
git add -A
if git diff --cached --quiet; then echo "nada mudou no pack leve"; exit 0; fi

# ---- 4. mods entering or leaving the light pack must be meant (zips/lite_kept.txt decides)
if [ "$FIRST" = "0" ]; then
  MODS=$(git diff --cached --name-status --diff-filter=AD -- mods | sed 's/\.pw\.toml$//; s/\tmods\//  /')
  if [ -n "$MODS" ]; then
    echo ""
    echo "ATENCAO: esta publicacao adiciona (A) ou remove (D) mods do pack LEVE:"
    echo "$MODS" | sed 's/^/   /'
    echo " A lista do pack leve e heartforge-pack-tools/zips/lite_kept.txt. Mod de jogabilidade que falta ali"
    echo " impede quem joga no leve de entrar no servidor; mod visual pesado a mais ali tira o sentido do leve."
    if [ "$HF_CONFIRMO_MODS" = "1" ]; then echo " Confirmado (HF_CONFIRMO_MODS=1): seguindo."; else git reset -q --hard; git clean -fdq; echo " Tem certeza? Se e isso mesmo, repita com HF_CONFIRMO_MODS=1."; exit 1; fi
  fi
fi
echo "resumo: $(git diff --cached --shortstat)"
if [ "$HF_ENSAIO" = "1" ]; then
  git diff --cached --stat | tail -15
  if [ "$FIRST" = "0" ]; then git reset -q --hard; git clean -fdq; fi
  echo "ensaio: nada foi publicado (versao seria $NEW)"; exit 0
fi

git -c core.autocrlf=false commit -q -m "$MSG ($NEW, leve)

Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>"
GIT_TERMINAL_PROMPT=0 git push -q origin "$BRANCH"
echo "publicado o pack leve $NEW (ramo $BRANCH)"
