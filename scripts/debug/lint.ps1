$ErrorActionPreference = "Stop"

$repoRoot = git rev-parse --show-toplevel
Set-Location $repoRoot

# YAML
echo "Validate YAML with yamllint"
yamllint --config-file .github/linters/.yamllint .

# Markdown
echo "Validate Markdown with pymarkdown"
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
echo "Validate Python with ruff"
ruff check .

# pyright (Python)
echo "Validate Python with pyright"
pyright .

echo "Validate no __all__ in Python"
# Ignore generated version metadata from setuptools-scm.
rg -n --glob "*.py" --glob "!src/*/_version.py" "__all__" src
if ($LASTEXITCODE -eq 0) {
  Write-Error "Found __all__ usage in src; remove it to satisfy visibility checks."
  exit 1
}
