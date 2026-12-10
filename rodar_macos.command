#!/bin/bash
# Duplo clique neste arquivo abre o programa no macOS.
# Ele procura sozinho um Python que tenha o Tkinter funcionando.
cd "$(dirname "$0")"

for PY in /opt/homebrew/bin/python3 /usr/local/bin/python3 python3 /usr/bin/python3; do
    if command -v "$PY" > /dev/null 2>&1 && "$PY" -c "import tkinter" > /dev/null 2>&1; then
        echo "Abrindo com: $PY"
        exec "$PY" codigo/main.py
    fi
done

echo "Nenhum Python com Tkinter foi encontrado."
echo "Instale com:  brew install python-tk@3.14"
echo "Veja o README.md, secao \"Como rodar\"."
read -n 1 -s -p "Pressione qualquer tecla para fechar..."
