# Git Push Script for Simulacra Rancher
# Run this script to push to GitHub

Write-Host "=== Simulacra Rancher Git Push Script ===" -ForegroundColor Cyan
Write-Host ""

# Check if git is available
$gitPath = Get-Command git -ErrorAction SilentlyContinue
if (-not $gitPath) {
    Write-Host "ERROR: Git not found in PATH!" -ForegroundColor Red
    Write-Host "Please install Git or add it to your PATH" -ForegroundColor Yellow
    exit 1
}

Write-Host "Git found: $($gitPath.Source)" -ForegroundColor Green
Write-Host ""

# Initialize repo if needed
if (-not (Test-Path .git\config)) {
    # Remove incomplete .git directory if it exists
    if (Test-Path .git) {
        Write-Host "Removing incomplete .git directory..." -ForegroundColor Yellow
        Remove-Item -Recurse -Force .git -ErrorAction SilentlyContinue
    }
    
    Write-Host "Initializing git repository..." -ForegroundColor Yellow
    $initResult = & git init 2>&1
    $initOutput = $initResult | Out-String
    
    if (Test-Path .git\config) {
        Write-Host "Git repository initialized successfully" -ForegroundColor Green
        if ($initOutput) { Write-Host $initOutput.Trim() -ForegroundColor Gray }
    } else {
        Write-Host "ERROR: Failed to initialize git repository!" -ForegroundColor Red
        Write-Host "Git output: $initOutput" -ForegroundColor Yellow
        Write-Host ""
        Write-Host "Trying alternative method..." -ForegroundColor Yellow
        # Try with full path
        $gitExe = Get-Command git | Select-Object -ExpandProperty Source
        $altResult = & $gitExe init 2>&1
        if (Test-Path .git\config) {
            Write-Host "Git repository initialized (alternative method)" -ForegroundColor Green
        } else {
            Write-Host "ERROR: Still failed. Please run 'git init' manually." -ForegroundColor Red
            exit 1
        }
    }
} else {
    Write-Host "Git repository already exists" -ForegroundColor Green
}
Write-Host ""

# Configure user if needed
Write-Host "Checking git configuration..." -ForegroundColor Yellow
$userName = git config user.name
$userEmail = git config user.email

if (-not $userName) {
    Write-Host "Git user.name not set. Setting to 'Nemeca99'..." -ForegroundColor Yellow
    git config user.name "Nemeca99"
}

if (-not $userEmail) {
    Write-Host "Git user.email not set. Setting to 'nemeca99@users.noreply.github.com'..." -ForegroundColor Yellow
    git config user.email "nemeca99@users.noreply.github.com"
}

Write-Host "Git user: $userName <$userEmail>" -ForegroundColor Green
Write-Host ""

# Add all files
Write-Host "Adding files to git..." -ForegroundColor Yellow
git add .
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Failed to add files!" -ForegroundColor Red
    exit 1
}
Write-Host "Files added" -ForegroundColor Green
Write-Host ""

# Check if there are changes to commit
$status = git status --porcelain
if ([string]::IsNullOrWhiteSpace($status)) {
    Write-Host "No changes to commit" -ForegroundColor Yellow
} else {
    Write-Host "Committing changes..." -ForegroundColor Yellow
    git commit -m "Initial commit: Simulacra Rancher v2.1.0 - Phase 1-2 Complete + Research Overhaul (Phases A-D)"
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: Failed to commit!" -ForegroundColor Red
        exit 1
    }
    Write-Host "Changes committed" -ForegroundColor Green
}
Write-Host ""

# Add remote if needed
$remote = git remote get-url origin -ErrorAction SilentlyContinue
if (-not $remote) {
    Write-Host "Adding remote 'origin'..." -ForegroundColor Yellow
    git remote add origin https://github.com/Nemeca99/Simulacra_rancher.git
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: Failed to add remote!" -ForegroundColor Red
        exit 1
    }
    Write-Host "Remote added" -ForegroundColor Green
} else {
    Write-Host "Remote 'origin' already exists: $remote" -ForegroundColor Green
}
Write-Host ""

# Set main branch
Write-Host "Setting branch to 'main'..." -ForegroundColor Yellow
git branch -M main
if ($LASTEXITCODE -ne 0) {
    Write-Host "WARNING: Failed to rename branch (might already be 'main')" -ForegroundColor Yellow
}
Write-Host ""

# Push to GitHub
Write-Host "Pushing to GitHub..." -ForegroundColor Yellow
Write-Host "NOTE: You may be prompted for credentials" -ForegroundColor Cyan
Write-Host ""

git push -u origin main

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "SUCCESS! Code pushed to GitHub!" -ForegroundColor Green
    Write-Host "Repository: https://github.com/Nemeca99/Simulacra_rancher" -ForegroundColor Cyan
} else {
    Write-Host ""
    Write-Host "ERROR: Push failed!" -ForegroundColor Red
    Write-Host "Common issues:" -ForegroundColor Yellow
    Write-Host "  - Authentication required (use personal access token)" -ForegroundColor Yellow
    Write-Host "  - Repository doesn't exist or you don't have access" -ForegroundColor Yellow
    Write-Host "  - Network issues" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Try running: git push -u origin main" -ForegroundColor Cyan
    exit 1
}

