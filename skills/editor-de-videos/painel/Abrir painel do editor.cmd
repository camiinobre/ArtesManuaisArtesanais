@echo off
chcp 65001 >nul
title Painel do Editor de Videos
cd /d "%~dp0"

rem Se o painel ja estiver ligado, so abre a pagina.
curl.exe -s -o nul -m 2 http://127.0.0.1:4321/api/projetos && (
  start "" http://127.0.0.1:4321
  exit /b
)

echo.
echo   Painel do Editor de Videos
echo   Deixe esta janela aberta enquanto usa o painel.
echo   Para desligar, feche esta janela.
echo.
start "" cmd /c "timeout /t 2 >nul & start "" http://127.0.0.1:4321"
node server.mjs
pause
