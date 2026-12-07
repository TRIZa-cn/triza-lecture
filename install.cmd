@echo off
setlocal EnableExtensions
set "SRC=%~dp0"
set "DST=%~1"
set "ROOT=%~2"
if not defined ROOT set "ROOT=%CD%"
set "HOSTDIR="
if /I "%~1"=="--codex" set "HOSTDIR=.agents"
if /I "%~1"=="--cursor" set "HOSTDIR=.cursor"
if /I "%~1"=="--workbuddy" set "HOSTDIR=.codebuddy"
if /I "%~1"=="--antigravity" set "HOSTDIR=.agents"
if /I "%~1"=="--triza" set "HOSTDIR=.dsh"
if /I "%~1"=="--dsh" set "HOSTDIR=.dsh"
if /I "%~1"=="--agent-skills" set "HOSTDIR=.agents"
if not "%~3"=="" goto usage
if not defined HOSTDIR if not "%~2"=="" goto usage
if not defined HOSTDIR if "%DST:~0,2%"=="--" goto usage
if defined HOSTDIR set "DST=%ROOT%\%HOSTDIR%\skills"
if not defined DST set "DST=%TRIZA_SKILLS_DIR%"
if not defined DST set "DST=%CD%\.dsh\skills"
for %%I in ("%DST%") do set "DST=%%~fI"
for %%I in ("%DST%\..\plugins\triza-lecture") do set "PLUG=%%~fI"
set "SKILLS=triza-plain-language lecture-understanding lecture-film-review lecture-notes-directives pptx-shape-diagrams lecture-humanizer hyperframes lecture-prosody"
for %%S in (%SKILLS%) do if not exist "%SRC%skills\%%S\SKILL.md" exit /b 2
if not exist "%SRC%plugins\triza-lecture\notes_channels.py" exit /b 2
for %%S in (%SKILLS%) do (
  robocopy "%SRC%skills\%%S" "%DST%\%%S" /E /R:1 /W:1 /NFL /NDL /NJH /NJS /NP /XD __pycache__ >nul
  if errorlevel 8 exit /b 1
)
robocopy "%SRC%plugins\triza-lecture" "%PLUG%" /E /R:1 /W:1 /NFL /NDL /NJH /NJS /NP /XD __pycache__ >nul
if errorlevel 8 exit /b 1
copy /Y "%SRC%VERSION" "%PLUG%\VERSION" >nul || exit /b 1
copy /Y "%SRC%plugin.json" "%PLUG%\plugin.json" >nul || exit /b 1
echo Installed triza-lecture skills in "%DST%"
echo Entry: "%DST%\triza-plain-language\SKILL.md"
exit /b 0
:usage
echo Use install.cmd --codex/--cursor/--workbuddy/--antigravity/--triza/--agent-skills [project] or install.cmd [skills-directory]. 1>&2
exit /b 2
