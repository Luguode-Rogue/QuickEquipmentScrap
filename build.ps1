$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
& "$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe" build.py
if ($LASTEXITCODE) { throw 'QuickEquipmentScrap build failed' }
