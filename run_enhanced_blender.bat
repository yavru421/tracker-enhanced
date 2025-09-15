@echo off
REM Dynamic Enhanced GPS Flight Animation Runner (Single SRT)
echo === Enhanced GPS Flight (Dynamic) ===
echo.

SETLOCAL ENABLEDELAYEDEXPANSION

REM Remember script directory (with trailing backslash)
set SCRIPT_DIR=%~dp0

REM ---- CONFIG ----
set BLENDER_PATH="C:\Program Files\Blender Foundation\Blender 4.5\blender.exe"
set USE_UNIFIED=1
set EXPORT_CSV=1
set INLINE_GENERATE=0

REM ---- INPUT SRT ----
if "%~1"=="" (
	echo Usage: %~nx0 path\to\flight.srt [optional_mp4]
	echo Or drag an .SRT file onto this .bat.
	echo.
	pause
	exit /b 1
)

set SRT_PATH=%~1
if not exist "%SRT_PATH%" (
	echo ERROR: SRT file not found: %SRT_PATH%
	exit /b 1
)
set SRT_DIR=%~dp1
set SRT_NAME=%~n1

REM Optional MP4 (2nd arg or autodetect by same basename)
set MP4_PATH=
if not "%~2"=="" (
	set MP4_PATH=%~2
) else (
	if exist "%SRT_DIR%%SRT_NAME%.MP4" set MP4_PATH=%SRT_DIR%%SRT_NAME%.MP4
	if exist "%SRT_DIR%%SRT_NAME%.mp4" set MP4_PATH=%SRT_DIR%%SRT_NAME%.mp4
)

REM ---- Locate Python ----
set PY_CMD=
for %%P in (py.exe python.exe) do (
	where %%P >nul 2>&1 && set PY_CMD=%%P && goto :PY_FOUND
)
echo ERROR: Python not found in PATH.
exit /b 1
:PY_FOUND

echo SRT: %SRT_PATH%
if not "%MP4_PATH%"=="" echo MP4: %MP4_PATH%
echo.
echo Generating enhanced artifacts...

set GEN_ARGS=--srt "%SRT_PATH%" --auto-base --unified-only
if not "%MP4_PATH%"=="" set GEN_ARGS=%GEN_ARGS% --mp4 "%MP4_PATH%"
if "%USE_UNIFIED%"=="1" (
	REM already includes --unified-only above
) else (
	set GEN_ARGS=%GEN_ARGS% --markers --camera
)
if "%EXPORT_CSV%"=="1" set GEN_ARGS=%GEN_ARGS% --csv

REM Always run from script directory so Python finds generate_enhanced_flight.py
pushd "%SCRIPT_DIR%"

REM Optionally write outputs into SRT directory (uncomment to enable)
REM set GEN_ARGS=%GEN_ARGS% --output "%SRT_DIR%%SRT_NAME%_enhanced.py"

"%PY_CMD%" "%SCRIPT_DIR%generate_enhanced_flight.py" %GEN_ARGS%
if errorlevel 1 (
	echo Generation failed.
	popd
	exit /b 1
)

set BASE=%SRT_NAME%_enhanced
set BASE_SCRIPT=%BASE%.py
set META_JSON=%BASE%_meta.json
set UNIFIED=%BASE%_all.py
set MARKERS=%BASE%_markers.py
set CAMERA=%BASE%_camera.py

echo.
echo === Generated Files ===
if exist "%BASE_SCRIPT%" echo   %BASE_SCRIPT%
if exist "%META_JSON%" echo   %META_JSON%
if exist "%MARKERS%" echo   %MARKERS%
if exist "%CAMERA%" echo   %CAMERA%
if exist "%UNIFIED%" echo   %UNIFIED%
if exist "%BASE%.csv" echo   %BASE%.csv
echo.

echo === Running in Blender ===
if exist "%UNIFIED%" (
	echo Using unified script: %UNIFIED%
	%BLENDER_PATH% --background --python "%UNIFIED%" 2>nul | findstr /C:"Enriched flight path created" /C:"Points:" /C:"Duration" /C:"Avg speed" /C:"Max:" || echo (Check Blender output above)
	goto :POST_BLENDER
)

echo Unified script not found; falling back to individual scripts.
%BLENDER_PATH% --background --python "%BASE_SCRIPT%" 2>nul | findstr /C:"Enriched flight path created" /C:"Points:" || echo (Base script run)
if exist "%MARKERS%" %BLENDER_PATH% --background --python "%BASE_SCRIPT%" --python "%MARKERS%" 2>nul | findstr /C:"Waypoint markers added" || echo (Markers run)
if exist "%CAMERA%" %BLENDER_PATH% --background --python "%BASE_SCRIPT%" --python "%CAMERA%" 2>nul | findstr /C:"Camera follow" || echo (Camera run)

:POST_BLENDER

echo.
echo Done. Open Blender GUI and load %UNIFIED% (or %BASE_SCRIPT%) for further editing.
echo.
popd
pause
ENDLOCAL
