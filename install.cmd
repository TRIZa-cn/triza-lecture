@echo off
setlocal EnableExtensions
set "SRC=%~dp0"
set "DST=%~1"
if /I "%~1"=="--codex" set "DST=%CD%\.agents\skills"
if /I "%~1"=="--workbuddy" set "DST=%CD%\.workbuddy\skills"
if /I "%~1"=="--antigravity" set "DST=%CD%\.antigravity\skills"
if /I "%~1"=="--triza" set "DST=%CD%\.dsh\skills"
if /I "%~1"=="--dsh" set "DST=%CD%\.dsh\skills"
if not defined DST set "DST=%TRIZA_SKILLS_DIR%"
if not defined DST set "DST=%CD%\.dsh\skills"
for %%I in ("%DST%") do set "DST=%%~fI"
for %%I in ("%DST%\..\plugins\triza-lecture") do set "PLUG=%%~fI"
for %%S in (lecture-film-review lecture-notes-directives pptx-shape-diagrams lecture-humanizer hyperframes lecture-prosody) do if not exist "%SRC%skills\%%S\SKILL.md" exit /b 2
if not exist "%SRC%plugins\triza-lecture\notes_channels.py" exit /b 2
for %%S in (lecture-film-review lecture-notes-directives pptx-shape-diagrams lecture-humanizer hyperframes lecture-prosody) do (
  robocopy "%SRC%skills\%%S" "%DST%\%%S" /E /R:1 /W:1 /NFL /NDL /NJH /NJS /NP /XD __pycache__ >nul
  if errorlevel 8 exit /b 1
)
robocopy "%SRC%plugins\triza-lecture" "%PLUG%" /E /R:1 /W:1 /NFL /NDL /NJH /NJS /NP /XD __pycache__ >nul
if errorlevel 8 exit /b 1
copy /Y "%SRC%VERSION" "%PLUG%\VERSION" >nul || exit /b 1
copy /Y "%SRC%plugin.json" "%PLUG%\plugin.json" >nul || exit /b 1
echo Installed triza-lecture skills in "%DST%"
exit /b 0
