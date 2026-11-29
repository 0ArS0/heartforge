#!/bin/sh
# Regenerates the packwiz pack from the ATLauncher instance and pushes it to 0ArS0/heartforge (the friends'
# ATLauncher pulls it before each launch). usage: sh publish.sh "mensagem do commit" [versao]
set -e
TOOLS="$(cd "$(dirname "$0")" && pwd)"
REPO="$TOOLS/../heartforge-pack"
MSG="${1:-Atualizacao do pack}"
CUR=$(grep -m1 '^version' "$REPO/pack.toml" | sed 's/.*"\(.*\)"/\1/')
if [ -n "$2" ]; then NEW="$2"; else NEW=$(echo "$CUR" | awk -F. '{printf "%d.%d.%d", $1, $2, $3+1}'); fi
PACK_VERSION="$NEW" python "$TOOLS/gen_packwiz.py" "$REPO"
cd "$REPO"
git add -A
if git diff --cached --quiet; then echo "nada mudou"; exit 0; fi
git -c core.autocrlf=false commit -q -m "$MSG ($NEW)

Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>"
GIT_TERMINAL_PROMPT=0 git push -q origin main
echo "publicado $NEW"
