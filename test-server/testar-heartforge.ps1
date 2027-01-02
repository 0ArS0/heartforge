<#
  testar-heartforge.ps1 - testa um jar do comamigos_balance (Heartforge) no servidor de TESTE LOCAL.

  Servidor: NeoForge 21.1.265, 127.0.0.1:25599 (so esta maquina), RCON 127.0.0.1:25598.
  Nao publica nada, nao fala com a Raze Host, nao mexe na instancia do ATLauncher.

  O que faz:
    1. confere RAM livre (aborta se faltar, a nao ser com -Force)
    2. copia o jar para test-server\mods (troca o heartforge-neoforge-*.jar antigo)
    3. sobe o servidor (prioridade baixa) e espera o "Done"
    4. checagens via RCON (list, neoforge tps, datapack Heartforge ativo, comando /heartforge tier get)
    5. -GameTests: liga o GameTest do NeoForge e roda "/test runall" (precisa de gametests dentro do jar)
    6. para o servidor com "stop" via RCON
    7. varre logs\latest.log: crash, mixin, dependencia faltando, receitas quebradas, erros do proprio mod,
       e erros NOVOS em relacao a linha de base (reports\baseline-errors.txt)
    8. grava reports\<data>.txt e, se passou, last-pass.json com o SHA256 do jar

  Uso:
    .\testar-heartforge.ps1                          # jar padrao: neoforge-ports\comamigos_balance\build\libs\heartforge-neoforge-1.21.1-1.0.0.jar
    .\testar-heartforge.ps1 -Jar "C:\x\meu.jar"
    .\testar-heartforge.ps1 -GameTests               # roda os GameTests do mod dentro do modpack
    .\testar-heartforge.ps1 -NovoMundo               # apaga o mundo de teste antes
    .\testar-heartforge.ps1 -CriarBaseline           # grava os erros desta rodada como linha de base (use com o jar ja aprovado)
    .\testar-heartforge.ps1 -Extra "forceload add 0 0=>.*" , "execute if block 0 -60 0 minecraft:air=>Test passed"
  .\testar-heartforge.ps1 -Force                   # ignora a checagem de RAM

  Saida: codigo 0 = PASSOU, 1 = FALHOU.
#>
param(
  [string]$Jar = "",
  [switch]$GameTests,
  [switch]$NovoMundo,
  [switch]$CriarBaseline,
  [switch]$Force,
  [int]$TimeoutBootMin = 15,
  [int]$TimeoutTestsMin = 5,
  [double]$MinLivreGB = 6,
  [string[]]$Extra = @()          # checagens RCON extras: "comando=>regex esperado"
)

$ErrorActionPreference = "Stop"
$Root = $PSScriptRoot
$Base = Split-Path $Root -Parent
if (-not $Jar) { $Jar = Join-Path $Base "neoforge-ports\comamigos_balance\build\libs\heartforge-neoforge-1.21.1-1.0.0.jar" }
$Java      = Join-Path $Root "_jdk\jdk21\bin\java.exe"
if (-not (Test-Path -LiteralPath $Java)) {   # sem JDK proprio na pasta: usa JAVA_HOME, depois o java do PATH
  if ($env:JAVA_HOME -and (Test-Path (Join-Path $env:JAVA_HOME "bin\java.exe"))) { $Java = Join-Path $env:JAVA_HOME "bin\java.exe" }
  else { $cmd = Get-Command java.exe -ErrorAction SilentlyContinue; if ($cmd) { $Java = $cmd.Source } }
}
$ArgsFile  = "libraries/net/neoforged/neoforge/21.1.265/win_args.txt"
$Mods      = Join-Path $Root "mods"
$LogFile   = Join-Path $Root "logs\latest.log"
$ReportDir = Join-Path $Root "reports"
$Baseline  = Join-Path $ReportDir "baseline-errors.txt"
$PassFile  = Join-Path $Root "last-pass.json"
$FailFile  = Join-Path $Root "last-fail.json"
$Stamp     = Get-Date -Format "yyyyMMdd-HHmmss"
New-Item -ItemType Directory -Force $ReportDir | Out-Null
$Report    = Join-Path $ReportDir "$Stamp.txt"

$Lines    = New-Object System.Collections.Generic.List[string]
$Failures = New-Object System.Collections.Generic.List[string]
$Warns    = New-Object System.Collections.Generic.List[string]
function Note([string]$m, [string]$lvl = "INFO") {
  $l = "[{0:HH:mm:ss}] {1,-5} {2}" -f (Get-Date), $lvl, $m
  $Lines.Add($l)
  $c = @{ INFO = "Gray"; OK = "Green"; WARN = "Yellow"; FAIL = "Red"; ETAPA = "Cyan" }[$lvl]
  Write-Host $l -ForegroundColor $c
}
function Bad([string]$m)  { $Failures.Add($m); Note $m "FAIL" }
function Warn([string]$m) { $Warns.Add($m); Note $m "WARN" }
function Read-Shared([string]$p) {
  if (-not (Test-Path -LiteralPath $p)) { return "" }
  $fs = [IO.File]::Open($p, 'Open', 'Read', 'ReadWrite')
  try { $sr = New-Object IO.StreamReader($fs); return $sr.ReadToEnd() } finally { $fs.Close() }
}

# ---------- RCON (protocolo Source) ----------
function Rcon-Send($st, [int]$id, [int]$type, [string]$body) {
  $b = [Text.Encoding]::UTF8.GetBytes($body)
  $ms = New-Object IO.MemoryStream; $bw = New-Object IO.BinaryWriter($ms)
  $bw.Write([int](10 + $b.Length)); $bw.Write([int]$id); $bw.Write([int]$type); $bw.Write($b); $bw.Write([byte]0); $bw.Write([byte]0)
  $a = $ms.ToArray(); $st.Write($a, 0, $a.Length); $st.Flush()
}
function Read-Exact($st, [int]$n) {
  $buf = New-Object byte[] $n; $off = 0
  while ($off -lt $n) { $r = $st.Read($buf, $off, $n - $off); if ($r -le 0) { throw "RCON: conexao fechada" }; $off += $r }
  return ,$buf
}
function Rcon-Recv($st) {
  $len = [BitConverter]::ToInt32((Read-Exact $st 4), 0)
  $d = Read-Exact $st $len
  [pscustomobject]@{ Id = [BitConverter]::ToInt32($d, 0); Type = [BitConverter]::ToInt32($d, 4); Body = [Text.Encoding]::UTF8.GetString($d, 8, [Math]::Max(0, $len - 10)) }
}
$script:RconId = 10
function Rcon-Connect {
  $cfg = @{}
  Get-Content (Join-Path $Root "rcon.env") | Where-Object { $_ -match '^\s*([A-Z_]+)=(.*)$' } | ForEach-Object { $cfg[$Matches[1]] = $Matches[2].Trim() }
  $c = New-Object Net.Sockets.TcpClient; $c.Connect($cfg.RCON_HOST, [int]$cfg.RCON_PORT)
  $st = $c.GetStream(); $st.ReadTimeout = 60000
  Rcon-Send $st 1 3 $cfg.RCON_PASSWORD
  $cfg.Clear()
  $resp = Rcon-Recv $st
  if ($resp.Id -eq -1) { $c.Close(); throw "RCON: senha recusada" }
  return @{ Client = $c; Stream = $st }
}
function Rcon([hashtable]$conn, [string]$cmd) {
  $script:RconId++
  Rcon-Send $conn.Stream $script:RconId 2 $cmd
  return (Rcon-Recv $conn.Stream).Body
}

function Finish([string]$sha) {
  $ok = ($Failures.Count -eq 0)
  Note ("RESULTADO: {0}  ({1} falha(s), {2} aviso(s))" -f $(if ($ok) { "PASSOU" } else { "FALHOU" }), $Failures.Count, $Warns.Count) $(if ($ok) { "OK" } else { "FAIL" })
  $head = @("Heartforge - teste local  $Stamp", "jar: $Jar", "sha256: $sha", "gametests: $([bool]$GameTests)", "resultado: $(if ($ok) { 'PASSOU' } else { 'FALHOU' })", "")
  $tail = @("", "FALHAS:") + ($Failures | ForEach-Object { " - $_" }) + @("", "AVISOS:") + ($Warns | ForEach-Object { " - $_" })
  Set-Content -LiteralPath $Report -Value ($head + $Lines + $tail) -Encoding UTF8
  $info = [ordered]@{ jar = $Jar; jarName = (Split-Path $Jar -Leaf); sha256 = $sha; testedAt = (Get-Date).ToString("s"); report = $Report; gameTests = [bool]$GameTests; neoforge = "21.1.265"; serverMods = (Get-ChildItem $Mods -Filter *.jar).Count }
  if ($ok -and $sha) { $info | ConvertTo-Json | Set-Content -LiteralPath $PassFile -Encoding UTF8 }
  elseif ($sha) { $info | ConvertTo-Json | Set-Content -LiteralPath $FailFile -Encoding UTF8 }
  Note "relatorio: $Report"
  if ($ok) { exit 0 } else { exit 1 }
}

# ================= 0. pre-checagens
Note "TESTE LOCAL do Heartforge ($Stamp)" "ETAPA"
if (-not (Test-Path -LiteralPath $Jar))  { Bad "jar nao encontrado: $Jar"; Finish "" }
if (-not (Test-Path -LiteralPath $Java)) { Bad "Java 21 nao encontrado: $Java"; Finish "" }
$Sha = (Get-FileHash -LiteralPath $Jar -Algorithm SHA256).Hash
Note ("jar: {0} ({1:N0} bytes, {2:dd/MM HH:mm}) sha256={3}" -f $Jar, (Get-Item -LiteralPath $Jar).Length, (Get-Item -LiteralPath $Jar).LastWriteTime, $Sha)

$os = Get-CimInstance Win32_OperatingSystem
$freeGB = $os.FreePhysicalMemory / 1MB; $commitGB = $os.FreeVirtualMemory / 1MB
Note ("RAM livre {0:N1} GB, commit livre {1:N1} GB" -f $freeGB, $commitGB)
if (($freeGB -lt $MinLivreGB -or $commitGB -lt ($MinLivreGB + 1)) -and -not $Force) {
  Bad ("pouca memoria para subir o servidor de teste (precisa ~{0} GB livres). Feche o Minecraft ou use -Force." -f $MinLivreGB); Finish $Sha
}
foreach ($port in 25599, 25598) {
  if (Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue) { Bad "a porta $port ja esta em uso (outro servidor de teste aberto?)"; Finish $Sha }
}

# ================= 1. jar
Note "1/5 copiando o jar para test-server\mods" "ETAPA"
Get-ChildItem $Mods -Filter "heartforge-neoforge-*.jar" | Remove-Item -Force
Copy-Item -LiteralPath $Jar -Destination (Join-Path $Mods (Split-Path $Jar -Leaf)) -Force
Note ("mods no servidor de teste: {0} jars" -f (Get-ChildItem $Mods -Filter *.jar).Count)
if ($NovoMundo -and (Test-Path (Join-Path $Root "world"))) { Remove-Item (Join-Path $Root "world") -Recurse -Force; Note "mundo de teste apagado (-NovoMundo)" }

# ================= 2. boot
Note "2/5 subindo o servidor local (127.0.0.1:25599)" "ETAPA"
$crashBefore = @(Get-ChildItem (Join-Path $Root "crash-reports") -ErrorAction SilentlyContinue | ForEach-Object Name)
$jvm = @("@user_jvm_args.txt")
if ($GameTests) { $jvm += @("-Dneoforge.enableGameTest=true", "-Dneoforge.enabledGameTestNamespaces=comamigos_balance") }
$jvm += @("@$ArgsFile", "nogui")
$t0 = Get-Date
$proc = Start-Process -FilePath $Java -ArgumentList $jvm -WorkingDirectory $Root -WindowStyle Hidden -PassThru `
  -RedirectStandardOutput (Join-Path $ReportDir "$Stamp-console.txt") -RedirectStandardError (Join-Path $ReportDir "$Stamp-console-err.txt")
try { $proc.PriorityClass = 'BelowNormal' } catch {}
Note "servidor PID $($proc.Id) (prioridade baixa para nao pesar no jogo)"

$done = $null
while (-not $done) {
  Start-Sleep -Seconds 5
  $log = ""; if ((Test-Path $LogFile) -and (Get-Item $LogFile).LastWriteTime -gt $t0) { $log = Read-Shared $LogFile }
  $m = [regex]::Match($log, 'Done \(([\d\.,]+)s\)! For help')
  if ($m.Success) { $done = $m.Groups[1].Value; break }
  if ($proc.HasExited) { break }
  if (((Get-Date) - $t0).TotalMinutes -gt $TimeoutBootMin) { break }
}
$bootSec = [int]((Get-Date) - $t0).TotalSeconds
if ($done) { Note "servidor pronto: Done em ${done}s (relogio: ${bootSec}s)" "OK" }
elseif ($proc.HasExited) { Bad "o servidor fechou sozinho durante o boot (codigo $($proc.ExitCode)) apos ${bootSec}s" }
else { Bad "o servidor nao ficou pronto em $TimeoutBootMin min" }

# ================= 3. checagens RCON (+ GameTests)
$conn = $null
if ($done) {
  Note "3/5 checagens via RCON" "ETAPA"
  try { $conn = Rcon-Connect } catch { Bad "RCON nao conectou: $($_.Exception.Message)" }
  if ($conn) {
    $checks = @(
      @{ Cmd = "list";                    Expect = 'There are \d+ of a max';         What = "servidor responde" },
      @{ Cmd = "summon comamigos_balance:cavaleiro_sem_juramento 0 100 0"; Expect = 'Summoned|Invocou'; What = "o Cavaleiro sem Juramento pode ser invocado" },
      @{ Cmd = "summon comamigos_balance:sineiro_afogado 0 100 0"; Expect = 'Summoned|Invocou'; What = "o Sineiro Afogado pode ser invocado" },
      @{ Cmd = "summon comamigos_balance:coroado_do_inverno 0 100 0"; Expect = 'Summoned|Invocou'; What = "o Inverno Cativo pode ser invocado" },
      @{ Cmd = "summon comamigos_balance:guarda_da_seara 0 100 0"; Expect = 'Summoned|Invocou'; What = "a Fome de Palha pode ser invocado" },
      @{ Cmd = "summon comamigos_balance:rei_nao_posto 0 100 0"; Expect = 'Summoned|Invocou'; What = "o Rei da Ultima Gota pode ser invocado" },
      @{ Cmd = "summon comamigos_balance:o_peso_do_ceu 0 100 0"; Expect = 'Summoned|Invocou'; What = "o Peso do Ceu pode ser invocado" },
      @{ Cmd = "summon comamigos_balance:o_que_dormia_na_pedra 0 100 0"; Expect = 'Summoned|Invocou'; What = "o Que Dormia na Pedra pode ser invocado" },
      @{ Cmd = "summon comamigos_balance:a_forja_de_coracoes 0 100 0"; Expect = 'Summoned|Invocou'; What = "a Forja de Coracoes pode ser invocado" },
      @{ Cmd = "datapack list enabled";   Expect = 'comamigos_balance|Heartforge';   What = "datapack interno do Heartforge ativo" },
      @{ Cmd = "heartforge tier get";     Expect = '^Tier \d';                       What = "comandos do mod registrados" },
      @{ Cmd = "neoforge tps";            Expect = 'TPS';                            What = "tick do servidor" }
    )
    foreach ($x in $Extra) { $pp = $x -split '=>', 2; $checks += @{ Cmd = $pp[0].Trim(); Expect = $pp[1].Trim(); What = "extra" } }
    foreach ($c in $checks) {
      try {
        $out = (Rcon $conn $c.Cmd) -replace '\u00a7.', ''
        $short = ($out -replace '\s+', ' '); if ($short.Length -gt 220) { $short = $short.Substring(0, 220) + "..." }
        if ($out -match $c.Expect) { Note ("[ok] {0}: /{1} -> {2}" -f $c.What, $c.Cmd, $short) "OK" }
        else { Bad ("{0}: /{1} respondeu inesperado -> {2}" -f $c.What, $c.Cmd, $short) }
        if ($c.Cmd -eq "neoforge tps") {
          $mt = [regex]::Matches($out, 'Mean tick time: ([\d\.]+) ms') | ForEach-Object { [double]$_.Groups[1].Value } | Measure-Object -Maximum
          if ($mt.Count -and $mt.Maximum -gt 50) { Warn ("tick medio alto: {0} ms (>50 ms = lag)" -f $mt.Maximum) }
        }
      } catch { Bad "RCON /$($c.Cmd) falhou: $($_.Exception.Message)" }
    }

    if ($GameTests) {
      Note "rodando GameTests do comamigos_balance (/test runall)" "ETAPA"
      try {
        $out = Rcon $conn "test runall"
        Note ("/test runall -> {0}" -f (($out -replace '\u00a7.', '') -replace '\s+', ' '))
        $tg = Get-Date; $lastN = -1; $stable = 0
        while (((Get-Date) - $tg).TotalMinutes -lt $TimeoutTestsMin) {
          Start-Sleep -Seconds 5
          $log = Read-Shared $LogFile
          $n = ([regex]::Matches($log, '(passed!|failed!)')).Count
          if ($n -eq $lastN -and $n -gt 0) { $stable++ } else { $stable = 0 }
          $lastN = $n
          if ($stable -ge 3) { break }
        }
        $log = Read-Shared $LogFile
        $passed = [regex]::Matches($log, '(?m)^.*\] .*?(\S+) passed!.*$') | ForEach-Object { $_.Value }
        $failed = [regex]::Matches($log, '(?m)^.*\] .*?(\S+) failed!.*$') | ForEach-Object { $_.Value }
        Note ("GameTests: {0} passaram, {1} falharam" -f @($passed).Count, @($failed).Count)
        foreach ($f in $failed) { Bad "GameTest falhou: $f" }
        if (@($passed).Count + @($failed).Count -eq 0) { Bad "nenhum GameTest rodou (o jar tem gametests? o /test existe?)" }
      } catch { Bad "GameTests: $($_.Exception.Message)" }
    }
  }
}

# ================= 4. parar
Note "4/5 parando o servidor" "ETAPA"
if (-not $proc.HasExited) {
  try { if (-not $conn) { $conn = Rcon-Connect }; [void](Rcon $conn "stop") } catch { Warn "stop via RCON falhou: $($_.Exception.Message)" }
  if (-not $proc.WaitForExit(180000)) { Warn "o servidor nao fechou em 3 min; encerrando so o PID $($proc.Id) do servidor de teste"; Stop-Process -Id $proc.Id -Force }
  else { Note "servidor parado (codigo $($proc.ExitCode))" "OK" }
}
if ($conn) { try { $conn.Client.Close() } catch {} }

# ================= 5. varrer o log
Note "5/5 analisando logs\latest.log" "ETAPA"
$logText = Read-Shared $LogFile
$all = $logText -split "`r?`n"
$newCrash = @(Get-ChildItem (Join-Path $Root "crash-reports") -ErrorAction SilentlyContinue | Where-Object { $crashBefore -notcontains $_.Name })
foreach ($c in $newCrash) { Bad "crash report novo: crash-reports\$($c.Name)" }

$patterns = [ordered]@{
  "mixin"           = 'Mixin apply.*failed|MixinApplyError|InvalidMixinException|InvalidInjectionException|Critical injection failure|MixinTransformerError'
  "dependencia"     = 'Missing or unsupported mandatory dependencies|ModLoadingException|Mod .* requires .* (but|which)|missing mandatory dependency'
  "receita"         = "Couldn't parse|Parsing error loading recipe|Unknown recipe"
  "crash"           = 'Encountered an unexpected exception|---- Minecraft Crash Report ----|Failed to start the minecraft server|Exception in server tick loop'
}
$counts = [ordered]@{}
foreach ($k in $patterns.Keys) {
  $hits = @($all | Where-Object { $_ -match $patterns[$k] })
  $counts[$k] = $hits.Count
  $own = @($hits | Where-Object { $_ -match 'comamigos_balance|heartforge|dev\.porting\.balance' })
  if ($k -eq "crash" -and $hits.Count) { $hits | Select-Object -First 3 | ForEach-Object { Bad "crash: $_" } }
  foreach ($h in ($own | Select-Object -First 10)) { Bad "$k ligado ao Heartforge: $h" }
}
# "has no attributes" sai para as criaturas de todos os mods: a checagem roda antes do registro. As nossas sao provadas invocando cada uma (acima)
$all = @($all | Where-Object { $_ -notmatch 'Entity comamigos_balance:\w+ has no attributes' })
$errLines = @($all | Where-Object { $_ -match '/(ERROR|FATAL)\]' })
# stack traces que passam pelo codigo do mod
$ownTrace = @($all | Where-Object { $_ -match '^\s+at dev\.porting\.balance\.' })
if ($ownTrace.Count) { Bad ("excecao passando pelo codigo do mod ({0} linhas 'at dev.porting.balance...'): {1}" -f $ownTrace.Count, $ownTrace[0].Trim()) }
foreach ($e in ($errLines | Where-Object { $_ -match 'comamigos_balance|heartforge|dev\.porting\.balance' } | Select-Object -First 10)) { Bad "ERROR do Heartforge: $e" }
Note ("log: {0} linhas ERROR/FATAL, mixin={1}, dependencia={2}, receita={3}, crash={4}" -f $errLines.Count, $counts["mixin"], $counts["dependencia"], $counts["receita"], $counts["crash"])

# assinatura normalizada (sem hora/numeros) para comparar com a linha de base
function Sig([string]$l) { (($l -replace '^\[[^\]]*\]\s*', '') -replace '\d+', '#').Trim() }
$interesting = @($all | Where-Object { $_ -match '/(ERROR|FATAL)\]' -or $_ -match ($patterns.Values -join '|') })
$sigs = @($interesting | ForEach-Object { Sig $_ } | Sort-Object -Unique)
if ($CriarBaseline) {
  if ($done) { Set-Content -LiteralPath $Baseline -Value $sigs -Encoding UTF8; Note "linha de base gravada: $($sigs.Count) assinaturas de erro em $Baseline" "OK" }
  else { Bad "nao gravei linha de base: o servidor nem chegou no Done" }
} elseif (Test-Path -LiteralPath $Baseline) {
  $base = @(Get-Content -LiteralPath $Baseline -Encoding UTF8)
  $new = @($sigs | Where-Object { $base -notcontains $_ })
  # o IronsLib consulta o site do autor ao ligar: site fora do ar nao e defeito do pack (docs/PROBLEMAS-CONHECIDOS.md)
  $site = 'io\.redspace\.ironslib\.IronsLib/\]: Failed to handle Data response'
  if (@($new | Where-Object { $_ -match $site }).Count) { Note "o site do autor do IronsLib nao respondeu; nao conta como falha" }
  $new = @($new | Where-Object { $_ -notmatch $site })
  if ($new.Count) { foreach ($n in ($new | Select-Object -First 15)) { Bad "erro NOVO (nao existia na linha de base): $n" } }
  else { Note "nenhum erro novo em relacao a linha de base ($($base.Count) erros conhecidos do modpack)" "OK" }
} else {
  Warn "sem linha de base (reports\baseline-errors.txt). Rode uma vez com o jar aprovado e -CriarBaseline."
}

Finish $Sha
