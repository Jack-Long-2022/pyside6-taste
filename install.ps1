# PySide6 Taste - install for Codex / Claude Code on Windows
param(
    [ValidateSet("codex", "claude", "both")]
    [string]$Target = "codex"
)

$ErrorActionPreference = "Stop"
$repo = "https://github.com/Jack-Long-2022/pyside6-taste.git"
$tmp = Join-Path $env:TEMP ("pyside6-taste-" + [guid]::NewGuid().ToString("N").Substring(0, 8))

Write-Host "Downloading skill..."
git clone --depth 1 $repo $tmp
if (-not (Test-Path "$tmp\skills\pyside6-taste\SKILL.md")) {
    throw "Download failed: SKILL.md not found. Check git/network and retry."
}

$destinations = @()
if ($Target -eq "codex" -or $Target -eq "both") {
    $destinations += Join-Path $env:USERPROFILE ".agents\skills\pyside6-taste"
}
if ($Target -eq "claude" -or $Target -eq "both") {
    $destinations += Join-Path $env:USERPROFILE ".claude\skills\pyside6-taste"
}

foreach ($dst in $destinations) {
    New-Item -ItemType Directory -Force -Path (Split-Path $dst) | Out-Null
    if (Test-Path $dst) { Remove-Item -Recurse -Force $dst }
    Copy-Item -Recurse -Force "$tmp\skills\pyside6-taste" $dst
    Write-Host "Installed: $dst"
}

Remove-Item -Recurse -Force $tmp
Write-Host "Done. Restart your agent and run /skills to verify."
