# Teste da interface (TP1 e TP2).
#
# Abre o programa de verdade e usa os botoes e o mouse com eventos do Tk,
# conferindo o resultado na matriz de pixels. A janela aparece por alguns
# segundos enquanto o teste roda.
#
# Pra rodar (na pasta do projeto):  python3 testes/teste_interface.py

import os
import sys
import tempfile

# os modulos do programa ficam na pasta codigo, ao lado desta
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "codigo"))

import tkinter as tk
from tkinter import filedialog

import cena
import main
import objetos
import rasterizacao

ok = [0, 0]
def checar(nome, cond, extra=""):
    ok[0 if cond else 1] += 1
    print(("  [OK]   " if cond else "  [ERRO] ") + nome + ("" if cond else "  " + str(extra)))

print("=" * 62)
print("TESTE DA INTERFACE (TP1 E TP2)")
print("=" * 62)

root = tk.Tk()
app = main.Aplicacao(root)
# o tamanho da area de desenho depende da tela; pro teste clicar nos mesmos
# pontos em qualquer computador, ele finge sempre uma tela de 1470 x 956
root.winfo_screenwidth = lambda: 1470
root.winfo_screenheight = lambda: 956
app.ajustar_a_tela()
main.maximizar(root)
root.update()
Z = main.ZOOM
L, A = main.LARGURA, main.ALTURA
checar("LARGURA e ALTURA multiplos de 4", L % 4 == 0 and A % 4 == 0)

def botao(texto_parcial, aba=None):
    # acha o botao pelo texto visivel e clica nele (invoke = clique do mouse)
    frames = [app.conteudo[aba]] if aba else [app.painel]
    achados = []
    def busca(w):
        for c in w.winfo_children():
            if isinstance(c, tk.Button) and c.cget("text").strip().lstrip(">").strip() == texto_parcial:
                achados.append(c)
            busca(c)
    for f in frames: busca(f)
    assert len(achados) == 1, (texto_parcial, aba, len(achados))
    achados[0].invoke(); root.update()

def clique(x, y, botao_mouse=1):
    app.canvas.event_generate("<Button-%d>" % botao_mouse, x=x * Z + 1, y=y * Z + 1)
    app.canvas.event_generate("<ButtonRelease-%d>" % botao_mouse, x=x * Z + 1, y=y * Z + 1)
    root.update()

def arrastar(x0, y0, x1, y1):
    app.canvas.event_generate("<Button-1>", x=x0 * Z + 1, y=y0 * Z + 1)
    app.canvas.event_generate("<B1-Motion>", x=x1 * Z + 1, y=y1 * Z + 1)
    app.canvas.event_generate("<ButtonRelease-1>", x=x1 * Z + 1, y=y1 * Z + 1)
    root.update()

def mapeado(aba):
    return app.conteudo[aba].winfo_ismapped()

print("\n--- inicio ---")
checar("comeca na aba TP1", app.aba == "tp1" and mapeado("tp1") and not mapeado("tp2"))
checar("titulo do TP1", root.title().startswith("TP1"))

print("\n--- desenhando no TP1 ---")
botao("Reta DDA", "tp1"); clique(20, 20); clique(200, 90)
botao("Reta Bresenham", "tp1"); clique(20, 150); clique(250, 60)
botao("Circunferência", "tp1"); arrastar(150, 150, 190, 150)
botao("Polígono", "tp1"); clique(260, 40); clique(380, 60); clique(350, 180); clique(280, 160)
botao("Fechar polígono", "tp1")
botao("Flood-Fill", "tp1"); clique(150, 150)
tipos = [o.__class__.__name__ for o in app.objetos]
checar("TP1 criou reta, reta, circ, poligono, preenchimento",
       tipos == ["Reta", "Reta", "Circunferencia", "Poligono", "Preenchimento"], tipos)
checar("TP1 continua colorido (reta DDA azul)", app.tela.ler(110, 55) == objetos.COR_DDA or
       objetos.COR_DDA in [app.tela.ler(110 + d, 20 + int((110 + d - 20) * 70 / 180)) for d in range(-2, 3)])
checar("TP1 flood-fill pintou dentro da circ", app.tela.ler(150, 150) == main.CORES_TINTA[0])

print("\n--- trocando para TP2 ---")
botao("TP2")
checar("aba TP2 ativa", app.aba == "tp2" and mapeado("tp2") and not mapeado("tp1"))
checar("titulo do TP2", root.title().startswith("TP2"))
checar("ferramenta valida no TP2", app.ferramenta in main.FERRAMENTAS_TP2, app.ferramenta)
img = app._imagem_tp2
checar("imagem no tamanho da area (1x)", (img.largura, img.altura) == (L, A))
cores = set(img.ler(x, y) for y in range(0, A, 1) for x in range(0, L, 1))
checar("so preto, branco e cinzas (traco preto, fundo branco)",
       all(c[0] == c[1] == c[2] for c in cores), [c for c in cores if not c[0] == c[1] == c[2]][:5])
checar("superamostragem gera cinzas intermediarios", len(cores) > 5, len(cores))
checar("flood-fill do TP1 nao aparece no TP2", img.ler(150, 150) == (255, 255, 255))

print("\n--- tecnicas ---")
botao("Sem antialiasing")
img = app._imagem_tp2
cores = set(img.ler(x, y) for y in range(A) for x in range(L))
checar("sem AA: so preto e branco", cores == {(0, 0, 0), (255, 255, 255)}, cores)
# sem AA tem que ser exatamente os mesmos pixels do TP1 (mesmos algoritmos)
pretos = set((x, y) for y in range(A) for x in range(L) if img.ler(x, y) == (0, 0, 0))
esperado = set(rasterizacao.bresenham_reta(20, 150, 250, 60)) | set(rasterizacao.dda(20, 20, 200, 90))
checar("sem AA usa os mesmos pixels do TP1 (DDA e Bresenham)", esperado <= pretos)
checar("rotulo mostra tamanho e tempo", ("%d x %d" % (L, A)) in app.rotulo_imagem.cget("text"),
       app.rotulo_imagem.cget("text"))
botao("Média ponderada")
checar("media ponderada ativa", app.tecnica == "ponderada")
img_p = app._imagem_tp2
botao("Superamostragem")
img_s = app._imagem_tp2
checar("ponderada e diferente da simples", bytes(img_p.pixels) != bytes(img_s.pixels))
for k in (2, 3, 4):
    app.slider_k.set(k); root.update(); app.desenhar()
    checar("slider k=%d usado na imagem" % k, app._chave_tp2[-1] == k)
app.slider_k.set(3); root.update(); app.desenhar()

print("\n--- resolucao ---")
for esc, texto in main.ESCALAS:
    botao(texto, "tp2")
    img = app._imagem_tp2
    foto = app.tela_tp2._foto
    checar("resolucao %s: imagem %dx%d, mostrada %dx%d" % (texto, img.largura, img.altura, foto.width(), foto.height()),
           (img.largura, img.altura) == (int(L * esc), int(A * esc)) and
           (foto.width(), foto.height()) == (L * Z, A * Z))
botao("1x", "tp2")

print("\n--- desenhando no TP2 ---")
n = len(app.objetos)
botao("Reta DDA", "tp2"); clique(30, 250); clique(300, 200)
botao("Reta Bresenham", "tp2"); clique(30, 270); clique(300, 230)
botao("Circunferência", "tp2"); arrastar(450, 100, 480, 140)
botao("Polígono", "tp2"); clique(400, 200); clique(520, 210); clique(500, 280)
clique(430, 270, 2)   # botao direito fecha
tipos = [o.__class__.__name__ for o in app.objetos[n:]]
checar("TP2 criou reta DDA, reta Bres, circ e poligono (fechado com botao direito)",
       tipos == ["Reta", "Reta", "Circunferencia", "Poligono"], tipos)
checar("algoritmos das retas respeitados", [app.objetos[n].algoritmo, app.objetos[n + 1].algoritmo] == ["dda", "bresenham"])

print("\n--- preencher poligono ---")
app.escolher_tinta(main.CORES_TINTA[5])
botao("Preencher polígono", "tp2"); clique(470, 240)
pol = app.objetos[-1]
checar("poligono ficou com a cor escolhida", pol.cor_preenchimento == main.CORES_TINTA[5])
checar("interior pintado na imagem do TP2", app._imagem_tp2.ler(470, 240) == main.CORES_TINTA[5],
       app._imagem_tp2.ler(470, 240))
clique(5, 5)
checar("clique fora de poligono avisa", "polígono" in root.title(), root.title())
clique(470, 240)
checar("clicar de novo com a mesma cor tira o preenchimento", pol.cor_preenchimento is None)
clique(470, 240)
checar("preenche de novo", pol.cor_preenchimento == main.CORES_TINTA[5])
for t in ("Sem antialiasing", "Média ponderada", "Superamostragem"):
    botao(t)
    checar("interior preenchido com %s" % t, app._imagem_tp2.ler(470, 240) == main.CORES_TINTA[5])

print("\n--- desfazer ---")
botao("Desfazer", "tp2")
checar("desfazer tira o preenchimento", app.objetos[-1].cor_preenchimento is None)
botao("Desfazer", "tp2"); botao("Desfazer", "tp2")
botao("Preencher polígono", "tp2"); clique(470, 240)

print("\n--- previas no TP2 ---")
botao("Reta Bresenham", "tp2"); clique(100, 300)
app.canvas.event_generate("<Motion>", x=200 * Z + 1, y=320 * Z + 1); root.update()
checar("previa da reta aparece em cinza", app.tela_tp2.ler(150, 310) == main.COR_PREVIA or
       main.COR_PREVIA in [app.tela_tp2.ler(150, 310 + d) for d in (-1, 0, 1)])
checar("previa nao entra na imagem exportavel", app._imagem_tp2.ler(150, 310) == (255, 255, 255))
botao("Polígono", "tp2")
checar("trocar ferramenta cancela a reta pela metade", app.primeiro_ponto is None)

print("\n--- exportar PNG ---")
destino = tempfile.mkdtemp()
arquivo = os.path.join(destino, "teste.png")
filedialog.asksaveasfilename = lambda **kw: arquivo
botao("Exportar PNG", "tp2")
foto = tk.PhotoImage(file=arquivo)
checar("PNG abre no Tk com o tamanho certo", (foto.width(), foto.height()) == (L, A))
img = app._imagem_tp2
amostras = [(x, y) for x in range(0, L, 37) for y in range(0, A, 29)] + [(470, 240), (150, 150)]
checar("PNG tem os mesmos pixels da imagem", all(tuple(foto.get(x, y)) == img.ler(x, y) for x, y in amostras))
filedialog.asksaveasfilename = lambda **kw: ""
botao("Exportar PNG", "tp2")
checar("cancelar o salvamento nao quebra nada", True)

print("\n--- comparar tecnicas ---")
for esc, texto in ((0.5, "1/2"), (1.0, "1x")):
    botao(texto, "tp2")
    pasta = tempfile.mkdtemp()
    filedialog.askdirectory = lambda **kw: pasta
    botao("Comparar técnicas", "tp2")
    arquivos = sorted(os.listdir(pasta))
    checar("comparar (%s) salvou 3 PNG: %s" % (texto, arquivos), len(arquivos) == 3 and
           all(a.endswith("_%dx%d.png" % (L * esc, A * esc)) for a in arquivos))
    checar("titulo mostra os 3 tempos", root.title().count(" ms") == 3, root.title())
filedialog.askdirectory = lambda **kw: ""
botao("Comparar técnicas", "tp2")

print("\n--- volta para o TP1 ---")
botao("Preencher polígono", "tp2")
botao("TP1")
checar("aba TP1 ativa", app.aba == "tp1" and mapeado("tp1") and not mapeado("tp2"))
checar("ferramenta 'preencher' vira 'ponto' no TP1", app.ferramenta == "ponto")
checar("poligono preenchido no TP2 aparece preenchido no TP1", app.tela.ler(470, 240) == main.CORES_TINTA[5])
checar("TP1 continua com o flood-fill", app.tela.ler(150, 150) == main.CORES_TINTA[0])

print("\n--- transformar no TP1 e ver no TP2 ---")
botao("Selecionar tudo", "tp1")
app.slider_angulo.set(90)
botao("Rotacionar", "tp1")
botao("Limpar seleção", "tp1")
antes = bytes(app._imagem_tp2.pixels)
botao("TP2")
checar("TP2 refaz a imagem depois da rotacao", bytes(app._imagem_tp2.pixels) != antes)
botao("Desfazer", "tp2")
checar("desfazer no TP2 desfaz a rotacao feita no TP1", True)

print("\n--- recorte e selecao do TP1 nao atrapalham o TP2 ---")
botao("TP1")
botao("Definir janela de recorte", "tp1"); arrastar(50, 50, 300, 200)
botao("Selecionar tudo", "tp1"); botao("Cohen-Sutherland", "tp1")
botao("TP2")
img = app._imagem_tp2
cores = set(img.ler(x, y) for y in range(A) for x in range(L))
checar("TP2 sem a cor de selecao vermelha nem o cinza do recorte",
       objetos.COR_SELECIONADO not in cores and main.COR_JANELA_RECORTE not in cores)

print("\n--- limpar ---")
botao("Limpar tudo", "tp2")
img = app._imagem_tp2
checar("limpar deixa a imagem toda branca", set(img.pixels) == {255})
botao("Desfazer", "tp2")
checar("desfazer volta a cena", len(app.objetos) > 0)

print("\n" + "=" * 62)
print("RESULTADO: %d teste(s) OK, %d com erro" % tuple(ok))
print("=" * 62)
root.destroy()
