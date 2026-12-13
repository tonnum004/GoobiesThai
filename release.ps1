# Builds the Thai font + mod pak and packs dist\GoobiesThai-v<version>.zip for GitHub Releases.
# Needs Python with fontTools, and Game_en_original.locres (the game's en\Game.locres) in this folder.
param([string]$Version = '1.0.0')

$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot

if (-not (Test-Path "$root\Game_en_original.locres")) { throw 'Game_en_original.locres not found (see README > Build)' }
python "$root\make_thai_font.py"
if ($LASTEXITCODE) { throw 'font build failed' }
python "$root\make_mod.py"
if ($LASTEXITCODE) { throw 'mod build failed' }

$stage = "$root\dist\GoobiesThai"
Remove-Item "$root\dist" -Recurse -Force -ErrorAction SilentlyContinue
New-Item -ItemType Directory $stage -Force | Out-Null
Copy-Item "$root\installer\*", "$root\mod\zzz_GoobiesThai_P.pak", "$root\OFL.txt" $stage
Compress-Archive $stage "$root\dist\GoobiesThai-v$Version.zip"
Write-Host "dist\GoobiesThai-v$Version.zip"
