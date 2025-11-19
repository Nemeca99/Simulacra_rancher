@echo off
echo ========================================
echo Simulacra Rancher Git Setup
echo ========================================
echo.

cd /d "%~dp0"

REM Add Git bin to PATH for this session (fixes missing DLL issue)
set "PATH=D:\AIOS\Systems\Tools\Git\mingw64\bin;D:\AIOS\Systems\Tools\Git\cmd;%PATH%"

echo Step 1: Testing Git...
git --version
if errorlevel 1 (
    echo ERROR: Git not working!
    pause
    exit /b 1
)
echo.

echo Step 2: Initializing repository...
"D:\AIOS\Systems\Tools\Git\cmd\git.exe" init
if errorlevel 1 (
    echo ERROR: git init failed!
    pause
    exit /b 1
)
echo.

echo Step 3: Checking if .git directory was created...
if exist .git\config (
    echo SUCCESS: Repository initialized!
) else (
    echo ERROR: .git\config not found after init!
    pause
    exit /b 1
)
echo.

echo Step 4: Configuring git user...
"D:\AIOS\Systems\Tools\Git\cmd\git.exe" config user.name "Nemeca99"
"D:\AIOS\Systems\Tools\Git\cmd\git.exe" config user.email "nemeca99@users.noreply.github.com"
echo.

echo Step 5: Adding files...
"D:\AIOS\Systems\Tools\Git\cmd\git.exe" add .
echo.

echo Step 6: Committing...
"D:\AIOS\Systems\Tools\Git\cmd\git.exe" commit -m "Initial commit: Simulacra Rancher v2.1.0"
echo.

echo Step 7: Adding remote...
"D:\AIOS\Systems\Tools\Git\cmd\git.exe" remote add origin https://github.com/Nemeca99/Simulacra_rancher.git 2>nul
if errorlevel 1 (
    echo Remote might already exist, continuing...
)
echo.

echo Step 8: Setting branch to main...
"D:\AIOS\Systems\Tools\Git\cmd\git.exe" branch -M main
echo.

echo Step 9: Pushing to GitHub...
echo NOTE: You may be prompted for credentials
"D:\AIOS\Systems\Tools\Git\cmd\git.exe" push -u origin main
echo.

if errorlevel 1 (
    echo.
    echo ERROR: Push failed!
    echo You may need to:
    echo   1. Set up authentication (Personal Access Token)
    echo   2. Check your GitHub credentials
    echo   3. Verify the repository exists and you have access
) else (
    echo.
    echo SUCCESS! Code pushed to GitHub!
    echo Repository: https://github.com/Nemeca99/Simulacra_rancher
)

echo.
pause

