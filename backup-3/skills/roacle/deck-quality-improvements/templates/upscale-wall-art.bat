@echo off
title Wall Art Upscaler (4x KI)
setlocal enabledelayedexpansion

set UPSCAYL="C:\Program Files\Upscayl\resources\bin\upscayl-bin.exe"
set MODELS="C:\Program Files\Upscayl\resources\models"
set INPUT=%~dp0input
set OUTPUT=%~dp0output

:: Prüfen ob Input existiert
if not exist %INPUT% (
    echo.
    echo [FEHLER] Ordner "input" nicht gefunden!
    echo Lege input/ an und lege deine Bilder hinein.
    mkdir %INPUT% 2>nul
    echo.
    pause
    exit /b 1
)

:: Output erstellen
mkdir %OUTPUT% 2>nul

echo ==============================================
echo   WALL ART UPSCALER - 4x KI Upscaling
echo ==============================================
echo.
echo   Model:  ultrasharp-4x (maximale Schärfe)
echo   Scale:  4x (z.B. 784x1168 -^> 3136x4672 px)
echo   GPU:    NVIDIA RTX 3050
echo.
echo ==============================================
echo.

set COUNT=0
:: Alle Bildformate verarbeiten
for %%e in (png jpg jpeg webp) do (
    for %%f in ("%INPUT%\*.%%e") do (
        if exist "%%f" (
            set /a COUNT+=1
            echo [%COUNT%] [UPSCALE] %%~nxf ...
            %UPSCAYL% ^
                -i "%%f" ^
                -o "%OUTPUT%\%%~nxf" ^
                -s 4 ^
                -n ultrasharp-4x ^
                -m %MODELS% ^
                -f png ^
                -g auto ^
                -t 256
            if !errorlevel! equ 0 (
                echo [OK] Fertig: %OUTPUT%\%%~nxf
            ) else (
                echo [FEHLER] Bei: %%~nxf
            )
            echo.
        )
    )
)

if %COUNT% equ 0 (
    echo [HINWEIS] Keine Bilder in input/ gefunden.
    echo Erlaubte Formate: PNG, JPG, JPEG, WEBP
) else (
    echo ==============================================
    echo   %COUNT% BILDER ERFOLGREICH UPGESCALED!
    echo   Output: %OUTPUT%
    echo ==============================================
)

echo.
pause
