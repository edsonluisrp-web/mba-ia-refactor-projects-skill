# Copia a skill refactor-arch (fonte única em skill-src/) para .claude/skills/ dos 3 projetos.
# Uso (na raiz do repositório):  powershell -ExecutionPolicy Bypass -File scripts\install-skill.ps1
$root = Split-Path -Parent $PSScriptRoot
$source = Join-Path $root 'skill-src\refactor-arch'
foreach ($project in 'code-smells-project', 'ecommerce-api-legacy', 'task-manager-api') {
    $dest = Join-Path $root "$project\.claude\skills\refactor-arch"
    New-Item -ItemType Directory -Force -Path $dest | Out-Null
    Copy-Item -Recurse -Force (Join-Path $source '*') $dest
    Write-Host "Skill instalada em $dest"
}
