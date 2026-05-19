# Push EchoMind backend to GitHub (repo: echomind)
$ErrorActionPreference = "Stop"
$backend = $PSScriptRoot
$log = Join-Path $backend "git_push_result.txt"

function Log($msg) {
    $line = "[$(Get-Date -Format 'HH:mm:ss')] $msg"
    Add-Content -Path $log -Value $line
    Write-Host $line
}

Set-Content -Path $log -Value "EchoMind git push log"
Set-Location $backend

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    Log "ERROR: git not found. Install Git for Windows."
    exit 1
}

if (-not (Test-Path .git)) {
    Log "git init"
    git init | ForEach-Object { Log $_ }
}

Log "git add"
git add -A
git status | ForEach-Object { Log $_ }

$status = git status --porcelain
if ($status) {
    Log "git commit"
    git commit -m "Add EchoMind FastAPI backend MVP"
} else {
    Log "Nothing to commit (already clean)"
}

if (-not (Get-Command gh -ErrorAction SilentlyContinue)) {
    Log "ERROR: GitHub CLI (gh) not found. Install from https://cli.github.com/"
    Log "Or push manually: git remote add origin https://github.com/YOUR_USER/echomind.git"
    exit 1
}

$username = gh api user -q .login 2>&1
if ($LASTEXITCODE -ne 0) {
    Log "ERROR: Not logged in to GitHub. Run: gh auth login"
    exit 1
}
Log "GitHub user: $username"

git remote get-url origin 2>$null | Out-Null
if ($LASTEXITCODE -ne 0) {
    $url = "https://github.com/$username/echomind.git"
    Log "git remote add origin $url"
    git remote add origin $url
}

gh repo view "$username/echomind" 2>$null | Out-Null
if ($LASTEXITCODE -ne 0) {
    Log "Creating repo echomind on GitHub..."
    gh repo create echomind --public --source=. --remote=origin --push
} else {
    Log "Pushing to origin main..."
    git branch -M main
    git push -u origin main
}

$repoUrl = "https://github.com/$username/echomind"
Log "SUCCESS: $repoUrl"
Write-Host "`nDone: $repoUrl" -ForegroundColor Green
