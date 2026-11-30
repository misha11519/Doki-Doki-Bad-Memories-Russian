@echo off
chcp 65001 >nul
setlocal EnableExtensions DisableDelayedExpansion
cd /d "%~dp0"
title Bad Memories - Russian Localization Installer

set "PKG_DIR=%~dp0"
if "%PKG_DIR:~-1%"=="\" set "PKG_DIR=%PKG_DIR:~0,-1%"
set "SRC_CACHE=%PKG_DIR%\bad_memories_ru_cache.json"
set "SRC_SCRIPT=%PKG_DIR%\zz_bm_json_language.rpy"
set "SRC_FONTS=%PKG_DIR%\00_ru_fonts.rpy"

echo.
echo ============================================================
echo   BAD MEMORIES - RUSSIAN LOCALIZATION INSTALLER
echo ============================================================
echo.

if not exist "%SRC_CACHE%" (
  echo [ERROR] bad_memories_ru_cache.json is missing from this folder.
  goto :error
)
if not exist "%SRC_SCRIPT%" (
  echo [ERROR] zz_bm_json_language.rpy is missing from this folder.
  goto :error
)
if not exist "%SRC_FONTS%" (
  echo [ERROR] 00_ru_fonts.rpy is missing from this folder.
  goto :error
)

set "TARGET_DIR="
if exist "%PKG_DIR%\game\" set "TARGET_DIR=%PKG_DIR%"
if not defined TARGET_DIR (
  for %%I in ("%PKG_DIR%\..") do if exist "%%~fI\game\" set "TARGET_DIR=%%~fI"
)
if not defined TARGET_DIR goto :ask_path

goto :target_found

:ask_path
echo Could not auto-detect the game folder.
echo Enter the folder that contains DDLC.exe and the game subfolder.
set "USER_INPUT="
set /p "USER_INPUT=> "
set "USER_INPUT=%USER_INPUT:"=%"
if not defined USER_INPUT goto :ask_path
if not exist "%USER_INPUT%\game\" (
  echo [ERROR] This folder does not contain a game subfolder.
  goto :ask_path
)
set "TARGET_DIR=%USER_INPUT%"

:target_found
set "GAME_DIR=%TARGET_DIR%\game"
set "FONTS_DIR=%GAME_DIR%\fonts"
set "DST_CACHE=%TARGET_DIR%\bad_memories_ru_cache.json"
set "DST_SCRIPT=%GAME_DIR%\zz_bm_json_language.rpy"
set "DST_SCRIPT_RPYC=%GAME_DIR%\zz_bm_json_language.rpyc"
set "DST_FONTS=%GAME_DIR%\00_ru_fonts.rpy"
set "DST_FONTS_RPYC=%GAME_DIR%\00_ru_fonts.rpyc"

echo.
echo Game folder: "%TARGET_DIR%"
echo.

echo Installing JSON cache...
if /i not "%SRC_CACHE%"=="%DST_CACHE%" (
  copy /y "%SRC_CACHE%" "%DST_CACHE%" >nul
  if errorlevel 1 goto :error
)

echo Installing Ren'Py scripts...
copy /y "%SRC_SCRIPT%" "%DST_SCRIPT%" >nul
if errorlevel 1 goto :error
copy /y "%SRC_FONTS%" "%DST_FONTS%" >nul
if errorlevel 1 goto :error

if not exist "%FONTS_DIR%\" mkdir "%FONTS_DIR%" >nul 2>&1
if exist "%WINDIR%\Fonts\segoeui.ttf" (
  copy /y "%WINDIR%\Fonts\segoeui.ttf" "%FONTS_DIR%\ru_ui.ttf" >nul
) else if exist "%WINDIR%\Fonts\arial.ttf" (
  copy /y "%WINDIR%\Fonts\arial.ttf" "%FONTS_DIR%\ru_ui.ttf" >nul
)
if exist "%WINDIR%\Fonts\segoeuib.ttf" (
  copy /y "%WINDIR%\Fonts\segoeuib.ttf" "%FONTS_DIR%\ru_bold.ttf" >nul
) else if exist "%WINDIR%\Fonts\arialbd.ttf" (
  copy /y "%WINDIR%\Fonts\arialbd.ttf" "%FONTS_DIR%\ru_bold.ttf" >nul
)
if exist "%WINDIR%\Fonts\comic.ttf" copy /y "%WINDIR%\Fonts\comic.ttf" "%FONTS_DIR%\ru_hand.ttf" >nul

if exist "%DST_SCRIPT_RPYC%" del /f /q "%DST_SCRIPT_RPYC%" >nul 2>&1
if exist "%DST_FONTS_RPYC%" del /f /q "%DST_FONTS_RPYC%" >nul 2>&1
if exist "%GAME_DIR%\cache\screens.rpyb" del /f /q "%GAME_DIR%\cache\screens.rpyb" >nul 2>&1
if exist "%TARGET_DIR%\BM_RUSSIAN_RUNTIME_STATUS.txt" del /f /q "%TARGET_DIR%\BM_RUSSIAN_RUNTIME_STATUS.txt" >nul 2>&1
if exist "%TARGET_DIR%\BM_RUSSIAN_INSTALL_INFO.txt" del /f /q "%TARGET_DIR%\BM_RUSSIAN_INSTALL_INFO.txt" >nul 2>&1

echo.
echo [OK] Russian localization installed.
echo.
echo ============================================================
echo   INSTALLATION COMPLETE - START DDLC.exe
echo ============================================================
echo.
pause
exit /b 0

:error
echo.
echo [ERROR] Installation did not complete. Check that the game is closed
echo and that the entire ZIP archive was extracted before running this file.
echo.
pause
exit /b 1
