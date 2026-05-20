# Generate SVG and PNG exports from all .mmd files in this folder.
# Requires: npm install -g @mermaid-js/mermaid-cli
#
# Usage (PowerShell):
#   .\diagrams\generate.ps1              # regenerate all
#   .\diagrams\generate.ps1 pipeline     # regenerate one diagram
#
# To allow execution: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned

param(
    [string]$Name = ""
)

$DiagramsDir = $PSScriptRoot
$OutDir = Join-Path $DiagramsDir "dist"
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null

$Theme = if ($env:MERMAID_THEME) { $env:MERMAID_THEME } else { "default" }

function Export-Diagram {
    param([string]$MmdPath)
    $BaseName = [System.IO.Path]::GetFileNameWithoutExtension($MmdPath)
    Write-Host "  -> $BaseName"

    mmdc --input $MmdPath `
         --output (Join-Path $OutDir "$BaseName.svg") `
         --theme $Theme `
         --backgroundColor transparent

    mmdc --input $MmdPath `
         --output (Join-Path $OutDir "$BaseName.png") `
         --theme $Theme `
         --backgroundColor white `
         --scale 2
}

if ($Name -ne "") {
    $mmd = Join-Path $DiagramsDir "$Name.mmd"
    if (-not (Test-Path $mmd)) {
        Write-Error "Not found: $mmd"
        exit 1
    }
    Export-Diagram $mmd
} else {
    Get-ChildItem -Path $DiagramsDir -Filter "*.mmd" | ForEach-Object {
        Export-Diagram $_.FullName
    }
}

Write-Host ""
Write-Host "Outputs written to $OutDir"
