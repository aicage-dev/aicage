$ErrorActionPreference = "Stop"

$repoRoot = git rev-parse --show-toplevel
Set-Location $repoRoot

# YAML
Write-Output "Validate YAML with yamllint"
yamllint --config-file .github/linters/.yamllint .

# Markdown
Write-Output "Validate Markdown with pymarkdown"
pymarkdown --config .github/linters/.pymarkdown.json `
    scan `
    --recurse `
    --exclude "**/.venv*/**" `
    --exclude "./aicage-custom-samples/" `
    --exclude "./aicage-image/" `
    --exclude "./aicage-image-base/" `
    --exclude "./aicage-image-util/" `
    .

# ruff (Python)
Write-Output "Validate Python with ruff"
ruff check .

# pyright (Python)
Write-Output "Validate Python with pyright"
pyright .

Write-Output "Validate no __all__ in Python"
# Ignore generated version metadata from setuptools-scm.
rg -n --glob "*.py" --glob "!src/*/_version.py" "__all__" src
if ($LASTEXITCODE -eq 0) {
    Write-Error "Found __all__ usage in src; remove it to satisfy visibility checks."
    exit 1
}
