@echo off
REM Drag & Drop Enhanced Flight Generator
REM Usage: drag one or more .SRT files onto this .bat

SETLOCAL ENABLEDELAYEDEXPANSION

REM Resolve script directory
set SCRIPT_DIR=%~dp0
pushd "%SCRIPT_DIR%"

REM Locate Python
for %%P in (py.exe python.exe) do (
  where %%P >nul 2>&1
  if not errorlevel 1 (
    set PY_CMD=%%P
    goto :FOUND_PY
  )
)
echo ERROR: Python not found in PATH. Install Python 3 and retry.
exit /b 1
:FOUND_PY

if "%~1"=="" (
  echo Drag one or more .SRT files onto this script.
  pause
  exit /b 0
)

echo === Enhanced Flight Batch Generation (Unified Mode) ===

REM Configuration flags (edit as desired)
set USE_CSV=1
set AUTO_LAUNCH_BLENDER=0
set BLENDER_EXE="C:\Program Files\Blender Foundation\Blender 4.5\blender.exe"

for %%F in (%*) do (
  set SRT=%%~fF
  if /I not "!SRT:~-4!"==".SRT" if /I not "!SRT:~-4!"==".srt" (
    echo Skipping non-SRT file: !SRT!
    continue
  )
  set BASE=%%~nF
  set DIR=%%~dpF
  REM Try matching MP4 with same basename
  set MP4CAND=
  if exist "!DIR!!BASE!.MP4" set MP4CAND=!DIR!!BASE!.MP4
  if exist "!DIR!!BASE!.mp4" set MP4CAND=!DIR!!BASE!.mp4

  echo.
  echo Processing !BASE! ...
  set GEN_ARGS=--srt "!SRT!" --auto-base --unified-only
  if defined MP4CAND (
    echo   Found matching MP4: !MP4CAND!
    set GEN_ARGS=!GEN_ARGS! --mp4 "!MP4CAND!"
  ) else (
    echo   No matching MP4 found; continuing without MP4 metadata.
  )
  if "!USE_CSV!"=="1" set GEN_ARGS=!GEN_ARGS! --csv
  echo   Running generator: %PY_CMD% generate_enhanced_flight.py !GEN_ARGS!
  "%PY_CMD%" generate_enhanced_flight.py !GEN_ARGS!

  if "!AUTO_LAUNCH_BLENDER!"=="1" (
    for %%S in ("!BASE!_enhanced_all.py") do (
       if exist %%S (
          echo   Launching Blender with unified script %%S
          "%BLENDER_EXE%" --python %%S >nul 2>&1
       ) else (
          echo   Unified script not found for !BASE!
       )
    )
  )
)

echo.
echo All requested SRT files processed.
popd
ENDLOCAL
pause
