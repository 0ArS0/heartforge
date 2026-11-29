#!/bin/sh
# Imprime 1 se ha um Minecraft aberto rodando na pasta da instancia $1 (padrao: HeartForge1121), senao 0.
# Serve para nunca trocar jar, zip ou config com o jogo aberto (isso derruba o jogo).
# uso: sh jogo-aberto.sh [NomeDaPastaDaInstancia]
NAME="${1:-HeartForge1121}"
JCMD="jcmd"; [ -n "$JAVA_HOME" ] && JCMD="$JAVA_HOME/bin/jcmd"
for pid in $(powershell -NoProfile -Command "(Get-CimInstance Win32_Process | ? { \$_.Name -like 'javaw*' -and \$_.CommandLine -like '*client.main.Main*' }).ProcessId" | tr -d '\r'); do
  out=$(timeout 6 "$JCMD" "$pid" VM.system_properties 2>/dev/null); rc=$?
  # um jogo fechando pode nao responder: conta como aberto (nunca copiar por cima de um jogo vivo)
  [ $rc -ne 0 ] && { echo 1; exit; }
  echo "$out" | tr -d '\r' | grep -q "^user.dir=.*[\\\\]$NAME\$" && { echo 1; exit; }
done
echo 0
