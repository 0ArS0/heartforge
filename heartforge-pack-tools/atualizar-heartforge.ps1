<#
  HeartForge: fluxo completo de atualizacao.
    1. BUILD    compila o comamigos_balance (gradlew :comamigos_balance:build) e copia o jar para a instancia do ATLauncher
    2. PUBLISH  roda publish.sh (gen_packwiz.py + versao + commit + push para 0ArS0/heartforge)
    3. SERVER   envia o mesmo jar para a pasta /mods do servidor da Raze Host pela API do painel (Pterodactyl)

  Uso (PowerShell):
    .\atualizar-heartforge.ps1 -Mensagem "Sopro do Draconic cozinha 3 itens"
    .\atualizar-heartforge.ps1 -DryRun                 # mostra o que faria, sem mudar nada
    .\atualizar-heartforge.ps1 -SkipPublish -SkipServer  # so compila e copia para a instancia
    .\atualizar-heartforge.ps1 -RestartServer          # reinicia o servidor no fim

  Teste obrigatorio: PUBLISH e SERVER so rodam se o jar passou em test-server\testar-heartforge.ps1
    (o hash do jar precisa bater com test-server\last-pass.json).

  Segredos: lidos de heartforge.env (mesma pasta). Nunca coloque chaves neste script.
    Reinicio (-RestartServer): depois do upload, o script fica esperando o servidor esvaziar.
      Confere os jogadores a cada -IntervaloMin minutos (padrao 3), registrando cada checagem no log.
      Com 0 jogadores (confirmado duas vezes, com 30 s de intervalo), reinicia sozinho.
      Se a consulta falhar, tenta de novo na proxima checagem. Deixe a janela aberta enquanto espera.
    .\atualizar-heartforge.ps1 -SoReiniciar             # so espera esvaziar e reinicia (jar ja enviado)
#>
param(
  [string]$Mensagem = "Atualizacao do pack",
  [string]$Versao = "",
  [switch]$SkipBuild,
  [switch]$SkipPublish,
  [switch]$SkipServer,
  [switch]$RestartServer,
  [switch]$SoReiniciar,            # pula build/publish/upload: so espera esvaziar e reinicia
  [int]$IntervaloMin = 3,          # minutos entre checagens de jogadores
  [int]$EsperaMaxHoras = 0,        # 0 = espera sem limite
  [switch]$DryRun
)
$ErrorActionPreference = "Stop"

$Tools    = $PSScriptRoot
$Root     = Split-Path $Tools -Parent
$Ports    = Join-Path $Root "neoforge-ports"
$Libs     = Join-Path $Ports "comamigos_balance\build\libs"
$JarName  = "heartforge-neoforge-1.21.1-1.0.0.jar"
# a instancia de quem publica: HEARTFORGE_INSTANCE, senao o lugar de costume (igual a gen_packwiz.py)
$Instance = if ($env:HEARTFORGE_INSTANCE) { $env:HEARTFORGE_INSTANCE } else { Join-Path $env:APPDATA "ATLauncher\instances\HeartForge1121" }
$GitBash  = "C:\Program Files\Git\bin\bash.exe"
$EnvFile  = Join-Path $Tools "heartforge.env"
$LogDir   = Join-Path $Tools "logs"
New-Item -ItemType Directory -Force $LogDir | Out-Null
$Log      = Join-Path $LogDir ("atualizar-{0:yyyyMMdd-HHmmss}.log" -f (Get-Date))

function Log([string]$msg, [string]$level = "INFO") {
  $line = "{0:HH:mm:ss} [{1}] {2}" -f (Get-Date), $level, $msg
  $color = @{ INFO = "Gray"; OK = "Green"; WARN = "Yellow"; ERRO = "Red"; ETAPA = "Cyan" }[$level]
  Write-Host $line -ForegroundColor $color
  Add-Content -Path $Log -Value $line
}
function Fail([string]$msg) { Log $msg "ERRO"; exit 1 }

# ---- segredos
$Cfg = @{}
if (Test-Path $EnvFile) {
  foreach ($l in Get-Content $EnvFile) {
    if ($l -match '^\s*([A-Z0-9_]+)\s*=\s*(.*)$') { $Cfg[$Matches[1]] = $Matches[2].Trim() }
  }
} else { Log "heartforge.env nao encontrado em $Tools (copie heartforge.env.example)" "WARN" }
# Reservado para uma etapa futura que use o Facebook; nada usa ainda.
$FacebookKey = $Cfg["FACEBOOK_API_KEY"]

# ---- jogadores online (Minecraft Server List Ping direto no servidor; a API do painel nao informa jogadores)
function Write-VarInt([System.IO.Stream]$st, [int]$v) {
  $u = [uint32]($v -band 0xFFFFFFFF)
  do { $b = [byte]($u -band 0x7F); $u = $u -shr 7; if ($u -ne 0) { $b = $b -bor 0x80 }; $st.WriteByte($b) } while ($u -ne 0)
}
function Read-VarInt([System.IO.Stream]$st) {
  $n = 0; $shift = 0
  while ($true) { $b = $st.ReadByte(); if ($b -lt 0) { throw "conexao fechada" }
    $n = $n -bor (($b -band 0x7F) -shl $shift); if (($b -band 0x80) -eq 0) { return $n }
    $shift += 7; if ($shift -gt 35) { throw "VarInt invalido" } }
}
function Get-OnlinePlayers([string]$GameHost, [int]$Port) {
  # Retorna o numero de jogadores online, ou $null se nao foi possivel consultar.
  $tcp = New-Object System.Net.Sockets.TcpClient
  try {
    $iar = $tcp.BeginConnect($GameHost, $Port, $null, $null)
    if (-not $iar.AsyncWaitHandle.WaitOne(5000)) { throw "timeout conectando" }
    $tcp.EndConnect($iar); $tcp.ReceiveTimeout = 5000; $tcp.SendTimeout = 5000
    $net = $tcp.GetStream()
    $pk = New-Object System.IO.MemoryStream
    Write-VarInt $pk 0; Write-VarInt $pk 767
    $hb = [Text.Encoding]::UTF8.GetBytes($GameHost); Write-VarInt $pk $hb.Length; $pk.Write($hb, 0, $hb.Length)
    $pk.WriteByte([byte](($Port -shr 8) -band 0xFF)); $pk.WriteByte([byte]($Port -band 0xFF)); Write-VarInt $pk 1
    $out = New-Object System.IO.MemoryStream
    Write-VarInt $out ([int]$pk.Length); $pk.WriteTo($out); Write-VarInt $out 1; Write-VarInt $out 0
    $out.WriteTo($net); $net.Flush()
    [void](Read-VarInt $net); [void](Read-VarInt $net); $len = Read-VarInt $net
    $buf = New-Object byte[] $len; $got = 0
    while ($got -lt $len) { $r = $net.Read($buf, $got, $len - $got); if ($r -le 0) { throw "resposta incompleta" }; $got += $r }
    $json = [Text.Encoding]::UTF8.GetString($buf) | ConvertFrom-Json
    return [int]$json.players.online
  } catch { Log "nao consegui consultar jogadores em ${GameHost}:${Port} ($($_.Exception.Message))" "WARN"; return $null }
  finally { $tcp.Close() }
}

function Wait-EmptyAndRestart($Api, $H, [string]$GameHost, [int]$GamePort) {
  $inicio = Get-Date; $n = 0
  Log "reinicio pendente: vou conferir os jogadores a cada $IntervaloMin min e reiniciar quando o servidor esvaziar" "ETAPA"
  while ($true) {
    $n++
    if ($EsperaMaxHoras -gt 0 -and ((Get-Date) - $inicio).TotalHours -ge $EsperaMaxHoras) {
      Log "REINICIO NAO FEITO: passou o limite de $EsperaMaxHoras h esperando. O jar novo ja esta no servidor; rode -SoReiniciar depois." "WARN"
      return $false
    }
    $state = $null
    try { $state = (Invoke-RestMethod "$Api/resources" -Headers $H).attributes.current_state }
    catch { Log "checagem ${n}: falha consultando o painel ($($_.Exception.Message)); tento de novo em $IntervaloMin min" "WARN" }
    if ($state -and $state -ne "running") {
      Log "checagem ${n}: servidor esta '$state'. Nao reinicio um servidor parado; o jar novo carrega quando ele ligar." "WARN"
      return $false
    }
    if ($state) {
      $online = Get-OnlinePlayers $GameHost $GamePort
      if ($null -eq $online) {
        Log "checagem ${n}: nao consegui contar os jogadores; tento de novo em $IntervaloMin min" "WARN"
      } elseif ($online -gt 0) {
        Log "checagem ${n}: $online jogador(es) online; esperando $IntervaloMin min"
      } else {
        Start-Sleep -Seconds 30
        $again = Get-OnlinePlayers $GameHost $GamePort
        if ($again -eq 0) {
          Log "checagem ${n}: 0 jogadores online (confirmado); reiniciando" "INFO"
          Invoke-RestMethod "$Api/power" -Method Post -Headers $H -Body '{"signal":"restart"}' -ContentType "application/json" | Out-Null
          Log "servidor reiniciando com o jar novo" "OK"
          return $true
        }
        Log "checagem ${n}: alguem entrou durante a confirmacao ($again); esperando $IntervaloMin min"
      }
    }
    Start-Sleep -Seconds ($IntervaloMin * 60)
  }
}

# ---- trava de teste: so publica/envia jar que passou no servidor de teste local (test-server\testar-heartforge.ps1)
$PassFile = Join-Path $Root "test-server\last-pass.json"
function Assert-TestedJar([string]$JarPath, [string]$what) {
  if (-not (Test-Path -LiteralPath $JarPath)) { if ($DryRun) { Log "na execucao real pararia: $what nao encontrado" "WARN"; return } else { Fail "$what nao encontrado: $JarPath" } }
  $sha = (Get-FileHash -LiteralPath $JarPath -Algorithm SHA256).Hash
  $pass = if (Test-Path $PassFile) { Get-Content $PassFile -Raw | ConvertFrom-Json } else { $null }
  $ok = $pass -and $pass.sha256 -eq $sha
  $msg = if ($ok) { "teste local OK para $what ($($pass.testedAt), $($pass.report))" } else { "$what NAO passou no teste local; rode test-server\testar-heartforge.ps1 antes" }
  if ($ok) { Log $msg "OK" } elseif ($DryRun) { Log "na execucao real pararia: $msg" "WARN" } else { Fail $msg }
}

Log "Log desta execucao: $Log"
if ($DryRun) { Log "MODO DRY-RUN: nada sera alterado" "WARN" }

# ================= so reiniciar (jar ja enviado antes)
if ($SoReiniciar) {
  $Panel = $Cfg["RAZE_PANEL_URL"]; $Key = $Cfg["RAZE_API_KEY"]; $Srv = $Cfg["RAZE_SERVER_ID"]
  if (-not ($Panel -and $Key -and $Srv)) { Fail "faltam RAZE_PANEL_URL, RAZE_API_KEY ou RAZE_SERVER_ID em heartforge.env" }
  $GameHost = if ($Cfg["RAZE_GAME_HOST"]) { $Cfg["RAZE_GAME_HOST"] } else { "sp-20.raze.host" }
  $GamePort = if ($Cfg["RAZE_GAME_PORT"]) { [int]$Cfg["RAZE_GAME_PORT"] } else { 25604 }
  $H = @{ Authorization = "Bearer $Key"; Accept = "Application/vnd.pterodactyl.v1+json" }
  $Api = "$Panel/api/client/servers/$Srv"
  if ($DryRun) {
    $online = Get-OnlinePlayers $GameHost $GamePort
    Log "faria: esperar o servidor esvaziar (agora: $(if ($null -eq $online) { 'nao consegui contar' } else { "$online online" })) e reiniciar sozinho"
  } else { [void](Wait-EmptyAndRestart $Api $H $GameHost $GamePort) }
  Log "Concluido." "OK"; exit 0
}

# ================= 1. BUILD
if (-not $SkipBuild) {
  Log "1/3 BUILD: compilando comamigos_balance" "ETAPA"
  if ($DryRun) { Log "faria: gradlew.bat :comamigos_balance:build em $Ports" }
  else {
    Push-Location $Ports
    try {
      & .\gradlew.bat ":comamigos_balance:build" --console=plain 2>&1 | Tee-Object -FilePath $Log -Append | Out-Host
      if ($LASTEXITCODE -ne 0) { Fail "gradle falhou (codigo $LASTEXITCODE)" }
    } finally { Pop-Location }
  }
  $Jar = Join-Path $Libs $JarName
  if (-not $DryRun -and -not (Test-Path $Jar)) { Fail "jar nao encontrado: $Jar" }
  if (-not $DryRun) {
    $age = (Get-Date) - (Get-Item $Jar).LastWriteTime
    if ($age.TotalMinutes -gt 10) { Log "o jar tem $([int]$age.TotalMinutes) min; o build pode nao ter gerado um novo" "WARN" }
    Log ("jar pronto: {0} ({1:N0} bytes)" -f $Jar, (Get-Item $Jar).Length) "OK"
  }

  $Dest = Join-Path $Instance "mods\$JarName"
  $running = Get-CimInstance Win32_Process -Filter "Name='javaw.exe'" | Where-Object { $_.CommandLine -match 'HeartForge1121|net\.minecraft\.client\.main' }
  if ($running) {
    if ($DryRun) { Log "o Minecraft esta aberto agora; na execucao real o script pararia aqui" "WARN" }
    else { Fail "o Minecraft parece estar aberto (o jar fica travado). Feche o jogo e rode de novo." }
  }
  if ($DryRun) { Log "faria: copiar $JarName para $Instance\mods (backup do antigo em mods_backup_ports)" }
  else {
    if (Test-Path $Dest) {
      $bk = Join-Path $Instance "mods_backup_ports"
      New-Item -ItemType Directory -Force $bk | Out-Null
      Copy-Item $Dest (Join-Path $bk ("{0}.{1:yyyyMMdd-HHmmss}.bak" -f $JarName, (Get-Date))) -Force
    }
    Copy-Item $Jar $Dest -Force
    Log "jar copiado para a instancia" "OK"
  }
} else { Log "1/3 BUILD pulado" "WARN" }

# ================= 2. PUBLISH
if (-not $SkipPublish) {
  Log "2/3 PUBLISH: gerando o pack packwiz e enviando ao GitHub" "ETAPA"
  Assert-TestedJar (Join-Path $Instance "mods\$JarName") "jar da instancia"
  Assert-TestedJar (Join-Path $Libs $JarName) "jar do build"
  if (-not (Test-Path $GitBash)) { Fail "Git Bash nao encontrado em $GitBash" }
  $args2 = @("$Tools/publish.sh", $Mensagem); if ($Versao) { $args2 += $Versao }
  if ($DryRun) { Log "faria: `"$GitBash`" $($args2 -join ' ')" }
  else {
    & $GitBash @args2 2>&1 | Tee-Object -FilePath $Log -Append | Out-Host
    if ($LASTEXITCODE -ne 0) { Fail "publish.sh falhou (codigo $LASTEXITCODE)" }
    Log "pack publicado; os jogadores recebem ao abrir o jogo" "OK"
  }
} else { Log "2/3 PUBLISH pulado" "WARN" }

# ================= 3. SERVER
if (-not $SkipServer) {
  Log "3/3 SERVER: enviando o jar para a Raze Host" "ETAPA"
  Assert-TestedJar (Join-Path $Libs $JarName) "jar do build"
  $Panel = $Cfg["RAZE_PANEL_URL"]; $Key = $Cfg["RAZE_API_KEY"]; $Srv = $Cfg["RAZE_SERVER_ID"]
  $ModsDir = if ($Cfg["RAZE_MODS_DIR"]) { $Cfg["RAZE_MODS_DIR"] } else { "/mods" }
  $GameHost = if ($Cfg["RAZE_GAME_HOST"]) { $Cfg["RAZE_GAME_HOST"] } else { "sp-20.raze.host" }
  $GamePort = if ($Cfg["RAZE_GAME_PORT"]) { [int]$Cfg["RAZE_GAME_PORT"] } else { 25604 }
  if (-not ($Panel -and $Key -and $Srv)) { Fail "faltam RAZE_PANEL_URL, RAZE_API_KEY ou RAZE_SERVER_ID em heartforge.env" }
  $H = @{ Authorization = "Bearer $Key"; Accept = "Application/vnd.pterodactyl.v1+json" }
  $Api = "$Panel/api/client/servers/$Srv"
  $Jar = Join-Path $Libs $JarName
  if (-not (Test-Path $Jar)) { Fail "jar nao encontrado: $Jar" }

  $list = Invoke-RestMethod "$Api/files/list?directory=$([uri]::EscapeDataString($ModsDir))" -Headers $H
  $exists = $list.data | Where-Object { $_.attributes.name -eq $JarName }
  if ($DryRun) {
    Log ("faria: {0}enviar {1} para {2}" -f ($(if ($exists) { "renomear o jar atual para .bak e " } else { "" })), $JarName, $ModsDir)
    if ($RestartServer) {
      $online = Get-OnlinePlayers $GameHost $GamePort
      if ($null -eq $online) { Log "faria: esperar e tentar contar os jogadores de novo a cada $IntervaloMin min" }
      elseif ($online -gt 0) { Log "faria: esperar o servidor esvaziar ($online jogador(es) online agora), conferindo a cada $IntervaloMin min, e reiniciar sozinho" }
      else { Log "faria: reiniciar (0 jogadores online agora)" }
    }
  } else {
    if ($exists) {
      $bakName = "{0}.{1:yyyyMMdd-HHmmss}.bak" -f $JarName, (Get-Date)
      $body = @{ root = $ModsDir; files = @(@{ from = $JarName; to = $bakName }) } | ConvertTo-Json -Depth 4
      Invoke-RestMethod "$Api/files/rename" -Method Put -Headers $H -Body $body -ContentType "application/json" | Out-Null
      Log "jar antigo do servidor renomeado para $bakName"
    }
    $up = (Invoke-RestMethod "$Api/files/upload" -Headers $H).attributes.url
    $target = "$up&directory=$([uri]::EscapeDataString($ModsDir))"
    $code = & curl.exe -s -o NUL -w "%{http_code}" -F "files=@$Jar" $target
    if ($code -notmatch '^2') { Fail "upload falhou (HTTP $code). O backup .bak continua no servidor." }
    $check = (Invoke-RestMethod "$Api/files/list?directory=$([uri]::EscapeDataString($ModsDir))" -Headers $H).data |
      Where-Object { $_.attributes.name -eq $JarName }
    if (-not $check -or $check.attributes.size -ne (Get-Item $Jar).Length) { Fail "o jar no servidor nao bate com o local" }
    Log "jar enviado ao servidor e conferido ($($check.attributes.size) bytes)" "OK"
    if ($RestartServer) {
      [void](Wait-EmptyAndRestart $Api $H $GameHost $GamePort)
    } else { Log "o servidor so carrega o jar novo depois de reiniciar (use -RestartServer ou o painel)" "WARN" }
  }
} else { Log "3/3 SERVER pulado" "WARN" }

Log "Concluido." "OK"
