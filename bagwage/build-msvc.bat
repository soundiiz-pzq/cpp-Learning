@echo off
REM ------------------------------------------------------------------
REM  bagwage MSVC build helper.  Keep this file ASCII-only and CRLF.
REM
REM  Qt kit   : Qt 5.9.1 msvc2015_64  (D:\Qt5.9.1\5.9.1\msvc2015_64)
REM  Compiler : the newest MSVC found by vswhere (VS 2015 .. 2022).
REM             MSVC 2015-2022 are binary compatible, so a Qt build
REM             made for MSVC 2015 links fine with a newer cl.exe.
REM  Output   : .msvc-build\bagwage.exe   (shadow build, tree stays clean)
REM
REM  Usage: build-msvc.bat [run|test|clean|package]
REM ------------------------------------------------------------------

REM Toolchain roots. Override with BAGWAGE_QT_MSVC / BAGWAGE_VCVARS.
if not defined BAGWAGE_QT_MSVC set "BAGWAGE_QT_MSVC=D:\Qt5.9.1\5.9.1\msvc2015_64"
set "QMAKE=%BAGWAGE_QT_MSVC%\bin\qmake.exe"

if not exist "%QMAKE%" (
    echo Qt MSVC kit not found: "%BAGWAGE_QT_MSVC%"
    echo Point BAGWAGE_QT_MSVC at a Qt built for MSVC, e.g.
    echo   set BAGWAGE_QT_MSVC=C:\Qt\5.9.1\msvc2015_64
    exit /b 1
)

REM Locate vcvars64.bat. BAGWAGE_VCVARS wins if the caller set it.
if defined BAGWAGE_VCVARS goto have_vcvars
set "VSWHERE=%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe"
if not exist "%VSWHERE%" goto no_vs
REM vswhere output goes through a file: its path contains (x86) and a
REM "for /f in (`...`)" with parentheses inside is easy to break.
"%VSWHERE%" -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath > "%TEMP%\bagwage_vspath.txt" 2>nul
set /p VSPATH=<"%TEMP%\bagwage_vspath.txt"
del "%TEMP%\bagwage_vspath.txt" 2>nul
if not defined VSPATH goto no_vs
set "BAGWAGE_VCVARS=%VSPATH%\VC\Auxiliary\Build\vcvars64.bat"
:have_vcvars
if not exist "%BAGWAGE_VCVARS%" goto no_vs

REM vcvars must run OUTSIDE setlocal.  Inside a setlocal scope its
REM INCLUDE / LIB / WindowsSdkDir changes get rolled back when the
REM called script finishes, and qmake then fails with
REM   "msvc-version.conf loaded but QMAKE_MSC_VER isn't set"
REM even though PATH still looks fine.
call "%BAGWAGE_VCVARS%"
if errorlevel 1 goto no_vs

setlocal
chcp 65001 >nul
set "BUILD=%~dp0.msvc-build"
set "DIST=%~dp0dist-msvc"

REM Qt's bin first, so the right Qt5Core.dll is picked at run time.
set "PATH=%BAGWAGE_QT_MSVC%\bin;%PATH%"

cd /d "%~dp0"

if /i "%~1"=="run"     goto run
if /i "%~1"=="test"    goto test
if /i "%~1"=="clean"   goto clean
if /i "%~1"=="package" goto package

call :build release
if errorlevel 1 exit /b 1
echo.
echo Build OK. Next: build-msvc.bat run   /   build-msvc.bat test
exit /b 0

:run
call :ensure
if errorlevel 1 exit /b 1
"%BUILD%\bagwage.exe" %2 %3
exit /b %errorlevel%

:test
call :build release
if errorlevel 1 exit /b 1
echo.
echo Running self test ...
"%BUILD%\bagwage.exe" --selftest
REM A crash gives a negative exit code (e.g. -1073740791), and
REM "if errorlevel 1" is false for negatives - that silently turned a
REM crashed run into "passed". Compare the exact value instead.
if not "%errorlevel%"=="0" (
    echo.
    echo SELF TEST FAILED - exit code %errorlevel%, see the [FAIL] lines above.
    exit /b 1
)
echo.
echo Self test passed.
exit /b 0

:package
call :build package
if errorlevel 1 exit /b 1
echo [3/4] stage "%DIST%" ...
if exist "%DIST%" rmdir /s /q "%DIST%"
mkdir "%DIST%"
if errorlevel 1 goto fail
copy /y "%BUILD%\bagwage.exe" "%DIST%\bagwage.exe" >nul
if not exist "%DIST%\bagwage.exe" goto fail

echo [4/4] windeployqt ...
pushd "%DIST%"
windeployqt --release --compiler-runtime --no-opengl-sw bagwage.exe
if errorlevel 1 goto fail_pop
if not exist translations mkdir translations
if exist "%BAGWAGE_QT_MSVC%\translations\qt_zh_CN.qm" copy /y "%BAGWAGE_QT_MSVC%\translations\qt_zh_CN.qm" translations\ >nul
del /q sqldrivers\qsqlmysql.dll sqldrivers\qsqlodbc.dll sqldrivers\qsqlpsql.dll 2>nul
del /q *.pdb 2>nul
popd
if not exist "%DIST%\platforms\qwindows.dll" goto fail
if not exist "%DIST%\sqldrivers\qsqlite.dll" goto fail

echo.
echo Package ready: %DIST%
echo Double-click bagwage.exe there; bagwage.db is created next to it.
exit /b 0

:build
REM %1 = release | package
REM qmake searches parent directories for .qmake.stash.  The in-tree MinGW
REM build leaves one there that records GCC's include dirs, and qmake then
REM reports "QMAKE_MSC_VER isn't set" and would inherit MinGW include paths.
REM It is only a cache; build.bat re-creates it on every run, so drop it.
if exist "%~dp0.qmake.stash" del /q "%~dp0.qmake.stash"
if not exist "%BUILD%" mkdir "%BUILD%"
pushd "%BUILD%"
echo [1/3] qmake (%1) ...
if /i "%~1"=="package" (
    "%QMAKE%" "CONFIG+=package" "%~dp0bagwage.pro"
) else (
    "%QMAKE%" "CONFIG+=release" "%~dp0bagwage.pro"
)
if errorlevel 1 goto fail_pop
echo [2/3] nmake ...
nmake /NOLOGO
if errorlevel 1 goto fail_pop
echo [3/3] done
popd
exit /b 0

:ensure
if exist "%BUILD%\bagwage.exe" exit /b 0
call :build release
exit /b %errorlevel%

:clean
if exist "%BUILD%" rmdir /s /q "%BUILD%"
echo Build artifacts removed ^(.msvc-build^).
exit /b 0

:fail_pop
popd 2>nul
:fail
echo.
echo BUILD FAILED - paste the errors above.
exit /b 1

:no_vs
echo.
echo MSVC not found. Install "Desktop development with C++" for any
echo Visual Studio 2015 or newer, or set BAGWAGE_VCVARS yourself:
echo   set BAGWAGE_VCVARS=C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat
exit /b 1
