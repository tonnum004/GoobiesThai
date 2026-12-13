# Goobies Thai installer: copies zzz_GoobiesThai_P.pak into the Paks folder of both
# Goobies builds (DX11 and Vulkan). Run via Install.bat / Uninstall.bat.
param(
    [switch]$Uninstall,
    [string]$GameDir,   # skip auto-detect (also used for testing)
    [switch]$Quiet      # print instead of message boxes (for testing)
)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms

$PakName = 'zzz_GoobiesThai_P.pak'
$Builds = 'Goobies_DX11', 'Goobies_Vulkan'

function Say($text, $icon = 'Information') {
    if ($Quiet) { Write-Output "[$icon] $text"; return }
    [void][System.Windows.Forms.MessageBox]::Show($text, 'Goobies ภาษาไทย', 'OK', $icon)
}

function Test-Game($dir) {
    $dir -and ($Builds | Where-Object { Test-Path (Join-Path $dir "$_\Shooter\Content\Paks") })
}

function Find-Game {
    $steam = (Get-ItemProperty 'HKCU:\Software\Valve\Steam' -ErrorAction SilentlyContinue).SteamPath
    $libs = @()
    if ($steam) {
        $libs += $steam
        $vdf = Join-Path $steam 'steamapps\libraryfolders.vdf'
        if (Test-Path $vdf) {
            $libs += Select-String -Path $vdf -Pattern '"path"\s+"([^"]+)"' |
                ForEach-Object { $_.Matches[0].Groups[1].Value -replace '\\\\', '\' }
        }
    }
    $libs += "${env:ProgramFiles(x86)}\Steam"
    foreach ($lib in $libs | Select-Object -Unique) {
        $p = Join-Path $lib 'steamapps\common\Goobies'
        if (Test-Game $p) { return $p }
    }
    return $null
}

try {
    if (Get-Process Goobies_DX11, Goobies_Vulkan, Shooter-Win64-Shipping -ErrorAction SilentlyContinue) {
        Say 'กรุณาปิดเกม Goobies ก่อน แล้วรันตัวติดตั้งอีกครั้ง' 'Warning'
        exit 1
    }

    if (-not $GameDir) { $GameDir = Find-Game }
    if (-not $GameDir) {
        $dlg = New-Object System.Windows.Forms.FolderBrowserDialog
        $dlg.Description = 'หาโฟลเดอร์เกม Goobies ไม่เจอ กรุณาเลือกโฟลเดอร์ Goobies (ที่มีโฟลเดอร์ Goobies_DX11)'
        if ($dlg.ShowDialog() -ne 'OK') { exit 1 }
        $GameDir = $dlg.SelectedPath
    }
    if (-not (Test-Game $GameDir)) {
        Say "ไม่พบเกม Goobies ใน:`n$GameDir" 'Error'
        exit 1
    }

    $done = @()
    foreach ($b in $Builds) {
        $paks = Join-Path $GameDir "$b\Shooter\Content\Paks"
        if (-not (Test-Path $paks)) { continue }
        $target = Join-Path $paks $PakName
        if ($Uninstall) {
            if (Test-Path $target) { Remove-Item $target -Force; $done += $b }
        } else {
            Copy-Item (Join-Path $PSScriptRoot $PakName) $target -Force
            $done += $b
        }
    }

    if ($Uninstall) {
        if ($done) { Say "ลบภาษาไทยแล้ว ($($done -join ', '))" } else { Say 'ไม่ได้ติดตั้งภาษาไทยไว้' }
    } else {
        Say ("ติดตั้งภาษาไทยเสร็จแล้ว ($($done -join ', '))`n`n" +
             "เปิดเกมได้เลย ในเมนูตั้งค่าให้เลือกภาษา English ไว้ (mod แทนที่ภาษาอังกฤษด้วยภาษาไทย)")
    }
} catch {
    Say "ติดตั้งไม่สำเร็จ:`n$($_.Exception.Message)" 'Error'
    exit 1
}
