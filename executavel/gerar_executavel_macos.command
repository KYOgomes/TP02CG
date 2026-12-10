#!/bin/bash
# Gera o executavel do macOS. Duplo clique neste arquivo.
#
# Precisa do Python do python.org (instalador "macOS 64-bit universal2").
# Com ele, o app roda em Mac Intel e Apple Silicon, do macOS 11 em diante.
# O Python do Homebrew so gera app para a versao do macOS desta maquina,
# por isso ele nao e usado aqui.
#
# Antes de gerar, roda os tres testes.
#
# Resultado:
#   executavel/macos/TP1eTP2ComputacaoGrafica.app
#   executavel/TP1eTP2ComputacaoGrafica_macOS.zip

cd "$(dirname "$0")/.."

erro() {
    echo
    echo "DEU ERRO: $1"
    read -n 1 -s -p "Pressione qualquer tecla para fechar..."
    exit 1
}

PY=$(ls -d /Library/Frameworks/Python.framework/Versions/3.*/bin/python3 2>/dev/null | sort -V | tail -1)
[ -n "$PY" ] || erro "instale o Python do python.org (macOS 64-bit universal2 installer)."
echo "Usando: $PY"

echo "=== Preparando o Python (venv + PyInstaller) ==="
"$PY" -m venv executavel/build/venv || erro "nao criou o venv"
V=executavel/build/venv/bin/python
"$V" -m pip install -q pyinstaller || erro "nao instalou o PyInstaller"

echo "=== Teste dos algoritmos ==="
"$V" testes/teste_algoritmos.py > executavel/build/teste_algoritmos.txt 2>&1
grep RESULTADO executavel/build/teste_algoritmos.txt
grep -q ", 0 com erro" executavel/build/teste_algoritmos.txt || erro "teste dos algoritmos"

echo "=== Teste da interface (a janela abre por alguns segundos) ==="
"$V" testes/teste_interface.py > executavel/build/teste_interface.txt 2>&1
grep RESULTADO executavel/build/teste_interface.txt
grep -q ", 0 com erro" executavel/build/teste_interface.txt || erro "teste da interface"

echo "=== Teste de plataformas ==="
"$V" testes/teste_plataformas.py > executavel/build/assinaturas_macos.txt 2>&1
grep -E "ASSINATURA GERAL|RESULTADO" executavel/build/assinaturas_macos.txt
grep -q "IGUAL ao macOS" executavel/build/assinaturas_macos.txt || erro "imagens diferentes do esperado"

echo "=== Gerando o executavel ==="
"$V" -m PyInstaller --noconfirm --windowed --name TP1eTP2ComputacaoGrafica \
    --target-arch universal2 \
    --distpath executavel/macos --workpath executavel/build \
    --specpath executavel/build codigo/main.py || erro "PyInstaller"
rm -rf executavel/macos/TP1eTP2ComputacaoGrafica    # pasta auxiliar; o que vale e o .app
rm -f executavel/TP1eTP2ComputacaoGrafica_macOS.zip
ditto -c -k --keepParent executavel/macos/TP1eTP2ComputacaoGrafica.app \
    executavel/TP1eTP2ComputacaoGrafica_macOS.zip || erro "zip"

echo
echo "PRONTO. Abra executavel/macos/TP1eTP2ComputacaoGrafica.app"
read -n 1 -s -p "Pressione qualquer tecla para fechar..." || true
exit 0
