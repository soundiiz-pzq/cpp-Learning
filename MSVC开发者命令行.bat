@echo off
REM ------------------------------------------------------------------
REM  Open a cmd window with MSVC x64 (VS 2022 Build Tools) ready.
REM  Type:  cl             -> show compiler version
REM         cl hello.cpp   -> compile one file
REM  Keep this file ASCII-only and CRLF.
REM ------------------------------------------------------------------
chcp 65001 >nul
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat"
if errorlevel 1 (
    echo [ERROR] vcvars64.bat failed. Is VS Build Tools installed?
    pause
    exit /b 1
)
cd /d "%~dp0"
echo.
echo MSVC x64 environment ready. Current folder: %CD%
echo Type "cl" to check the compiler, "exit" to close.
echo.
cmd /k
