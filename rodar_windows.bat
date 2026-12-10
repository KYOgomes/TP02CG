@echo off
rem Duplo clique neste arquivo abre o programa no Windows.
rem Ele entra sozinho na pasta certa antes de executar.
cd /d "%~dp0"
python codigo\main.py
if errorlevel 1 (
    echo.
    echo Deu erro ao abrir. Confira se o Python esta instalado com a opcao
    echo "tcl/tk and IDLE" marcada. Veja o README.md, secao "Como rodar".
    pause
)
