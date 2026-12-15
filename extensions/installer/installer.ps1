# Vector Studio for Dreamstime - Firefox installer (Windows)
# Same flow as the ESP Helper / Pond5 Edit Helper / Coupon Auto-Clipper installers.
$ErrorActionPreference = 'Stop'
$Here      = Split-Path -Parent $MyInvocation.MyCommand.Path
$SrcDir    = Join-Path $Here 'extension'
$Unsigned  = Join-Path $Here 'vector-studio-dreamstime.xpi'
$Signed    = Join-Path $Here 'vector-studio-dreamstime-SIGNED.xpi'
$KeyFile   = Join-Path $env:APPDATA 'VectorStudioDreamstime\amo-keys.xml'
Get-ChildItem -Path $Here -Recurse -File | Unblock-File -ErrorAction SilentlyContinue

function Say($t, $c = 'Gray') { Write-Host $t -ForegroundColor $c }
function Head($t) { Write-Host ""; Write-Host "== $t ==" -ForegroundColor Yellow }
$DoneMsg = "Done. Open Vector Studio, copy the pairing code from its Upload tab into the extension's popup (toolbar icon), then open https://www.dreamstime.com/upload - the Vector Studio panel shows at the bottom right."

# ---------- find Firefox builds ----------
function Find-Firefoxes {
  $list = @()
  $roots = @($env:ProgramFiles, ${env:ProgramFiles(x86)}, (Join-Path $env:LOCALAPPDATA 'Programs')) | Where-Object { $_ }
  $names = @{ 'Mozilla Firefox' = 'Firefox'; 'Firefox Developer Edition' = 'Developer Edition'; 'Firefox Nightly' = 'Nightly'; 'Mozilla Firefox ESR' = 'ESR' }
  foreach ($r in $roots) { foreach ($n in $names.Keys) {
    $exe = Join-Path (Join-Path $r $n) 'firefox.exe'
    if (Test-Path $exe) {
      $kind = $names[$n]
      $ver = (Get-Item $exe).VersionInfo.ProductVersion
      $ini = Join-Path (Split-Path $exe) 'application.ini'
      if ($kind -eq 'Firefox' -and (Test-Path $ini) -and ((Get-Content $ini -Raw) -match 'esr')) { $kind = 'ESR' }
      $list += [pscustomobject]@{ Kind = $kind; Exe = $exe; Version = $ver }
    } } }
  $list | Sort-Object Exe -Unique
}

function Open-InFirefox($exe, $xpi) {
  Say "Opening the add-on in Firefox. Click 'Add' (and 'Okay') when Firefox asks." Cyan
  Start-Process -FilePath $exe -ArgumentList ('"' + $xpi + '"')
}

function Firefox-Running { [bool](Get-Process firefox -ErrorAction SilentlyContinue) }

# ---------- option 1: sign with Mozilla (free) ----------
function Ensure-Node {
  if (Get-Command npx -ErrorAction SilentlyContinue) { return $true }
  Say "Signing needs Node.js (free). It isn't installed." Yellow
  if (Get-Command winget -ErrorAction SilentlyContinue) {
    $a = Read-Host "Install Node.js LTS now with winget? (Y/n)"
    if ($a -notmatch '^[nN]') {
      winget install -e --id OpenJS.NodeJS.LTS --accept-package-agreements --accept-source-agreements | Out-Host
      $env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User')
      if (Get-Command npx -ErrorAction SilentlyContinue) { return $true }
      Say "Node.js installed, but this window can't see it yet. Close this window and run Install.bat again." Yellow
      return $false
    }
  }
  Say "Get it from https://nodejs.org (LTS), then run Install.bat again." Yellow
  Start-Process 'https://nodejs.org/en/download'
  return $false
}

function Get-AmoKeys {
  # Mozilla API keys are per account, not per add-on, so keys saved by your other installers work too.
  $candidates = @(
    $KeyFile,
    (Join-Path $env:APPDATA 'ESPHelper\amo-keys.xml'),
    (Join-Path $env:APPDATA 'CouponClipper\amo-keys.xml'),
    (Join-Path $env:APPDATA 'Pond5EditHelper\amo-keys.xml')
  )
  $found = $candidates | Where-Object { Test-Path $_ } | Select-Object -First 1
  if ($found) {
    try {
      $c = Import-Clixml $found
      $use = Read-Host "Use your saved Mozilla API keys? (Y/n)"
      if ($use -notmatch '^[nN]') { return $c }
    } catch {}
  }
  Head "Mozilla API keys (one-time)"
  Say "1. A page will open on addons.mozilla.org. Sign in (free Firefox account)."
  Say "2. Click 'Generate new credentials'."
  Say "3. Copy the 'JWT issuer' and 'JWT secret' into this window."
  Start-Process 'https://addons.mozilla.org/en-US/developers/addon/api/key/'
  $issuer = Read-Host "JWT issuer (looks like user:12345:678)"
  $secret = Read-Host "JWT secret" -AsSecureString
  $cred = New-Object System.Management.Automation.PSCredential ($issuer.Trim(), $secret)
  $save = Read-Host "Save these keys on this PC (encrypted to your Windows account) for future updates? (Y/n)"
  if ($save -notmatch '^[nN]') {
    New-Item -ItemType Directory -Force -Path (Split-Path $KeyFile) | Out-Null
    $cred | Export-Clixml $KeyFile
  }
  return $cred
}

function Sign-Extension {
  if (-not (Ensure-Node)) { return $null }
  $cred = Get-AmoKeys
  $out = Join-Path $env:TEMP ('vsdtsign_' + [guid]::NewGuid().ToString('N'))
  New-Item -ItemType Directory -Force -Path $out | Out-Null
  Head "Signing with Mozilla"
  Say "Uploading as a private (unlisted) add-on. Only you get it; it won't appear on the add-ons site."
  Say "This usually takes 1-5 minutes..."
  $plain = $cred.GetNetworkCredential().Password
  $manifestPath = Join-Path $SrcDir 'manifest.json'
  for ($try = 1; $try -le 5; $try++) {
    $wargs = @('--yes','web-ext@latest','sign','--channel=unlisted','--source-dir', $SrcDir, '--artifacts-dir', $out,
              '--api-key', $cred.UserName, '--api-secret', $plain, '--timeout', '900000')
    # Show web-ext's output on screen but keep it OUT of this function's return value,
    # and keep a copy so we can explain the failure.
    $oldEap = $ErrorActionPreference; $ErrorActionPreference = 'Continue'
    & npx @wargs 2>&1 | ForEach-Object { "$_" } | Tee-Object -Variable signLines | Out-Host
    $ErrorActionPreference = $oldEap
    $log = ($signLines -join "`n")
    $xpi = Get-ChildItem $out -Filter *.xpi -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($xpi -or $log -notmatch 'Version .+ already exists') { break }
    # Mozilla never signs the same version twice: bump the last number in manifest.json and try again.
    $text = [IO.File]::ReadAllText($manifestPath)
    $m = [regex]::Match($text, '"version"\s*:\s*"([0-9.]+)"')
    if (-not $m.Success) { break }
    $parts = $m.Groups[1].Value.Split('.')
    $parts[$parts.Length - 1] = [string]([int]$parts[$parts.Length - 1] + 1)
    $newVer = $parts -join '.'
    $text = $text.Substring(0, $m.Groups[1].Index) + $newVer + $text.Substring($m.Groups[1].Index + $m.Groups[1].Length)
    [IO.File]::WriteAllText($manifestPath, $text, (New-Object Text.UTF8Encoding($false)))
    Say "Version $($m.Groups[1].Value) was already signed before. Trying again as $newVer..." Yellow
  }
  $plain = $null
  if (-not $xpi) {
    if ($log -match 'Distribution Agreement') {
      Say "Mozilla needs you to accept its Add-on Distribution Agreement first (one-time)." Red
      Say "1. A page will open on addons.mozilla.org. Sign in if asked."
      Say "2. Tick the boxes to accept the Distribution Agreement and the Review Policies, then confirm."
      Say "   (If it shows your API keys instead, you've already accepted.)"
      Say "3. Run Install.bat again and choose [1]. Your saved API keys still work."
      Start-Process 'https://addons.mozilla.org/en-US/developers/addon/api/key/'
      return $null
    }
    if ($log -match '\b401\b|Unauthorized|signature verification|Incorrect authentication') {
      Say "Mozilla didn't accept your API keys (wrong or expired)." Red
      if (Test-Path $KeyFile) { Remove-Item $KeyFile -Force }
      Say "Run Install.bat again, choose [1] and answer N when asked to use saved keys, then enter new ones." Yellow
      return $null
    }
    Say "Signing didn't produce a file. Common causes:" Red
    Say " - wrong or expired API keys (run again and enter new ones)"
    Say ' - this version was already signed: raise "version" in extension\manifest.json and run again,'
    Say '   or download the signed copy from addons.mozilla.org/developers/addons, rename it to'
    Say '   vector-studio-dreamstime-SIGNED.xpi, put it next to Install.bat and run Install.bat again.'
    return $null
  }
  Copy-Item $xpi.FullName $Signed -Force
  Say "Signed! Saved as $Signed (keep it to reinstall any time)." Green
  return $Signed
}

# ---------- option 2: Developer Edition / Nightly / ESR ----------
function Install-Unsigned($ff) {
  if (Firefox-Running) {
    Say "Please close Firefox completely first." Yellow
    Read-Host "Press Enter once Firefox is closed"
    Get-Process firefox -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
  }
  $ini = Join-Path $env:APPDATA 'Mozilla\Firefox\profiles.ini'
  $done = 0
  if (Test-Path $ini) {
    $base = Split-Path $ini
    $cur = @{}
    foreach ($line in (Get-Content $ini) + '[end]') {
      if ($line -match '^\[') {
        if ($cur.Path) {
          $p = if ($cur.IsRelative -eq '1') { Join-Path $base ($cur.Path -replace '/', '\') } else { $cur.Path }
          if (Test-Path $p) {
            $uj = Join-Path $p 'user.js'
            $pref = 'user_pref("xpinstall.signatures.required", false);'
            if (-not ((Test-Path $uj) -and ((Get-Content $uj -Raw) -match 'xpinstall\.signatures\.required'))) {
              Add-Content -Path $uj -Value $pref -Encoding UTF8
            }
            $done++
          }
        }
        $cur = @{}
      } elseif ($line -match '^(\w+)=(.*)$') { $cur[$matches[1]] = $matches[2] }
    }
  }
  Say "Allowed unsigned add-ons in $done Firefox profile(s)." Green
  Say "(Regular Firefox ignores this setting; only Developer Edition, Nightly and ESR use it.)"
  Open-InFirefox $ff.Exe $Unsigned
}

# ---------- option 3: temporary ----------
function Install-Temporary($ff) {
  Set-Clipboard -Value $Unsigned
  Say "In Firefox: click 'Load Temporary Add-on...', press Ctrl+V in the file box, then Enter." Cyan
  Say "(The file path is already copied.) It stays installed until Firefox restarts."
  Start-Process -FilePath $ff.Exe -ArgumentList 'about:debugging#/runtime/this-firefox'
}

# ================= main =================
Clear-Host
Say "Vector Studio for Dreamstime - Firefox installer" Yellow
Say "------------------------------------------------"

$ffs = @(Find-Firefoxes)
if (-not $ffs.Count) { Say "Firefox wasn't found. Install it from https://www.mozilla.org/firefox and run this again." Red; exit 1 }
$ffs | ForEach-Object { Say (" found: {0} {1}" -f $_.Kind, $_.Version) }
$regular = $ffs | Where-Object Kind -eq 'Firefox' | Select-Object -First 1
$devlike = $ffs | Where-Object { $_.Kind -in 'Developer Edition','Nightly','ESR' } | Select-Object -First 1
$main    = if ($regular) { $regular } else { $ffs[0] }

function Get-XpiVersion($path) {
  try {
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $z = [IO.Compression.ZipFile]::OpenRead($path)
    try {
      $e = $z.Entries | Where-Object FullName -eq 'manifest.json' | Select-Object -First 1
      $r = New-Object IO.StreamReader($e.Open()); $j = $r.ReadToEnd(); $r.Close()
      return ($j | ConvertFrom-Json).version
    } finally { $z.Dispose() }
  } catch { return $null }
}
$SrcVersion = (Get-Content (Join-Path $SrcDir 'manifest.json') -Raw | ConvertFrom-Json).version

# Rebuild the unsigned .xpi from the extension folder so options 2 and 3 always use the current code.
try {
  if (Test-Path $Unsigned) { Remove-Item $Unsigned -Force }
  Add-Type -AssemblyName System.IO.Compression.FileSystem
  $zip = [IO.Compression.ZipFile]::Open($Unsigned, 'Create')
  try {
    Get-ChildItem $SrcDir -Recurse -File | ForEach-Object {
      $rel = $_.FullName.Substring($SrcDir.Length + 1) -replace '\\', '/'
      [IO.Compression.ZipFileExtensions]::CreateEntryFromFile($zip, $_.FullName, $rel) | Out-Null
    }
  } finally { $zip.Dispose() }
} catch { Say "Couldn't rebuild the unsigned add-on file: $($_.Exception.Message)" Yellow }

if (Test-Path $Signed) {
  $sv = Get-XpiVersion $Signed
  if ($sv -ne $SrcVersion) {
    Head "Old signed copy found"
    Say "The saved signed copy is version $sv, but the extension folder is version $SrcVersion." Yellow
    Say "Moving the old copy aside so the new version gets installed."
    Move-Item $Signed ($Signed -replace '\.xpi$', "-old-$sv.xpi") -Force
  }
}

if (Test-Path $Signed) {
  Head "Signed copy found (version $SrcVersion)"
  Open-InFirefox $main.Exe $Signed
  Say $DoneMsg Green
  exit 0
}

Head "How do you want to install?"
Say " [1] Permanent, regular Firefox  (recommended; signs it free with Mozilla, one-time, about 5 min)"
if ($devlike) { Say (" [2] Permanent, {0}  (no signing needed)" -f $devlike.Kind) }
Say " [3] Quick test, any Firefox  (removed when Firefox restarts)"
$choice = Read-Host "Choose 1, $(if ($devlike) {'2, '})or 3"

switch ($choice) {
  '1' { $x = Sign-Extension; if ($x -is [string] -and (Test-Path $x)) { Open-InFirefox $main.Exe $x; Say $DoneMsg Green } else { Say "Not installed. Fix the problem above, then run Install.bat again." Yellow } }
  '2' { if ($devlike) { Install-Unsigned $devlike } else { Say "Developer Edition / Nightly / ESR not found." Red } }
  '3' { Install-Temporary $main }
  default { Say "Nothing chosen." }
}
