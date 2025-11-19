# Fix Git PATH Issue
# This script adds Git's bin directory to PATH so DLLs can be found

Write-Host "=== Fixing Git PATH Issue ===" -ForegroundColor Cyan
Write-Host ""

$gitPath = Get-Command git -ErrorAction SilentlyContinue
if (-not $gitPath) {
    Write-Host "ERROR: Git not found!" -ForegroundColor Red
    exit 1
}

$gitExePath = $gitPath.Source
$gitDir = Split-Path (Split-Path $gitExePath)
$gitBinPath = Join-Path $gitDir "mingw64\bin"
$gitCmdPath = Join-Path $gitDir "cmd"

Write-Host "Git executable: $gitExePath" -ForegroundColor Gray
Write-Host "Git directory: $gitDir" -ForegroundColor Gray
Write-Host "Git bin path: $gitBinPath" -ForegroundColor Gray
Write-Host ""

# Check if bin directory exists
if (-not (Test-Path $gitBinPath)) {
    Write-Host "ERROR: Git bin directory not found at: $gitBinPath" -ForegroundColor Red
    Write-Host "This Git installation may be incomplete." -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Solutions:" -ForegroundColor Yellow
    Write-Host "1. Reinstall Git for Windows from https://git-scm.com/download/win" -ForegroundColor Cyan
    Write-Host "2. Use a different Git installation" -ForegroundColor Cyan
    Write-Host "3. Use GitHub Desktop instead" -ForegroundColor Cyan
    exit 1
}

# Check if DLL exists
$dllPath = Join-Path $gitBinPath "libpcre2-8-0.dll"
if (-not (Test-Path $dllPath)) {
    Write-Host "WARNING: libpcre2-8-0.dll not found at: $dllPath" -ForegroundColor Yellow
    Write-Host "Searching for DLL..." -ForegroundColor Yellow
    
    $foundDll = Get-ChildItem $gitDir -Recurse -Filter "libpcre2-8-0.dll" -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($foundDll) {
        Write-Host "Found DLL at: $($foundDll.FullName)" -ForegroundColor Green
        $gitBinPath = Split-Path $foundDll.FullName
    } else {
        Write-Host "ERROR: DLL not found anywhere in Git installation!" -ForegroundColor Red
        Write-Host "Git installation appears to be corrupted." -ForegroundColor Yellow
        exit 1
    }
} else {
    Write-Host "DLL found at: $dllPath" -ForegroundColor Green
}

Write-Host ""
Write-Host "Adding Git paths to current session..." -ForegroundColor Yellow

# Add to current session PATH
$env:PATH = "$gitBinPath;$gitCmdPath;$env:PATH"

Write-Host "Updated PATH for this session" -ForegroundColor Green
Write-Host ""

# Test git
Write-Host "Testing git..." -ForegroundColor Yellow
$testResult = & git --version 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "SUCCESS! Git is now working!" -ForegroundColor Green
    Write-Host "Git version: $testResult" -ForegroundColor Gray
    Write-Host ""
    Write-Host "Now you can run:" -ForegroundColor Cyan
    Write-Host "  git init" -ForegroundColor White
    Write-Host "  git add ." -ForegroundColor White
    Write-Host "  git commit -m 'Initial commit'" -ForegroundColor White
    Write-Host "  git remote add origin https://github.com/Nemeca99/Simulacra_rancher.git" -ForegroundColor White
    Write-Host "  git branch -M main" -ForegroundColor White
    Write-Host "  git push -u origin main" -ForegroundColor White
} else {
    Write-Host "ERROR: Git still not working after PATH fix" -ForegroundColor Red
    Write-Host "Output: $testResult" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "You may need to:" -ForegroundColor Yellow
    Write-Host "1. Reinstall Git for Windows" -ForegroundColor Cyan
    Write-Host "2. Use GitHub Desktop instead" -ForegroundColor Cyan
}

Write-Host ""

