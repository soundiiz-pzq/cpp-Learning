@echo off
REM ------------------------------------------------------------------
REM  Compile ONE .cpp file with MSVC x64 (VS 2022 Build Tools).
REM  使用方法：msvc-build.bat "C:\path\to\file.cpp"
REM  输出位置：..\build-msvc\<文件名>.exe
REM  保持此文件为纯ASCII，并使用CRLF换行。
REM ------------------------------------------------------------------
setlocal
chcp 65001 >nul
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul
if errorlevel 1 (
    echo [ERROR] vcvars64.bat 失败。VS Build Tools 是否已安装？
    exit /b 1
)

set "OUT=%~dp0..\build-msvc"
if not exist "%OUT%" mkdir "%OUT%"

if "%~1"=="" (
    echo 使用方法：msvc-build.bat "路径\到\文件.cpp"
    exit /b 1
)

cl /nologo /utf-8 /EHsc /std:c++17 /W3 /Fe:"%OUT%\%~n1.exe" /Fo:"%OUT%\\" "%~f1"
if errorlevel 1 (
    echo.
    echo [FAILED] 编译出错，请查看以上信息。
    exit /b 1
)
echo.
echo [OK] %OUT%\%~n1.exe
exit /b 0
