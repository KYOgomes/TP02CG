@echo off
rem Gera o executavel e o instalador do Windows. Duplo clique neste arquivo.
rem
rem Precisa do Python 3 (python.org, com "tcl/tk and IDLE" marcado). O
rem instalador so e gerado se o Inno Setup 6 estiver instalado (jrsoftware.org).
rem
rem Antes de gerar, roda os tres testes. O teste de plataformas confere se as
rem imagens sao identicas as do macOS, pixel a pixel.
rem
rem Resultado:
rem   executavel\windows\TP1eTP2ComputacaoGrafica\TP1eTP2ComputacaoGrafica.exe
rem   executavel\TP1eTP2ComputacaoGrafica_Windows_portatil.zip
rem   executavel\instalador\InstaladorTP1eTP2ComputacaoGrafica.exe

cd /d "%~dp0\.."
set PYTHONUTF8=1
set PY=python
where py >nul 2>nul && set PY=py -3

echo === Preparando o Python (venv + PyInstaller) ===
%PY% -m venv executavel\build\venv || goto erro
set V=executavel\build\venv\Scripts\python.exe
%V% -m pip install -q pyinstaller || goto erro

echo === Teste dos algoritmos ===
%V% testes\teste_algoritmos.py > executavel\build\teste_algoritmos.txt 2>&1
findstr /C:"RESULTADO" executavel\build\teste_algoritmos.txt
findstr /C:", 0 com erro" executavel\build\teste_algoritmos.txt >nul || goto erro

echo === Teste da interface (a janela abre por alguns segundos) ===
%V% testes\teste_interface.py > executavel\build\teste_interface.txt 2>&1
findstr /C:"RESULTADO" executavel\build\teste_interface.txt
findstr /C:", 0 com erro" executavel\build\teste_interface.txt >nul || goto erro

echo === Teste de plataformas (imagens iguais as do macOS?) ===
%V% testes\teste_plataformas.py > executavel\build\assinaturas_windows.txt 2>&1
findstr /C:"ASSINATURA GERAL" /C:"RESULTADO" executavel\build\assinaturas_windows.txt
findstr /C:"IGUAL ao macOS" executavel\build\assinaturas_windows.txt >nul || goto erro

echo === Gerando o executavel ===
%V% -m PyInstaller --noconfirm --windowed --name TP1eTP2ComputacaoGrafica ^
    --distpath executavel\windows --workpath executavel\build ^
    --specpath executavel\build codigo\main.py || goto erro
powershell -NoProfile -Command "Compress-Archive -Force executavel\windows\TP1eTP2ComputacaoGrafica executavel\TP1eTP2ComputacaoGrafica_Windows_portatil.zip" || goto erro

set "ISCC="
if exist "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" set "ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if exist "%ProgramFiles(x86)%\Inno Setup 7\ISCC.exe" set "ISCC=%ProgramFiles(x86)%\Inno Setup 7\ISCC.exe"
if exist "%ProgramFiles%\Inno Setup 7\ISCC.exe" set "ISCC=%ProgramFiles%\Inno Setup 7\ISCC.exe"
if defined ISCC (
    echo === Gerando o instalador ===
    "%ISCC%" /Q executavel\instalador_windows.iss || goto erro
) else (
    echo Inno Setup nao encontrado: o instalador nao foi gerado, so o .zip portatil.
)

echo.
echo PRONTO. Abra executavel\windows\TP1eTP2ComputacaoGrafica\TP1eTP2ComputacaoGrafica.exe
pause
exit /b 0

:erro
echo.
echo DEU ERRO. Veja as mensagens acima e os arquivos em executavel\build\
pause
exit /b 1
