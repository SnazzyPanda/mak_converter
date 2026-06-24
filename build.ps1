#!/usr/bin/env pwsh
# Build mak_converter.exe — run from the project root with the venv active.
Set-Location $PSScriptRoot

Write-Host "Building mak_converter.exe..."
& "$PSScriptRoot\.venv\Scripts\python.exe" -m PyInstaller mak_converter.spec --clean --noconfirm

if ($LASTEXITCODE -eq 0) {
    $size = [math]::Round((Get-Item "$PSScriptRoot\dist\mak_converter.exe").Length / 1MB, 1)
    Write-Host "Done: dist\mak_converter.exe ($size MB)"
} else {
    Write-Error "PyInstaller exited with code $LASTEXITCODE"
    exit $LASTEXITCODE
}
