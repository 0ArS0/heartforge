#!/bin/bash
# Cliente de teste LEVE: abre um Minecraft separado so com o mod Heartforge e os mods que voce indicar, roda um roteiro
# e fecha sozinho. Nao toca na sua instancia (so copia jars de la), entao pode rodar com o seu jogo aberto.
#
# uso:  bash cliente-leve.sh <roteiro.txt> <minutos> [pedaco do nome de um mod]...
# ex.:  bash cliente-leve.sh roteiros/morte.txt 6 corpse-neoforge
#
# O roteiro e uma lista de passos, um por linha (ver LEIA-ME.md desta pasta): cmd, wait, shot, inv, hold, sneak...
# Fotos saem em teste/_cliente/game/screenshots, o log em teste/_cliente/game/logs/latest.log.
#
# HF_MESMO_MUNDO=1 abre de novo o mundo da rodada anterior: e assim que se prova sair e voltar ao jogo.
#
# Precisa de: Java 21 (JAVA_HOME ou "java" no PATH), Python 3, e o jar do mod ja compilado.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
# no Linux/macOS nao ha cygpath: os caminhos ja estao no formato certo
command -v cygpath >/dev/null 2>&1 || cygpath() { shift; echo "$1"; }
ATL="${HEARTFORGE_ATLAUNCHER:-$(cygpath -u "$APPDATA")/ATLauncher}"
INST="${HEARTFORGE_INSTANCE:-$ATL/instances/HeartForge1121}"
JAR="${HEARTFORGE_JAR:-$ROOT/neoforge-ports/comamigos_balance/build/libs/heartforge-neoforge-1.21.1-1.0.0.jar}"
JAVA="java"; [ -n "$JAVA_HOME" ] && JAVA="$JAVA_HOME/bin/java"
# no Windows "python3" costuma ser o atalho vazio da loja: usa o primeiro que realmente roda
PY=python; for p in python3 python; do "$p" -c "" >/dev/null 2>&1 && { PY="$p"; break; }; done
[ $# -ge 2 ] || { sed -n 2,12p "$0"; exit 1; }
SCRIPT="$1"; MIN="$2"; shift 2
[ -f "$JAR" ] || { echo "jar nao encontrado: $JAR (rode o build antes)"; exit 1; }
# copiado no meio de um build, o jar vem cortado e o jogo abre so para mostrar "zip END header not found"
"$PY" -c "import sys,zipfile; sys.exit(not zipfile.is_zipfile(sys.argv[1]))" "$(cygpath -m "$JAR")" || { echo "jar incompleto: $JAR (o build ainda esta escrevendo?)"; exit 1; }
[ -f "$INST/instance.json" ] || { echo "instancia nao encontrada: $INST (defina HEARTFORGE_INSTANCE)"; exit 1; }

T="$HERE/_cliente"; G="$T/game"
mkdir -p "$G/mods" "$G/screenshots"
find "$G/mods" -maxdepth 1 -name '*.jar' -delete
find "$G/screenshots" -maxdepth 1 -name '*.png' -delete
[ -z "$HF_MESMO_MUNDO" ] && [ -d "$G/saves/hf_photo" ] && mv "$G/saves/hf_photo" "$T/mundo_antigo_$(date +%s)"
cp "$JAR" "$G/mods/"
for pat in "$@"; do for f in "$INST/mods/"*"$pat"*; do [ -f "$f" ] && cp "$f" "$G/mods/"; done; done || true
# jars que ainda nao estao na instancia (mod em avaliacao): HF_MODS_EXTRA=<pasta>
[ -n "$HF_MODS_EXTRA" ] && cp "$HF_MODS_EXTRA"/*.jar "$G/mods/"
echo "mods neste teste:"; ls "$G/mods"
cp "$SCRIPT" "$T/script.txt"
: > "$T/jvm_extra.txt"
HF_XMX="${HF_XMX:-3G}" HF_XMS="${HF_XMS:-1G}" "$PY" "$HERE/mkcmd.py" "$(cygpath -m "$INST/instance.json")" "$(cygpath -m "$ATL")" \
  "$(cygpath -m "$G")" "$(cygpath -m "$T/script.txt")" "$(cygpath -m "$T/jvm_extra.txt")" "$(cygpath -m "$T/args.txt")"
START=$(date +%s)
( cd "$G" && "$JAVA" @"$(cygpath -m "$T/args.txt")" > "$T/saida.txt" 2>&1 & echo $! > "$T/pid" )
for i in $(seq 1 $((MIN * 12))); do sleep 5; kill -0 "$(cat "$T/pid")" 2>/dev/null || break; done
if kill -0 "$(cat "$T/pid")" 2>/dev/null; then echo "TEMPO ESGOTADO: fechando"; kill "$(cat "$T/pid")"; sleep 3; fi
echo "levou $(( $(date +%s) - START ))s; passos do roteiro registrados: $(grep -c "PHOTO" "$G/logs/latest.log" 2>/dev/null || echo 0)"
ls "$G/screenshots"
