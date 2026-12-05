@echo off
REM ------------------------------------------------------------------
REM  Build tools\ui_snapshot.exe against the objects produced by build.bat.
REM  The tool renders a page into PNG without needing a foreground window,
REM  which is handy on machines where the app runs on a hidden desktop
REM  (see README, section "界面快照").
REM
REM  Keep this file ASCII-only: cmd decodes batch files with the OEM code
REM  page (936), and a mangled Chinese byte may turn into & or | and split
REM  a line into two commands (build.bat header explains the incident).
REM ------------------------------------------------------------------
chcp 65001 >nul
setlocal enabledelayedexpansion

if not defined BAGWAGE_QTDIR set "BAGWAGE_QTDIR=D:\Qt5.9.1\5.9.1\mingw53_32"
if not defined BAGWAGE_MINGW set "BAGWAGE_MINGW=D:\Qt5.9.1\Tools\mingw530_32"
set "PATH=%BAGWAGE_QTDIR%\bin;%BAGWAGE_MINGW%\bin;%PATH%"

cd /d "%~dp0.."

if not exist bagwage.exe (
    call build.bat
    if errorlevel 1 exit /b 1
)
if not exist object_script.bagwage (
    echo object_script.bagwage not found - run build.bat first.
    exit /b 1
)

REM Collect all objects except main.o (has its own main) and selftest.o.
set "OBJS="
for /f "delims=" %%L in ('findstr /r "^\./.*\.o$" object_script.bagwage') do (
    set "ONE=%%L"
    if not "!ONE!"=="./main.o" if not "!ONE!"=="./selftest.o" set "OBJS=!OBJS! !ONE!"
)
if "!OBJS!"=="" (
    echo Could not read objects from object_script.bagwage.
    exit /b 1
)

echo [1/2] compile tools/ui_snapshot.cpp ...
g++ -c -fno-keep-inline-dllexport -pipe -O2 -std=gnu++11 -fexceptions -mthreads -DUNICODE -DQT_NO_DEBUG -DQT_CHARTS_LIB -DQT_WIDGETS_LIB -DQT_GUI_LIB -DQT_SQL_LIB -DQT_CORE_LIB -I. -I"%BAGWAGE_QTDIR%\include" -I"%BAGWAGE_QTDIR%\include\QtCharts" -I"%BAGWAGE_QTDIR%\include\QtWidgets" -I"%BAGWAGE_QTDIR%\include\QtGui" -I"%BAGWAGE_QTDIR%\include\QtANGLE" -I"%BAGWAGE_QTDIR%\include\QtSql" -I"%BAGWAGE_QTDIR%\include\QtCore" -I"%BAGWAGE_QTDIR%\mkspecs\win32-g++" -o tools\ui_snapshot.o tools\ui_snapshot.cpp
if errorlevel 1 exit /b 1

echo [2/2] link tools/ui_snapshot.exe ...
g++ -Wl,-s -Wl,-subsystem,console -mthreads -o tools\ui_snapshot.exe !OBJS! tools\ui_snapshot.o -L"%BAGWAGE_QTDIR%\lib" "%BAGWAGE_QTDIR%\lib\libQt5Charts.a" "%BAGWAGE_QTDIR%\lib\libQt5Widgets.a" "%BAGWAGE_QTDIR%\lib\libQt5Gui.a" "%BAGWAGE_QTDIR%\lib\libQt5Sql.a" "%BAGWAGE_QTDIR%\lib\libQt5Core.a"
if errorlevel 1 exit /b 1

echo.
echo Built tools\ui_snapshot.exe
echo Usage: tools\ui_snapshot.exe shot.png [tabIndex] [yyyy-MM]
exit /b 0
