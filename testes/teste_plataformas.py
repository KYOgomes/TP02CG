# Teste de comportamento identico entre sistemas (macOS e Windows).
#
# Desenha sempre a mesma cena, nas abas TP1 e TP2, em todas as tecnicas,
# fatores k e resolucoes, e imprime uma assinatura (SHA-256) dos pixels de
# cada imagem. Rodando em dois computadores, as assinaturas tem que ser iguais:
# se forem, as imagens sao identicas pixel a pixel.
#
# Pra rodar (na pasta do projeto):  python3 testes/teste_plataformas.py

import hashlib
import os
import sys
import tempfile
import zlib

# os modulos do programa ficam na pasta codigo, ao lado desta
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "codigo"))

import tkinter as tk

import cena
import main
import objetos

L, A = 200, 160          # tamanho fixo, pra nao depender do tamanho da tela

# assinatura geral obtida no macOS; no Windows tem que dar a mesma
ESPERADA = "841d48427f5be5b3"


def assinatura(dados):
    return hashlib.sha256(bytes(dados)).hexdigest()[:16]


def montar_cena():
    pol = objetos.Poligono([(20, 90), (90, 70), (110, 150), (60, 130), (15, 155)])
    pol.cor_preenchimento = (70, 130, 220)
    return [
        objetos.Ponto(180, 10),
        objetos.Reta(5, 10, 120, 30, "dda"),
        objetos.Reta(5, 30, 120, 60, "bresenham"),
        objetos.Reta(130, 150, 195, 20, "dda"),
        objetos.Circunferencia(150, 60, 40),
        pol,
        objetos.Poligono([(140, 110), (190, 120), (160, 155)]),
    ]


linhas = []
def registrar(nome, dados):
    linhas.append("%-34s %s" % (nome, assinatura(dados)))

# --- TP2: todas as combinacoes de tecnica, k e resolucao ---
for escala in (0.25, 0.5, 1.0, 2.0):
    registrar("tp2 nenhuma escala=%s" % escala,
              cena.renderizar(montar_cena(), L, A, escala, "nenhuma", 1).pixels)
    for tecnica in ("superamostragem", "ponderada"):
        for k in (2, 3, 4):
            imagem = cena.renderizar(montar_cena(), L, A, escala, tecnica, k)
            registrar("tp2 %s k=%d escala=%s" % (tecnica, k, escala), imagem.pixels)

# --- PNG exportado: confere os pixels gravados dentro do arquivo ---
imagem = cena.renderizar(montar_cena(), L, A, 1.0, "superamostragem", 3)
caminho = os.path.join(tempfile.mkdtemp(), "teste.png")
imagem.salvar_png(caminho)
with open(caminho, "rb") as f:
    png = f.read()
i, idat = 8, b""
while i < len(png):
    tamanho = int.from_bytes(png[i:i + 4], "big")
    if png[i + 4:i + 8] == b"IDAT":
        idat += png[i + 8:i + 8 + tamanho]
    i += 12 + tamanho
registrar("png exportado (pixels)", zlib.decompress(idat))

# --- interface: a mesma cena desenhada pelo programa, nas duas abas ---
root = tk.Tk()
app = main.Aplicacao(root)            # sem ajustar_a_tela: tamanho padrao fixo
app.objetos = montar_cena()
app.objetos.append(objetos.Preenchimento(150, 60, (255, 200, 0), "flood"))
app.desenhar()
registrar("tp1 cena", app.tela.pixels)

app.janela_recorte = (30, 20, 170, 140)
app.selecionar_tudo()
app.recortar("cs")
registrar("tp1 recorte cohen-sutherland", app.tela.pixels)
app.desfazer()
app.selecionar_tudo()
app.recortar("lb")
registrar("tp1 recorte liang-barsky", app.tela.pixels)
app.desfazer()

app.selecionar_tudo()
app.rotacionar()
app.transladar()
app.escalar()
app.refletir("x")
app.limpar_selecao()
registrar("tp1 transformacoes", app.tela.pixels)

app.trocar_aba("tp2")
for tecnica in ("nenhuma", "superamostragem", "ponderada"):
    app.trocar_tecnica(tecnica)
    registrar("aba tp2 " + tecnica, app.tela_tp2.pixels)
root.destroy()

print("=" * 62)
print("ASSINATURAS DAS IMAGENS (tem que ser iguais em todo sistema)")
print("=" * 62)
for linha in linhas:
    print(linha)
print("-" * 62)
geral = assinatura("\n".join(linhas).encode())
print("ASSINATURA GERAL:", geral)
print("RESULTADO:", "IGUAL ao macOS" if geral == ESPERADA else "DIFERENTE do macOS (esperada %s)" % ESPERADA)
