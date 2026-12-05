@echo off
REM ------------------------------------------------------------------
REM  Open a cmd window with Qt 5.9.1 + MinGW 5.3 (32bit) on PATH.
REM  Then: qmake / mingw32-make / g++ / designer / windeployqt are ready.
REM  Keep this file ASCII-only and CRLF.
REM ------------------------------------------------------------------
chcp 65001 >nul
set "PATH=D:\Qt5.9.1\5.9.1\mingw53_32\bin;D:\Qt5.9.1\Tools\mingw530_32\bin;%PATH%"
cd /d "%~dp0"
echo.
echo Qt 5.9.1 (mingw53_32) + MinGW 5.3 environment ready.
echo   qmake -v        show Qt version
echo   g++ --version   show compiler version
echo   designer        open Qt Designer
echo Current folder: %CD%
echo.
cmd /k
