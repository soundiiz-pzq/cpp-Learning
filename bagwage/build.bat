@echo off
REM ------------------------------------------------------------------
REM  bagwage build helper.  Keep this file ASCII-only and CRLF.
REM  Chinese text here is unsafe: cmd decodes batch files with the OEM
REM  code page (936) and a mangled byte may turn into & or | which
REM  splits the line and can re-invoke this script in a loop.
REM ------------------------------------------------------------------
chcp 65001 >nul
setlocal

REM Toolchain roots. Override with BAGWAGE_QTDIR / BAGWAGE_MINGW on other machines.
if not defined BAGWAGE_QTDIR set "BAGWAGE_QTDIR=D:\Qt5.9.1\5.9.1\mingw53_32"
if not defined BAGWAGE_MINGW set "BAGWAGE_MINGW=D:\Qt5.9.1\Tools\mingw530_32"

REM Put the Qt bin first so we never pick up the Qt 6 DLLs from msys64
set "PATH=%BAGWAGE_QTDIR%\bin;%BAGWAGE_MINGW%\bin;%PATH%"

where qmake.exe >nul 2>nul
if errorlevel 1 (
    echo qmake.exe not found. Point the variables at your Qt 5 kit, e.g.
    echo   set BAGWAGE_QTDIR=C:\Qt\5.9.1\mingw53_32
    echo   set BAGWAGE_MINGW=C:\Qt\Tools\mingw530_32
    exit /b 1
)

cd /d "%~dp0"

if /i "%~1"=="run"   goto run
if /i "%~1"=="test"  goto test
if /i "%~1"=="clean" goto clean

call :build
if errorlevel 1 exit /b 1
echo.
echo Build OK. Next: build.bat run   /   build.bat test
exit /b 0

:run
if not exist bagwage.exe (
    call :build
    if errorlevel 1 exit /b 1
)
"%~dp0bagwage.exe" %2 %3
exit /b %errorlevel%

:test
call :build
if errorlevel 1 exit /b 1
echo.
echo Running self test ...
"%~dp0bagwage.exe" --selftest
if errorlevel 1 (
    echo.
    echo SELF TEST FAILED - see the [FAIL] lines above.
    exit /b 1
)
echo.
echo Self test passed.
exit /b 0

:build
echo [1/2] qmake ...
qmake bagwage.pro
if errorlevel 1 exit /b 1
echo [2/2] mingw32-make ...
mingw32-make -j4
if errorlevel 1 exit /b 1
exit /b 0

:clean
mingw32-make distclean
if exist bagwage.exe del /q bagwage.exe
echo Build artifacts removed ^(bagwage.db kept^).
exit /b 0
