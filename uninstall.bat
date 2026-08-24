@echo off
chcp 65001 >nul 2>&1
title PyDevHelper - Uninstall
echo ============================================
echo   PyDevHelper - Uninstall
echo ============================================
echo.

if exist "%USERPROFILE%\Desktop\PyDevHelper.lnk" (
    del "%USERPROFILE%\Desktop\PyDevHelper.lnk" 2>nul
    echo [OK] Desktop shortcut removed
)
if exist "%APPDATA%\Microsoft\Windows\Start Menu\Programs\PyDevHelper.lnk" (
    del "%APPDATA%\Microsoft\Windows\Start Menu\Programs\PyDevHelper.lnk" 2>nul
    echo [OK] Start Menu shortcut removed
)

echo.
echo To fully remove, delete this folder manually:
echo   %~dp0
echo.
pause
