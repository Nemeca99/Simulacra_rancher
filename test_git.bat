@echo off
echo Testing Git...
echo.

cd /d F:\Simulacra

echo Running: git --version
"D:\AIOS\Systems\Tools\Git\cmd\git.exe" --version
echo.

echo Running: git init
"D:\AIOS\Systems\Tools\Git\cmd\git.exe" init
echo.

echo Checking if .git\config exists...
if exist .git\config (
    echo SUCCESS: .git\config exists!
    type .git\config
) else (
    echo ERROR: .git\config does not exist
)
echo.

pause

