param(
    [Parameter(Mandatory=$true)][string]$Encargo,
    [switch]$SoloDocumental,
    [string]$CodexPath
)
$ErrorActionPreference = 'Stop'
if (-not $CodexPath) {
    $CodexPath = (Get-Command codex -ErrorAction Stop).Source
}
$candidateRoot = $PSScriptRoot
$candidateProfile = (Join-Path $candidateRoot '.codex/agents/dibujante-bocetos.toml').Replace('\','/')
$configOverride = 'agents.dibujante-bocetos.config_file="' + $candidateProfile + '"'
$request = 'Usa nativamente dibujante-bocetos de este entorno candidato. Antes de trabajar confirma que recibiste 1.1.0-rc.1 / DB-EVOLVED-RC1; si recibiste otro perfil, informa y detente. Encargo: ' + $Encargo
if ($SoloDocumental) {
    $request = 'Solo comprobación documental. No generar imágenes. ' + $request
}
# Override only for this process. No global/project config, trust, model or permissions changed.
& $CodexPath -C $candidateRoot -c $configOverride $request
if ($LASTEXITCODE -ne 0) { throw "Codex terminó con código $LASTEXITCODE" }
