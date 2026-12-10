# Abre o programa com uma cena pronta e salva prints das abas TP1 e TP2.
# Usado pelo GitHub Actions para ver a interface no Windows e no macOS.
#
# Pra rodar:  python .github/capturar_telas.py pasta_de_saida   (precisa do Pillow)

import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "codigo"))

import tkinter as tk
from PIL import ImageGrab

import main
import objetos

saida = sys.argv[1]
os.makedirs(saida, exist_ok=True)

root = tk.Tk()
app = main.Aplicacao(root)
app.ajustar_a_tela()
main.maximizar(root)
root.update()
L, A = main.LARGURA, main.ALTURA

def p(fx, fy):
    return int(fx * L), int(fy * A)

pol = objetos.Poligono([p(0.30, 0.55), p(0.58, 0.48), p(0.66, 0.88), p(0.42, 0.78), p(0.28, 0.92)])
pol.cor_preenchimento = (70, 130, 220)
app.objetos = [
    objetos.Reta(*p(0.05, 0.12), *p(0.45, 0.20), "dda"),
    objetos.Reta(*p(0.05, 0.20), *p(0.45, 0.32), "bresenham"),
    objetos.Reta(*p(0.08, 0.40), *p(0.20, 0.85), "bresenham"),
    objetos.Circunferencia(*p(0.70, 0.30), int(0.20 * A)),
    pol,
    objetos.Poligono([p(0.75, 0.62), p(0.94, 0.70), p(0.80, 0.92)]),
]
root.lift()
root.focus_force()

def foto(nome):
    root.update()
    time.sleep(1.0)
    root.update()
    x, y = root.winfo_rootx(), root.winfo_rooty()
    caixa = (x, y, x + root.winfo_width(), y + root.winfo_height())
    ImageGrab.grab(bbox=caixa, all_screens=True).save(os.path.join(saida, nome))
    print("salvo", nome)

app.desenhar()
foto("1_tp1.png")
app.trocar_aba("tp2")
app.trocar_tecnica("nenhuma")
foto("2_tp2_sem_antialiasing.png")
app.trocar_tecnica("superamostragem")
foto("3_tp2_superamostragem.png")
app.trocar_escala(0.25)
app.trocar_tecnica("ponderada")
foto("4_tp2_quarto_ponderada.png")
root.destroy()
