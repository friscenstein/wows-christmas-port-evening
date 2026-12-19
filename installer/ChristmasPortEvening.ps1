# Christmas Port - Late Evening : installer / uninstaller for World of Warships
# Run via Install.bat (double-click). Windows PowerShell 5.1 compatible.

$ErrorActionPreference = 'Stop'
$ModName   = 'Christmas Port - Late Evening'
$Here      = Split-Path -Parent $MyInvocation.MyCommand.Path
$FilesRoot = Join-Path $Here 'files'
$BakSuffix = '.christmasport-backup'

# Components: name -> relative files under files\ (paths relative to bin\<build>\)
$Components = [ordered]@{
    'Evening lighting' = @('res_mods\spaces\Dock_NewYear2027\space.ubersettings')
    'Town fill lights' = @(1..4 | ForEach-Object {
        "res_mods\content\prefabs\Dock_NewYear2027\d_NewYear2027_garlandTree\d_NewYear2027_garlandTree$_.prefab" })
}

function Write-Title($t) { Write-Host ''; Write-Host "== $t ==" -ForegroundColor Cyan }

function Test-GameDir($p) {
    if (-not $p) { return $false }
    return (Test-Path (Join-Path $p 'WorldOfWarships.exe')) -and (Test-Path (Join-Path $p 'bin'))
}

function Find-GameDirs {
    $found = New-Object System.Collections.Generic.List[string]
    $add = { param($p) if ($p -and (Test-GameDir $p)) {
                $full = (Resolve-Path $p).Path.TrimEnd('\')
                if (-not ($found -contains $full)) { $found.Add($full) } } }

    # Steam: every library listed in libraryfolders.vdf
    $steamRoots = @()
    foreach ($k in 'HKCU:\Software\Valve\Steam', 'HKLM:\SOFTWARE\WOW6432Node\Valve\Steam', 'HKLM:\SOFTWARE\Valve\Steam') {
        try { $v = Get-ItemProperty $k -ErrorAction Stop
              if ($v.SteamPath)   { $steamRoots += $v.SteamPath }
              if ($v.InstallPath) { $steamRoots += $v.InstallPath } } catch {}
    }
    foreach ($root in ($steamRoots | Select-Object -Unique)) {
        $root = $root -replace '/', '\'
        & $add (Join-Path $root 'steamapps\common\World of Warships')
        $vdf = Join-Path $root 'steamapps\libraryfolders.vdf'
        if (Test-Path $vdf) {
            foreach ($m in [regex]::Matches((Get-Content $vdf -Raw), '"path"\s+"([^"]+)"')) {
                $lib = $m.Groups[1].Value -replace '\\\\', '\'
                & $add (Join-Path $lib 'steamapps\common\World of Warships')
            }
        }
    }
    # Wargaming Game Center
    $wgc = Join-Path $env:ProgramData 'Wargaming.net\GameCenter\preferences.xml'
    if (Test-Path $wgc) {
        foreach ($m in [regex]::Matches((Get-Content $wgc -Raw), '<working_dir>([^<]+)</working_dir>')) {
            & $add $m.Groups[1].Value.Trim()
        }
    }
    # Common folders on every drive
    foreach ($d in (Get-PSDrive -PSProvider FileSystem | Where-Object { $_.Free -ne $null })) {
        foreach ($rel in 'Games\World_of_Warships', 'World_of_Warships', 'Wargaming.net\World_of_Warships',
                         'Program Files (x86)\Steam\steamapps\common\World of Warships',
                         'SteamLibrary\steamapps\common\World of Warships') {
            & $add (Join-Path $d.Root $rel)
        }
    }
    return ,$found
}

function Get-GameDir {
    Write-Title 'Locate World of Warships'
    $dirs = Find-GameDirs
    if ($dirs.Count -gt 0) {
        Write-Host 'Found these installs:'
        for ($i = 0; $i -lt $dirs.Count; $i++) {
            $tag = ''; if ($dirs[$i] -match '_PT$|_PT\\?$') { $tag = '  (Public Test)' }
            Write-Host ("  [{0}] {1}{2}" -f ($i + 1), $dirs[$i], $tag)
        }
        Write-Host '  [M] Enter a different folder manually'
        $ans = Read-Host 'Choose'
        if ($ans -match '^\d+$' -and [int]$ans -ge 1 -and [int]$ans -le $dirs.Count) { return $dirs[[int]$ans - 1] }
    } else {
        Write-Host 'No install found automatically.' -ForegroundColor Yellow
    }
    while ($true) {
        $p = (Read-Host 'Paste the World of Warships folder (the one containing WorldOfWarships.exe), or Q to quit').Trim('" ')
        if ($p -match '^[Qq]$') { exit 0 }
        if (Test-GameDir $p) { return (Resolve-Path $p).Path.TrimEnd('\') }
        Write-Host '  That folder does not contain WorldOfWarships.exe and a bin folder. Try again.' -ForegroundColor Yellow
    }
}

function Get-BuildDir($game) {
    $b = Get-ChildItem (Join-Path $game 'bin') -Directory |
         Where-Object { $_.Name -match '^\d+$' -and (Test-Path (Join-Path $_.FullName 'idx')) } |
         Sort-Object { [int64]$_.Name } -Descending | Select-Object -First 1
    if (-not $b) { throw "No game build folder found under $game\bin" }
    return $b.FullName
}

function Get-Targets($game) {
    # bin\<latest build>  +  Aslain Custom_mods (so a modpack reinstall keeps the mod)
    $t = @(Get-BuildDir $game)
    $aslain = Join-Path $game 'Aslain_Modpack\Custom_mods'
    if (Test-Path $aslain) { $t += $aslain }
    return $t
}

# SHA-256 of every file any released version of this mod has installed (see known_hashes.txt).
# Lets an upgrade replace old-version files without backing them up, and lets uninstall remove them.
$KnownFile = Join-Path $Here 'known_hashes.txt'
$Known = @()
if (Test-Path $KnownFile) { $Known = @(Get-Content $KnownFile | Where-Object { $_ -match '\S' } | ForEach-Object { $_.Trim() }) }
function Test-OurFile($p) { return ($Known -contains (Get-Hash $p)) }

function Get-Hash($p) {
    $sha = [System.Security.Cryptography.SHA256]::Create()
    try { [BitConverter]::ToString($sha.ComputeHash([System.IO.File]::ReadAllBytes($p))) } finally { $sha.Dispose() }
}

function Install-Mod($game) {
    Write-Title 'Install'
    $chosen = @('Evening lighting')
    $a = Read-Host 'Also install the town fill lights (soft extra lighting over the village)? [Y/n]'
    if ($a -notmatch '^[Nn]') { $chosen += 'Town fill lights' }

    foreach ($target in (Get-Targets $game)) {
        Write-Host "-> $target"
        foreach ($c in $chosen) {
            foreach ($rel in $Components[$c]) {
                $src = Join-Path $FilesRoot $rel
                $dst = Join-Path $target $rel
                New-Item -ItemType Directory -Force -Path (Split-Path $dst) | Out-Null
                if ((Test-Path $dst) -and -not (Test-Path ($dst + $BakSuffix)) -and -not (Test-OurFile $dst) -and ((Get-Hash $dst) -ne (Get-Hash $src))) {
                    Copy-Item $dst ($dst + $BakSuffix)   # someone else's file: keep it for uninstall
                    Write-Host "   backed up existing $rel" -ForegroundColor DarkYellow
                }
                Copy-Item $src $dst -Force
                Write-Host "   + $rel"
            }
        }
    }
    Write-Host ''
    Write-Host "Installed. Restart World of Warships and select the Christmas port." -ForegroundColor Green
    Write-Host 'After a game update, run this again (Aslain modpack users: it is re-applied automatically).'
}

function Remove-EmptyDirs($start, $stop) {
    $d = $start
    while ($d -and ($d.Length -gt $stop.Length) -and (Test-Path $d) -and -not (Get-ChildItem $d -Force)) {
        Remove-Item $d; $d = Split-Path $d
    }
}

function Uninstall-Mod($game) {
    Write-Title 'Uninstall'
    $targets = @(Get-ChildItem (Join-Path $game 'bin') -Directory | ForEach-Object FullName)
    $aslain = Join-Path $game 'Aslain_Modpack\Custom_mods'
    if (Test-Path $aslain) { $targets += $aslain }
    $removed = 0
    foreach ($target in $targets) {
        foreach ($rel in ($Components.Values | ForEach-Object { $_ })) {
            $dst = Join-Path $target $rel
            if (-not (Test-Path $dst)) { continue }
            if ((Test-OurFile $dst) -or ((Get-Hash $dst) -eq (Get-Hash (Join-Path $FilesRoot $rel)))) {
                Remove-Item $dst
                if (Test-Path ($dst + $BakSuffix)) { Move-Item ($dst + $BakSuffix) $dst; $what = 'restored original' } else { $what = 'removed' }
                Write-Host "   $what  $dst"
                $removed++
                Remove-EmptyDirs (Split-Path $dst) (Join-Path $target 'res_mods')
            } else {
                Write-Host "   skipped (not this mod's file): $dst" -ForegroundColor DarkYellow
            }
        }
    }
    if ($removed) { Write-Host "Uninstalled ($removed files). Restart the game." -ForegroundColor Green }
    else { Write-Host 'Nothing of this mod was found.' -ForegroundColor Yellow }
}

# ---- main ----
try {
    Write-Host "$ModName" -ForegroundColor Cyan
    Write-Host 'Client-side visual mod: only you see it.'
    if (Get-Process WorldOfWarships* -ErrorAction SilentlyContinue) {
        Write-Host 'Note: World of Warships is running. Changes apply after you restart it.' -ForegroundColor Yellow
    }
    $game = Get-GameDir
    Write-Host "Using: $game"
    Write-Title 'What would you like to do?'
    Write-Host '  [1] Install'
    Write-Host '  [2] Uninstall'
    Write-Host '  [Q] Quit'
    switch -Regex (Read-Host 'Choose') {
        '^1$' { Install-Mod $game }
        '^2$' { Uninstall-Mod $game }
        default { Write-Host 'Nothing changed.' }
    }
} catch {
    Write-Host "Error: $($_.Exception.Message)" -ForegroundColor Red
}
Write-Host ''
Read-Host 'Press Enter to close' | Out-Null
