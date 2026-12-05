@echo off
REM ------------------------------------------------------------------
REM  bagwage packaging helper.  Keep this file ASCII-only and CRLF.
REM
REM  Builds a windowless release in .package-build, copies it to
REM  .\dist (or the directory given as %1), runs windeployqt and adds
REM  the Chinese translations that windeployqt does NOT ship for
REM  Qt 5.9.1.
REM
REM  Why dist lives inside the project: the previous version wrote to
REM  ..\..\bagwage-dist, which both depended on the developer's desktop
REM  layout and silently fell back to deploying into the source tree
REM  when the target could not be created.  Keep the destination
REM  relative to this script.
REM ------------------------------------------------------------------
chcp 65001 >nul
setlocal

REM Toolchain roots. Override with BAGWAGE_QTDIR / BAGWAGE_MINGW on other machines.
if not defined BAGWAGE_QTDIR set "BAGWAGE_QTDIR=D:\Qt5.9.1\5.9.1\mingw53_32"
if not defined BAGWAGE_MINGW set "BAGWAGE_MINGW=D:\Qt5.9.1\Tools\mingw530_32"

set "QTDIR=%BAGWAGE_QTDIR%"
set "PATH=%BAGWAGE_QTDIR%\bin;%BAGWAGE_MINGW%\bin;%PATH%"
set BUILD=%~dp0.package-build
set DIST=%~dp0dist
if not "%~1"=="" set DIST=%~f1

cd /d "%~dp0"

echo [1/5] qmake (CONFIG+=package, no console window) ...
if not exist "%BUILD%" mkdir "%BUILD%"
pushd "%BUILD%"
if errorlevel 1 goto fail
qmake "CONFIG+=package" "%~dp0bagwage.pro"
if errorlevel 1 goto fail

echo [2/5] mingw32-make ...
mingw32-make -j4
if errorlevel 1 goto fail
popd

echo [3/5] stage "%DIST%" ...
if exist "%DIST%" rmdir /s /q "%DIST%"
mkdir "%DIST%"
if errorlevel 1 goto fail
copy /y "%BUILD%\bagwage.exe" "%DIST%\bagwage.exe" >nul
if errorlevel 1 goto fail
if not exist "%DIST%\bagwage.exe" goto fail

echo [4/5] windeployqt + Chinese translations ...
pushd "%DIST%"
if errorlevel 1 goto fail
windeployqt --release --compiler-runtime --no-opengl-sw bagwage.exe
if errorlevel 1 goto fail

if not exist translations mkdir translations
del /q translations\*.qm 2>nul
if exist "%QTDIR%\translations\qt_zh_CN.qm" copy /y "%QTDIR%\translations\qt_zh_CN.qm" translations\ >nul
if exist "%QTDIR%\translations\qt_zh_TW.qm" copy /y "%QTDIR%\translations\qt_zh_TW.qm" translations\ >nul
del /q sqldrivers\qsqlmysql.dll sqldrivers\qsqlodbc.dll sqldrivers\qsqlpsql.dll 2>nul
del /q *.pdb 2>nul
popd

echo [5/5] docs + sanity check ...
if exist "%~dp0dist-readme.txt" copy /y "%~dp0dist-readme.txt" "%DIST%\README.txt" >nul
if not exist "%DIST%\platforms\qwindows.dll" goto missing
if not exist "%DIST%\sqldrivers\qsqlite.dll" goto missing
if not exist "%DIST%\translations\qt_zh_CN.qm" goto missing

echo.
echo Package ready: %DIST%
echo Double-click bagwage.exe there; bagwage.db is created next to it.
exit /b 0

:missing
echo.
echo PACKAGING FAILED - a required Qt plugin is missing from the package.
exit /b 1

:fail
popd 2>nul
echo.
echo PACKAGING FAILED - paste the errors above.
exit /b 1
