# TP1 e TP2 de Computacao Grafica - PUC Minas
# Alunos: Caio Gomes Alcantara Gloria (matricula 763989)
#         Lucas Araujo Barduino Rodrigues
#
# A ideia do trabalho e que a area de desenho seja uma matriz de pixels de
# verdade. Todos os algoritmos escrevem pixel por pixel nela, e a biblioteca
# grafica so serve pra abrir a janela e mostrar a imagem que ja ficou pronta.
# Nenhuma figura usa funcao pronta de linha ou de circulo.
#
# Tudo e feito no mouse. O teclado nao e usado pra nada, como o enunciado pede.
#
# No topo do painel ficam as abas TP1 e TP2. As duas usam a mesma cena:
# - TP1: transformacoes, rasterizacao, recorte e preenchimento (com cores).
# - TP2: a cena em traco preto, com e sem antialiasing, em varias resolucoes,
#        e exportacao em PNG.
#
# Pra rodar (na pasta do projeto):  python3 codigo/main.py

import copy
import math
import os
import time

os.environ.setdefault("TK_SILENCE_DEPRECATION", "1")

import tkinter as tk
from tkinter import filedialog

import cena
import objetos
import preenchimento
import rasterizacao
import recorte
import tela as tela_modulo
import transformacoes

# tamanho da matriz de pixels (a Area de Desenho)
LARGURA = 440
ALTURA = 300
ZOOM = 2

# limites
# objeto pode virar gigante, e nem adianta rasterizar o que esta fora da tela
AREA_VISIVEL = (-40, -40, LARGURA + 40, ALTURA + 40)
RAIO_MAXIMO = 4000

ALUNOS = ("Caio Gomes Alcântara Glória (763989)",
          "Lucas Araújo Barduino Rodrigues")
TITULOS = {"tp1": "TP1 Computação Gráfica - Algoritmos Unidade 1",
           "tp2": "TP2 Computação Gráfica - Rasterizador 2D com Antialiasing"}

# ferramentas de mouse que existem na aba do TP2
FERRAMENTAS_TP2 = ("reta_dda", "reta_bres", "circulo", "poligono", "preencher")

# TP2: nome de cada tecnica de antialiasing (o valor e o que o cena.py usa)
NOMES_TECNICA = {"nenhuma": "Sem antialiasing",
                 "superamostragem": "Superamostragem",
                 "ponderada": "Média ponderada"}

# TP2: resolucao da imagem em relacao a area de desenho. A imagem e mostrada
# ampliada pelo zoom ZOOM / escala, entao sempre ocupa a area inteira.
ESCALAS = ((0.25, "1/4"), (0.5, "1/2"), (1.0, "1x"), (2.0, "2x"))

# cores que o usuario pode escolher pra tinta do preenchimento
CORES_TINTA = [(255, 210, 0), (255, 140, 0), (230, 30, 30), (255, 120, 200),
               (60, 180, 75), (0, 130, 255), (150, 40, 180), (120, 120, 120)]

COR_JANELA_RECORTE = (0, 120, 255)
COR_RECORTADO = (150, 150, 150)   # cinza do que o recorte tirou
COR_RETANGULO = (130, 130, 130)
COR_PREVIA = (175, 175, 175)

def _hexa(cor):
    # Converte (R, G, B) pro formato "#rrggbb" que o Tk entende.
    return "#%02x%02x%02x" % cor


class Aplicacao(object):

    def __init__(self, root):
        self.root = root
        self.aba = "tp1"
        self.root.title(TITULOS[self.aba])

        self.tela = tela_modulo.Tela(LARGURA, ALTURA, ZOOM)

        # estado da aplicacao
        self.objetos = []                 # todos os objetos desenhados
        self.ferramenta = "ponto"
        self.janela_recorte = None        # (xmin, ymin, xmax, ymax)
        self.vertices_poligono = []       # poligono que ainda esta sendo clicado
        self.inicio_arrasto = None
        self.primeiro_ponto = None        # 1o clique da reta, esperando o 2o
        self.cor_tinta = CORES_TINTA[0]   # cor escolhida na paleta
        self._cache = None                # imagem pronta da cena
        self._assinatura_cache = None
        self.previa = None                # objeto "fantasma" enquanto desenha
        self.retangulo_temporario = None
        self.historico = []               # pra funcao desfazer
        self.mensagem = ""
        self.botoes_ferramenta = {}       # valor -> [(botao, texto do botao), ...]
        self.amostras = []                # quadradinhos das paletas de cor

        # estado do TP2
        self.tecnica = "superamostragem"
        self.escala = 1.0
        self._imagem_tp2 = None           # ultima imagem gerada (sem as previas)
        self._chave_tp2 = None            # com o que ela foi gerada
        self._tempo_tp2 = 0.0             # quanto tempo levou pra gerar

        self._montar_interface()
        self.escolher_tinta(self.cor_tinta)
        self.trocar_aba("tp1")

    # INTERFACE
    def _montar_interface(self):
        painel = tk.Frame(self.root, padx=6, pady=4)
        painel.pack(side="left", fill="y")
        self.painel = painel

        area = tk.Frame(self.root, padx=6, pady=4)
        area.pack(side="right", fill="both", expand=True)

        # --- abas TP1 / TP2 ---
        abas = tk.Frame(painel)
        abas.pack(fill="x", pady=(0, 4))
        self.botoes_aba = {}
        for i, (valor, texto) in enumerate((("tp1", "TP1"), ("tp2", "TP2"))):
            b = tk.Button(abas, text=texto, font=("Helvetica", 12, "bold"),
                          command=lambda v=valor: self.trocar_aba(v))
            b.grid(row=0, column=i, sticky="we", padx=1)
            abas.grid_columnconfigure(i, weight=1)
            self.botoes_aba[valor] = (b, texto)

        topo = tk.Frame(painel, bg="#e6f4ea", bd=1, relief="solid")
        topo.pack(fill="x", pady=(0, 4))

        self.rotulo_ferramenta = tk.Label(topo, text="", anchor="w",
                                          font=("Helvetica", 12, "bold"),
                                          bg="#e6f4ea", fg="#0b6b2f",
                                          padx=6, pady=1)
        self.rotulo_ferramenta.pack(fill="x", pady=(2, 0))

        tk.Label(topo, anchor="w", justify="left", font=("Helvetica", 10),
                 bg="#e6f4ea", fg="#14532d", padx=6, pady=1,
                 wraplength=252,
                 text="Alunos:\n" + "\n".join(ALUNOS)
                 ).pack(fill="x", pady=(0, 2))

        # --- area de desenho (a matriz de pixels) ---
        self.canvas = tk.Canvas(area, width=LARGURA * ZOOM, height=ALTURA * ZOOM,
                                highlightthickness=1, highlightbackground="#777",
                                bg="white", cursor="crosshair")
        self.canvas.pack()
        self.item_imagem = self.canvas.create_image(0, 0, anchor="nw")

        self.canvas.bind("<Button-1>", self.ao_pressionar)
        self.canvas.bind("<B1-Motion>", self.ao_arrastar)
        self.canvas.bind("<ButtonRelease-1>", self.ao_soltar)
        self.canvas.bind("<Motion>", self.ao_mover_mouse)
        self.canvas.bind("<Button-2>", self.ao_clique_direito)   # botao direito no mac
        self.canvas.bind("<Button-3>", self.ao_clique_direito)   # botao direito no windows/linux

        # cada aba tem o seu conteudo, e so o da aba ativa fica na tela
        self.conteudo = {"tp1": tk.Frame(painel), "tp2": tk.Frame(painel)}
        self._montar_tp1(self.conteudo["tp1"])
        self._montar_tp2(self.conteudo["tp2"])

        # linha invisivel com a largura da aba mais larga, pro painel nao
        # mudar de tamanho (e a area de desenho nao pular) ao trocar de aba
        self.root.update_idletasks()
        largura = max(f.winfo_reqwidth() for f in self.conteudo.values())
        tk.Frame(painel, width=largura, height=0).pack()

    def _montar_tp1(self, painel):
        # --- 1. desenhar ---
        f1 = self._secao(painel)
        self._botao_ferramenta(f1, "Ponto", "ponto", 0, 0)
        self._botao_ferramenta(f1, "Reta DDA", "reta_dda", 0, 1)
        self._botao_ferramenta(f1, "Reta Bresenham", "reta_bres", 1, 0)
        self._botao_ferramenta(f1, "Circunferência", "circulo", 1, 1)
        self._botao_ferramenta(f1, "Polígono", "poligono", 2, 0)
        self._botao(f1, "Fechar polígono", self.fechar_poligono, 2, 1)

        # --- 2. selecao ---
        f2 = self._secao(painel)
        self._botao_ferramenta(f2, "Selecionar", "selecao", 0, 0)
        self._botao_ferramenta(f2, "Mover (arrastar)", "mover", 0, 1)
        self._botao(f2, "Selecionar tudo", self.selecionar_tudo, 1, 0)
        self._botao(f2, "Limpar seleção", self.limpar_selecao, 1, 1)
        self._botao(f2, "Apagar selecionados", self.apagar_selecionados, 2, 0, 2)

        # --- 3. transformacoes (fatores vem dos sliders = mouse) ---
        f3 = self._secao(painel)
        self.slider_dx = self._slider(f3, "dx", -200, 200, 1, 0, 0)
        self.slider_dy = self._slider(f3, "dy", -200, 200, 1, 0, 1)
        self.slider_dx.set(40)
        self.slider_dy.set(20)
        self._botao(f3, "Transladar", self.transladar, 1, 0, 2)

        self.slider_angulo = self._slider(f3, "ângulo (graus)", -180, 180, 1, 2, 0, 2)
        self.slider_angulo.set(30)
        self._botao(f3, "Rotacionar", self.rotacionar, 3, 0, 2)

        self.slider_sx = self._slider(f3, "sx", 0.1, 3.0, 0.1, 4, 0)
        self.slider_sy = self._slider(f3, "sy", 0.1, 3.0, 0.1, 4, 1)
        self.slider_sx.set(1.5)
        self.slider_sy.set(1.5)
        self._botao(f3, "Escalar", self.escalar, 5, 0, 2)

        f3r = tk.Frame(f3)
        f3r.grid(row=6, column=0, columnspan=2, sticky="we")
        for i, eixo in enumerate(["x", "y", "xy"]):
            b = tk.Button(f3r, text="Reflexão " + eixo.upper(),
                          command=lambda e=eixo: self.refletir(e))
            b.grid(row=0, column=i, sticky="we", padx=1, pady=1)
            f3r.grid_columnconfigure(i, weight=1)

        # --- 4. recorte ---
        f4 = self._secao(painel)
        self._botao_ferramenta(f4, "Definir janela de recorte", "janela", 0, 0, 2)
        self._botao(f4, "Cohen-Sutherland", lambda: self.recortar("cs"), 1, 0, 2)
        self._botao(f4, "Liang-Barsky", lambda: self.recortar("lb"), 2, 0, 2)

        # --- 5. preenchimento de area ---
        f5 = self._secao(painel)
        self._paleta(f5, 0)
        self._botao_ferramenta(f5, "Flood-Fill", "flood", 1, 0)
        self._botao_ferramenta(f5, "Boundary-Fill", "boundary", 1, 1)

        # --- 6. geral ---
        f6 = self._secao(painel)
        self._botao(f6, "Desfazer", self.desfazer, 0, 0)
        self._botao(f6, "Limpar tudo", self.limpar_tudo, 0, 1)

    def _montar_tp2(self, painel):
        # --- 1. desenhar a cena (traco preto em fundo branco) ---
        f1 = self._secao(painel)
        self._botao_ferramenta(f1, "Reta DDA", "reta_dda", 0, 0)
        self._botao_ferramenta(f1, "Reta Bresenham", "reta_bres", 0, 1)
        self._botao_ferramenta(f1, "Circunferência", "circulo", 1, 0)
        self._botao_ferramenta(f1, "Polígono", "poligono", 1, 1)
        self._botao(f1, "Fechar polígono", self.fechar_poligono, 2, 0)
        self._botao_ferramenta(f1, "Preencher polígono", "preencher", 2, 1)
        self._paleta(f1, 3)

        # --- 2. antialiasing ---
        f2 = self._secao(painel)
        self.botoes_tecnica = {}
        for valor, linha, coluna, colunas in (("nenhuma", 0, 0, 2),
                                              ("superamostragem", 1, 0, 1),
                                              ("ponderada", 1, 1, 1)):
            b = self._botao(f2, NOMES_TECNICA[valor],
                            lambda v=valor: self.trocar_tecnica(v), linha, coluna, colunas)
            self.botoes_tecnica[valor] = (b, NOMES_TECNICA[valor])
        self.slider_k = self._slider(f2, "fator k (k x k amostras por pixel)", 2, 4, 1, 2, 0, 2)
        self.slider_k.set(3)
        self.slider_k.config(command=lambda valor: self.desenhar())

        # --- 3. resolucao da imagem ---
        f3 = self._secao(painel)
        tk.Label(f3, text="resolução da imagem", font=("Helvetica", 9)
                 ).grid(row=0, column=0, columnspan=2, sticky="w")
        f3r = tk.Frame(f3)
        f3r.grid(row=1, column=0, columnspan=2, sticky="we")
        self.botoes_escala = {}
        for i, (escala, texto) in enumerate(ESCALAS):
            b = tk.Button(f3r, text=texto, command=lambda e=escala: self.trocar_escala(e))
            b.grid(row=0, column=i, sticky="we", padx=1, pady=1)
            f3r.grid_columnconfigure(i, weight=1)
            self.botoes_escala[escala] = (b, texto)
        self.rotulo_imagem = tk.Label(f3, text="", font=("Helvetica", 9), anchor="w",
                                      justify="left")
        self.rotulo_imagem.grid(row=2, column=0, columnspan=2, sticky="we")

        # --- 4. imagem ---
        f4 = self._secao(painel)
        self._botao(f4, "Exportar PNG", self.exportar_png, 0, 0)
        self._botao(f4, "Comparar técnicas", self.comparar_tecnicas, 0, 1)

        # --- 5. geral ---
        f5 = self._secao(painel)
        self._botao(f5, "Desfazer", self.desfazer, 0, 0)
        self._botao(f5, "Limpar tudo", self.limpar_tudo, 0, 1)

    def _paleta(self, pai, linha):
        # Fileira de cores da tinta. As duas abas tem uma, e as duas mostram a
        # mesma cor escolhida.
        paleta = tk.Frame(pai)
        paleta.grid(row=linha, column=0, columnspan=2, pady=(0, 3))
        for i, cor in enumerate(CORES_TINTA):
            amostra = tk.Canvas(paleta, width=20, height=16, bg=_hexa(cor),
                                highlightthickness=2,
                                highlightbackground="#e6f4ea", cursor="hand2")
            amostra.grid(row=0, column=i, padx=1)
            amostra.bind("<Button-1>", lambda e, c=cor: self.escolher_tinta(c))
            self.amostras.append((amostra, cor))

    def escolher_tinta(self, cor):
        # Marca na paleta qual cor de tinta esta valendo.
        self.cor_tinta = cor
        for amostra, c in self.amostras:
            amostra.config(highlightbackground="#0b6b2f" if c == cor else "#e6f4ea")

    def _secao(self, pai):
        # Cada grupo de botoes fica dentro de uma caixinha fechada.
        frame = tk.Frame(pai, padx=4, pady=2, bd=2, relief="groove")
        frame.pack(fill="x", pady=2)
        frame.grid_columnconfigure(0, weight=1)
        frame.grid_columnconfigure(1, weight=1)
        return frame

    def _botao(self, pai, texto, comando, linha, coluna, largura_colunas=1):
        b = tk.Button(pai, text=texto, command=comando)
        b.grid(row=linha, column=coluna, columnspan=largura_colunas,
               sticky="we", padx=1, pady=1)
        return b

    def _botao_ferramenta(self, pai, texto, valor, linha, coluna, largura_colunas=1):
        b = tk.Button(pai, text="  " + texto,
                      command=lambda: self.trocar_ferramenta(valor))
        b.grid(row=linha, column=coluna, columnspan=largura_colunas,
               sticky="we", padx=1, pady=1)
        # a mesma ferramenta pode ter botao nas duas abas
        self.botoes_ferramenta.setdefault(valor, []).append((b, texto))
        return b

    def _marcar(self, botoes, ativo):
        # Poe a seta e afunda o botao escolhido de um grupo; os outros voltam ao normal.
        for valor, (botao, texto) in botoes.items():
            marcado = (valor == ativo)
            botao.config(text=("> " if marcado else "  ") + texto,
                         relief="sunken" if marcado else "raised")

    def _slider(self, pai, rotulo, minimo, maximo, passo, linha, coluna, largura_colunas=1):
        s = tk.Scale(pai, from_=minimo, to=maximo, resolution=passo,
                     orient="horizontal", label=rotulo, length=112,
                     font=("Helvetica", 9), sliderlength=14, width=9)
        s.grid(row=linha, column=coluna, columnspan=largura_colunas,
               sticky="we", padx=1)
        return s

    # DESENHO (joga tudo na matriz de pixels e manda pra tela)
    def desenhar(self):
        if self.aba == "tp2":
            self._desenhar_tp2()
            return

        assinatura = self._assinatura_da_cena()
        if assinatura == self._assinatura_cache and self._cache is not None:
            self.tela.pixels[:] = self._cache
        else:
            self.tela.limpar()

            # a janela de recorte vai primeiro, pra ficar "atras" dos objetos
            if self.janela_recorte is not None:
                self._retangulo_tracejado(self.janela_recorte, COR_JANELA_RECORTE)

            for obj in self.objetos:
                if not isinstance(obj, objetos.Preenchimento):
                    self._rasterizar(obj, obj.cor())

            # a tinta vem por ultimo: ela precisa das bordas ja desenhadas
            for obj in self.objetos:
                if isinstance(obj, objetos.Preenchimento):
                    self._aplicar_preenchimento(obj)

            self._cache = bytes(self.tela.pixels)
            self._assinatura_cache = assinatura

        if self.previa is not None:
            self._rasterizar(self.previa, COR_PREVIA)

        if self.primeiro_ponto is not None:
            self.tela.pinta_bloco(self.primeiro_ponto[0], self.primeiro_ponto[1],
                                  objetos.COR_PONTO, 1)

        # poligono em construcao: mostra os vertices ja clicados
        if self.vertices_poligono:
            vs = self.vertices_poligono
            for i in range(len(vs) - 1):
                self._pintar(rasterizacao.bresenham_reta(vs[i][0], vs[i][1],
                                                         vs[i + 1][0], vs[i + 1][1]),
                             COR_PREVIA)
            for (vx, vy) in vs:
                self.tela.pinta_bloco(vx, vy, objetos.COR_POLIGONO, 1)

        if self.retangulo_temporario is not None:
            self._retangulo_tracejado(self.retangulo_temporario, COR_RETANGULO)

        self.canvas.itemconfigure(self.item_imagem, image=self.tela.gerar_imagem())

    def ajustar_a_tela(self):

        global LARGURA, ALTURA, AREA_VISIVEL
        self.root.update_idletasks()

        sobra_x = self.root.winfo_screenwidth() - self.painel.winfo_reqwidth() - 50
        altura_tela = self.root.winfo_screenheight()
        sobra_y = max(altura_tela - 180, self.painel.winfo_reqheight())
        sobra_y = min(sobra_y, altura_tela - 120)

        # multiplo de 4, pra imagem do TP2 em 1/4 da resolucao fechar certinho
        LARGURA = max(400, int(sobra_x // ZOOM)) // 4 * 4
        ALTURA = max(260, int(sobra_y // ZOOM)) // 4 * 4
        AREA_VISIVEL = (-40, -40, LARGURA + 40, ALTURA + 40)

        self.tela = tela_modulo.Tela(LARGURA, ALTURA, ZOOM)
        self._cache = None            # a matriz mudou de tamanho
        self.canvas.config(width=LARGURA * ZOOM, height=ALTURA * ZOOM)
        self.desenhar()

    def _assinatura_da_cena(self):
        itens = []
        for o in self.objetos:
            itens.append((o.__class__.__name__, o.selecionado, o.cor(),
                          getattr(o, "algoritmo", None),
                          getattr(o, "cor_borda", None),
                          getattr(o, "recorte", None),
                          getattr(o, "cor_preenchimento", None),
                          tuple(o.pontos_controle())))
        return (self.janela_recorte, tuple(itens))

    def _aplicar_preenchimento(self, obj):
        # Roda o algoritmo de preenchimento em cima da matriz de pixels.
        if obj.algoritmo == "flood":
            preenchimento.flood_fill(self.tela, obj.x, obj.y,
                                     obj.cor_preenchimento)
        else:
            preenchimento.boundary_fill(self.tela, obj.x, obj.y,
                                        obj.cor_preenchimento, obj.cor_borda)
        if obj.selecionado:
            self.tela.pinta_bloco(obj.x, obj.y, objetos.COR_SELECIONADO, 1)

    def _cor_da_borda(self, x, y):
        # Descobre sozinho qual e a cor da borda da regiao clicada.
        # Sai do ponto clicado andando nas quatro direcoes e anota a primeira
        # cor diferente do fundo que acha em cada uma. A cor que mais aparecer
        # e a borda. Assim o usuario so precisa clicar dentro da figura, sem
        # ter que acertar o pixel da borda.
        achadas = []
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            px, py = int(x), int(y)
            while self.tela.dentro(px, py):
                cor = self.tela.ler(px, py)
                if cor != (255, 255, 255):
                    achadas.append(cor)
                    break
                px += dx
                py += dy
        if not achadas:
            return None
        return max(set(achadas), key=achadas.count)

    def _pintar(self, pixels, cor):
        for (x, y) in pixels:
            self.tela.pinta(x, y, cor)

    def _rasterizar(self, obj, cor):
        # Escolhe o algoritmo de rasterizacao certo pra cada tipo de objeto.
        if isinstance(obj, objetos.Ponto):
            # ponto recortado que caiu fora da janela fica cinza
            if obj.recorte and not self._dentro_da_janela(obj.x, obj.y):
                cor = COR_RECORTADO
            self.tela.pinta_bloco(obj.x, obj.y, cor, 1)

        elif isinstance(obj, objetos.Reta):
            self._reta_recortada(obj, obj.x1, obj.y1, obj.x2, obj.y2,
                                 obj.algoritmo, cor)

        elif isinstance(obj, objetos.Circunferencia):
            if obj.raio <= RAIO_MAXIMO:
                self._pintar(rasterizacao.bresenham_circunferencia(obj.xc, obj.yc,
                                                                   obj.raio), cor)

        elif isinstance(obj, objetos.Poligono):
            # poligono preenchido na aba do TP2 aparece preenchido aqui tambem
            if obj.cor_preenchimento is not None:
                preenchimento.scanline(self.tela, obj.vertices, obj.cor_preenchimento)
            for (a, b) in obj.arestas():
                self._reta_recortada(obj, a[0], a[1], b[0], b[1],
                                     obj.algoritmo, cor)

    def _dentro_da_janela(self, x, y):
        if self.janela_recorte is None:
            return True
        xmin, ymin, xmax, ymax = self.janela_recorte
        return xmin <= x <= xmax and ymin <= y <= ymax

    def _reta_recortada(self, obj, x1, y1, x2, y2, algoritmo, cor):
        # objeto que ainda nao foi recortado: desenha normal e pronto
        if not obj.recorte or self.janela_recorte is None:
            self._pintar(self._pixels_da_reta(x1, y1, x2, y2, algoritmo), cor)
            return

        # objeto recortado: pinta a reta inteira de cinza e depois passa por
        # cima, na cor certa, so o pedaco que sobrou dentro da janela
        self._pintar(self._pixels_da_reta(x1, y1, x2, y2, algoritmo),
                     COR_RECORTADO)
        funcao = (recorte.cohen_sutherland if obj.recorte == "cs"
                  else recorte.liang_barsky)
        sobrou = funcao(x1, y1, x2, y2, self.janela_recorte)
        if sobrou is not None:
            self._pintar(self._pixels_da_reta(sobrou[0], sobrou[1],
                                              sobrou[2], sobrou[3],
                                              algoritmo), cor)

    def _pixels_da_reta(self, x1, y1, x2, y2, algoritmo):

        visivel = recorte.cohen_sutherland(x1, y1, x2, y2, AREA_VISIVEL)
        if visivel is None:
            return []
        x1, y1, x2, y2 = visivel
        if algoritmo == "dda":
            return rasterizacao.dda(x1, y1, x2, y2)
        return rasterizacao.bresenham_reta(x1, y1, x2, y2)

    def _retangulo_tracejado(self, regiao, cor):
        # Retangulo pontilhado, so pra marcar janela de recorte e area de selecao.
        xmin, ymin, xmax, ymax = regiao
        pixels = []
        pixels += rasterizacao.bresenham_reta(xmin, ymin, xmax, ymin)
        pixels += rasterizacao.bresenham_reta(xmax, ymin, xmax, ymax)
        pixels += rasterizacao.bresenham_reta(xmax, ymax, xmin, ymax)
        pixels += rasterizacao.bresenham_reta(xmin, ymax, xmin, ymin)
        for i, (x, y) in enumerate(pixels):
            if (i // 4) % 2 == 0:          # pula uns pixels pra virar tracejado
                self.tela.pinta(x, y, cor)

    def avisar(self, texto):
        # Mostra o aviso na barra de titulo, pra nao poluir o painel.
        self.mensagem = texto
        self.root.title(TITULOS[self.aba] + ("   |   " + texto if texto else ""))

    # MOUSE
    def coordenada(self, evento):
        # Converte o pixel da janela pro pixel da matriz (por causa do zoom).
        return (int(evento.x // ZOOM), int(evento.y // ZOOM))

    def trocar_ferramenta(self, nome):
        self.ferramenta = nome
        self.avisar("")
        self.primeiro_ponto = None
        self.previa = None
        if nome != "poligono":
            self.vertices_poligono = []
        self._destacar_ferramenta()
        self.desenhar()

    def _destacar_ferramenta(self):
        # Poe uma seta no botao da ferramenta ativa e escreve o nome dela no
        # topo do painel.
        for valor, botoes in self.botoes_ferramenta.items():
            ativa = (valor == self.ferramenta)
            for botao, texto in botoes:
                botao.config(text=("> " if ativa else "  ") + texto,
                             relief="sunken" if ativa else "raised")
        nome = self.botoes_ferramenta[self.ferramenta][0][1]
        self.rotulo_ferramenta.config(text="Ferramenta ativa: " + nome)

    def ao_pressionar(self, evento):
        x, y = self.coordenada(evento)
        self.avisar("")
        f = self.ferramenta

        if f == "ponto":
            self.salvar_historico()
            self.objetos.append(objetos.Ponto(x, y))
            self.desenhar()

        elif f == "poligono":
            self.vertices_poligono.append((x, y))
            self.desenhar()

        elif f == "preencher":
            self.preencher_poligono(x, y)

        elif f == "flood":
            self.salvar_historico()
            self.objetos.append(objetos.Preenchimento(x, y, self.cor_tinta, "flood"))
            self.avisar("Flood-Fill aplicado")
            self.desenhar()

        elif f == "boundary":
            # um clique so: o programa descobre a cor da borda sozinho
            cor = self._cor_da_borda(x, y)
            if cor is None:
                self.avisar("desenhe alguma figura antes de preencher")
            elif cor == self.cor_tinta:
                self.avisar("escolha uma tinta de cor diferente da borda")
            else:
                self.salvar_historico()
                self.objetos.append(
                    objetos.Preenchimento(x, y, self.cor_tinta, "boundary", cor))
                self.avisar("Boundary-Fill aplicado")
            self.desenhar()

        elif f in ("reta_dda", "reta_bres"):
            # a reta nasce de DOIS cliques: o 1o marca o inicio, o 2o fecha
            if self.primeiro_ponto is None:
                self.primeiro_ponto = (x, y)
                self.avisar("agora clique no segundo ponto da reta")
            elif (x, y) != self.primeiro_ponto:
                self.salvar_historico()
                x0, y0 = self.primeiro_ponto
                alg = "dda" if f == "reta_dda" else "bresenham"
                self.objetos.append(objetos.Reta(x0, y0, x, y, alg))
                self.primeiro_ponto = None
                self.previa = None
                self.avisar("reta criada")
            self.desenhar()

        else:
            self.inicio_arrasto = (x, y)
            if self.ferramenta == "mover":
                if not any(o.selecionado for o in self.objetos):
                    self.avisar("selecione algum objeto antes de mover")
                    self.inicio_arrasto = None
                else:
                    self.salvar_historico()
            self.desenhar()

    def ao_arrastar(self, evento):
        if self.inicio_arrasto is None:
            return
        x, y = self.coordenada(evento)
        x0, y0 = self.inicio_arrasto
        f = self.ferramenta

        if f == "circulo":
            self.previa = objetos.Circunferencia(x0, y0, math.hypot(x - x0, y - y0))
        elif f in ("selecao", "janela"):
            self.retangulo_temporario = self._normalizar(x0, y0, x, y)
        elif f == "mover":
            # a translacao usa exatamente o quanto o mouse andou
            self._aplicar_nos_selecionados(transformacoes.translacao(x - x0, y - y0))
            self.inicio_arrasto = (x, y)

        self.desenhar()

    def ao_soltar(self, evento):
        if self.inicio_arrasto is None:
            return
        x, y = self.coordenada(evento)
        x0, y0 = self.inicio_arrasto
        f = self.ferramenta

        if f == "circulo":
            raio = math.hypot(x - x0, y - y0)
            if raio >= 1:
                self.salvar_historico()
                self.objetos.append(objetos.Circunferencia(x0, y0, raio))
            else:
                self.avisar("arraste para fora do centro para definir o raio")

        elif f == "selecao":
            self.selecionar_na_regiao(self._normalizar(x0, y0, x, y))

        elif f == "janela":
            regiao = self._normalizar(x0, y0, x, y)
            if (regiao[2] - regiao[0]) > 2 and (regiao[3] - regiao[1]) > 2:
                self.salvar_historico()
                self.janela_recorte = regiao
                self.avisar("janela de recorte definida")
            else:
                self.avisar("arraste um retângulo maior")

        self.inicio_arrasto = None
        self.previa = None
        self.retangulo_temporario = None
        self.desenhar()

    def ao_mover_mouse(self, evento):
        # Entre o 1o e o 2o clique, a reta acompanha o mouse em cinza.
        if self.primeiro_ponto is None:
            return
        x, y = self.coordenada(evento)
        if self.previa is not None and (self.previa.x2, self.previa.y2) == (x, y):
            return              # o mouse nao mudou de pixel, nao precisa redesenhar
        x0, y0 = self.primeiro_ponto
        alg = "dda" if self.ferramenta == "reta_dda" else "bresenham"
        self.previa = objetos.Reta(x0, y0, x, y, alg)
        self.desenhar()

    def ao_clique_direito(self, evento):
        # Botao direito fecha o poligono que esta sendo desenhado.
        if self.ferramenta == "poligono":
            self.fechar_poligono()

    def _normalizar(self, x0, y0, x1, y1):
        # Deixa sempre no formato (xmin, ymin, xmax, ymax).
        return (min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))

    # SELECAO POR REGIAO RETANGULAR
    def selecionar_na_regiao(self, regiao):
        xmin, ymin, xmax, ymax = regiao
        # se o usuario so clicou (retangulo minusculo), da uma folga de 3 pixels
        if (xmax - xmin) < 3 and (ymax - ymin) < 3:
            regiao = (xmin - 3, ymin - 3, xmax + 3, ymax + 3)

        for obj in self.objetos:
            obj.selecionado = self._esta_na_regiao(obj, regiao)

        quantidade = len([o for o in self.objetos if o.selecionado])
        self.avisar("%d objeto(s) selecionado(s)" % quantidade)

    def _esta_na_regiao(self, obj, regiao):
        # Objeto entra na selecao se qualquer parte dele estiver no retangulo.
        xmin, ymin, xmax, ymax = regiao

        if isinstance(obj, (objetos.Ponto, objetos.Preenchimento)):
            return xmin <= obj.x <= xmax and ymin <= obj.y <= ymax

        if isinstance(obj, objetos.Reta):
            # reaproveita o recorte: se sobra pedaco da reta, ela cruza a regiao
            return recorte.cohen_sutherland(obj.x1, obj.y1, obj.x2, obj.y2,
                                            regiao) is not None

        if isinstance(obj, objetos.Circunferencia):
            # a borda cruza o retangulo quando o raio fica entre a menor e a
            # maior distancia do centro ate esse retangulo
            dx = max(xmin - obj.xc, 0, obj.xc - xmax)
            dy = max(ymin - obj.yc, 0, obj.yc - ymax)
            mais_perto = math.hypot(dx, dy)
            mais_longe = max(math.hypot(obj.xc - px, obj.yc - py)
                             for px in (xmin, xmax) for py in (ymin, ymax))
            return mais_perto <= obj.raio <= mais_longe

        if isinstance(obj, objetos.Poligono):
            for (a, b) in obj.arestas():
                if recorte.cohen_sutherland(a[0], a[1], b[0], b[1], regiao) is not None:
                    return True
            return False

        return False

    def selecionar_tudo(self):
        for obj in self.objetos:
            obj.selecionado = True
        self.avisar("tudo selecionado")
        self.desenhar()

    def limpar_selecao(self):
        for obj in self.objetos:
            obj.selecionado = False
        self.desenhar()

    def apagar_selecionados(self):
        if not any(o.selecionado for o in self.objetos):
            self.avisar("não tem nada selecionado")
            self.desenhar()
            return
        self.salvar_historico()
        self.objetos = [o for o in self.objetos if not o.selecionado]
        self.desenhar()

    # TRANSFORMACOES GEOMETRICAS
    def _selecionados(self):
        return [o for o in self.objetos if o.selecionado]

    def _aplicar_nos_selecionados(self, matriz, usar_centro=False):
        selecionados = self._selecionados()
        if not selecionados:
            self.avisar("selecione algum objeto primeiro")
            return False

        if usar_centro:
            todos_os_pontos = []
            for obj in selecionados:
                todos_os_pontos.extend(obj.pontos_controle())
            cx, cy = transformacoes.centro(todos_os_pontos)
            matriz = transformacoes.em_torno_de(matriz, cx, cy)

        for obj in selecionados:
            obj.set_pontos_controle(
                transformacoes.aplicar(matriz, obj.pontos_controle()))
        return True

    def _transformar(self, matriz, usar_centro, mensagem):
        # Salva no historico e aplica a matriz no que estiver selecionado.
        if not self._selecionados():
            self.avisar("selecione algum objeto primeiro")
            self.desenhar()
            return
        self.salvar_historico()
        self._aplicar_nos_selecionados(matriz, usar_centro)
        self.avisar(mensagem)
        self.desenhar()

    def transladar(self):
        dx = self.slider_dx.get()
        dy = self.slider_dy.get()
        self._transformar(transformacoes.translacao(dx, dy), False,
                          "translação dx=%g dy=%g" % (dx, dy))

    def rotacionar(self):
        angulo = self.slider_angulo.get()
        self._transformar(transformacoes.rotacao(angulo), True,
                          "rotação de %g graus" % angulo)

    def escalar(self):
        sx = self.slider_sx.get()
        sy = self.slider_sy.get()
        self._transformar(transformacoes.escala(sx, sy), True,
                          "escala sx=%g sy=%g" % (sx, sy))

    def refletir(self, eixo):
        self._transformar(transformacoes.reflexao(eixo), True,
                          "reflexão em %s" % eixo.upper())

    # RECORTE
    def recortar(self, algoritmo):
        if self.janela_recorte is None:
            self.avisar("defina a janela de recorte antes")
            self.desenhar()
            return
        if not self._selecionados():
            self.avisar("selecione o que você quer recortar")
            self.desenhar()
            return

        nome = "Cohen-Sutherland" if algoritmo == "cs" else "Liang-Barsky"
        self.salvar_historico()

        # o recorte nao apaga nada. ele so marca o objeto com o algoritmo
        # usado, e na hora de desenhar o pedaco que ficou fora da janela sai
        # em CINZA e o que ficou dentro sai na cor normal. assim da pra ver
        # exatamente o que o algoritmo cortou.
        circunferencias = 0
        for obj in self._selecionados():
            obj.recorte = algoritmo
            if isinstance(obj, objetos.Circunferencia):
                circunferencias += 1

        aviso = "recorte com %s: o que ficou fora está em cinza" % nome
        if circunferencias:
            aviso += (". a circunferência não muda: os dois algoritmos são "
                      "de recorte de RETA")
        self.avisar(aviso)
        self.desenhar()

    # ABAS
    def trocar_aba(self, aba):
        self.aba = aba
        for frame in self.conteudo.values():
            frame.pack_forget()
        self.conteudo[aba].pack(fill="x")
        self._marcar(self.botoes_aba, aba)

        # no macOS, botao que aparece depois que a janela ja esta ativa fica
        # cinza (cor de janela inativa); o evento <Activate> acerta a cor
        self.root.update_idletasks()
        self._ativar_botoes(self.conteudo[aba])

        # se a ferramenta atual nao existe na outra aba, troca por uma que existe
        if aba == "tp2" and self.ferramenta not in FERRAMENTAS_TP2:
            self.ferramenta = "reta_bres"
        elif aba == "tp1" and self.ferramenta == "preencher":
            self.ferramenta = "ponto"

        self.inicio_arrasto = None
        self.retangulo_temporario = None
        self.trocar_ferramenta(self.ferramenta)

    def _ativar_botoes(self, widget):
        for filho in widget.winfo_children():
            if isinstance(filho, tk.Button):
                filho.event_generate("<Activate>")
            self._ativar_botoes(filho)

    # TP2: RASTERIZACAO COM ANTIALIASING
    def trocar_tecnica(self, tecnica):
        self.tecnica = tecnica
        self.desenhar()

    def trocar_escala(self, escala):
        self.escala = escala
        self.desenhar()

    def _desenhar_tp2(self):
        self._marcar(self.botoes_tecnica, self.tecnica)
        self._marcar(self.botoes_escala, self.escala)
        k = int(self.slider_k.get())

        # so rasteriza de novo quando a cena ou alguma opcao mudou
        chave = (self._assinatura_da_cena(), LARGURA, ALTURA,
                 self.escala, self.tecnica, k)
        if chave != self._chave_tp2:
            inicio = time.perf_counter()
            self._imagem_tp2 = cena.renderizar(self.objetos, LARGURA, ALTURA,
                                               self.escala, self.tecnica, k)
            self._tempo_tp2 = time.perf_counter() - inicio
            self._chave_tp2 = chave

        imagem = self._imagem_tp2
        texto = "imagem %d x %d px, gerada em %.0f ms" % (
            imagem.largura, imagem.altura, self._tempo_tp2 * 1000)
        self.rotulo_imagem.config(text=texto)

        # copia a imagem pronta numa matriz com o zoom certo, pra ela ocupar a
        # area de desenho inteira em qualquer resolucao
        self.tela_tp2 = tela_modulo.Tela(imagem.largura, imagem.altura,
                                         int(ZOOM / self.escala))
        self.tela_tp2.pixels[:] = imagem.pixels

        # o que ainda esta sendo desenhado aparece por cima, em cinza
        for obj in self._objetos_em_construcao():
            cena.desenhar_objeto(self.tela_tp2, obj, self.escala, 1, COR_PREVIA)

        self.canvas.itemconfigure(self.item_imagem, image=self.tela_tp2.gerar_imagem())

    def _objetos_em_construcao(self):
        # Previa da reta/circunferencia e o poligono que ainda esta sendo clicado.
        extras = []
        if self.previa is not None:
            extras.append(self.previa)
        if self.primeiro_ponto is not None:
            extras.append(objetos.Ponto(*self.primeiro_ponto))
        vs = self.vertices_poligono
        for i in range(len(vs) - 1):
            extras.append(objetos.Reta(vs[i][0], vs[i][1], vs[i + 1][0], vs[i + 1][1],
                                       "bresenham"))
        for (vx, vy) in vs:
            extras.append(objetos.Ponto(vx, vy))
        return extras

    def preencher_poligono(self, x, y):
        # Preenche (ou tira o preenchimento) do poligono clicado. Se tiver um
        # em cima do outro, vale o que foi desenhado por ultimo.
        for obj in reversed(self.objetos):
            if (isinstance(obj, objetos.Poligono) and
                    preenchimento.dentro_do_poligono(x, y, obj.vertices)):
                self.salvar_historico()
                if obj.cor_preenchimento == self.cor_tinta:
                    obj.cor_preenchimento = None
                    self.avisar("preenchimento removido")
                else:
                    obj.cor_preenchimento = self.cor_tinta
                    self.avisar("polígono preenchido (scanline)")
                self.desenhar()
                return
        self.avisar("clique dentro de um polígono")
        self.desenhar()

    def _nome_do_arquivo(self, tecnica, imagem):
        nome = {"nenhuma": "sem_antialiasing",
                "superamostragem": "superamostragem_k%d" % int(self.slider_k.get()),
                "ponderada": "media_ponderada_k%d" % int(self.slider_k.get())}[tecnica]
        return "tp2_%s_%dx%d.png" % (nome, imagem.largura, imagem.altura)

    def exportar_png(self):
        # Salva a imagem que esta na tela, na resolucao escolhida (item g).
        self.desenhar()                   # garante que a imagem esta em dia
        imagem = self._imagem_tp2
        caminho = filedialog.asksaveasfilename(
            title="Exportar imagem", defaultextension=".png",
            initialfile=self._nome_do_arquivo(self.tecnica, imagem),
            filetypes=[("Imagem PNG", "*.png")])
        if not caminho:
            return
        imagem.salvar_png(caminho)
        self.avisar("imagem salva em " + os.path.basename(caminho))

    def comparar_tecnicas(self):
        # Gera a mesma cena com as 3 tecnicas, na resolucao e no k escolhidos,
        # salva as 3 imagens e mostra quanto tempo cada uma levou (item e).
        pasta = filedialog.askdirectory(title="Pasta para salvar as 3 imagens")
        if not pasta:
            return
        k = int(self.slider_k.get())
        tempos = []
        for tecnica in cena.TECNICAS:
            inicio = time.perf_counter()
            imagem = cena.renderizar(self.objetos, LARGURA, ALTURA,
                                     self.escala, tecnica, k)
            tempo = time.perf_counter() - inicio
            imagem.salvar_png(os.path.join(pasta, self._nome_do_arquivo(tecnica, imagem)))
            tempos.append("%s: %.0f ms" % (NOMES_TECNICA[tecnica], tempo * 1000))
        self.avisar("3 imagens salvas.  " + ",  ".join(tempos))
        self.desenhar()

    # GERAL
    def fechar_poligono(self):
        if len(self.vertices_poligono) >= 3:
            self.salvar_historico()
            self.objetos.append(objetos.Poligono(self.vertices_poligono))
            self.vertices_poligono = []
            self.avisar("polígono criado")
        else:
            self.avisar("clique em pelo menos 3 vértices")
        self.desenhar()

    def salvar_historico(self):
        self.historico.append((copy.deepcopy(self.objetos), self.janela_recorte))
        if len(self.historico) > 30:
            self.historico.pop(0)

    def desfazer(self):
        if not self.historico:
            self.avisar("nada para desfazer")
        else:
            self.objetos, self.janela_recorte = self.historico.pop()
            self.avisar("desfeito")
        self.vertices_poligono = []
        self.desenhar()

    def limpar_tudo(self):
        self.salvar_historico()
        self.objetos = []
        self.vertices_poligono = []
        self.janela_recorte = None
        self.avisar("tela limpa")
        self.desenhar()


def maximizar(root):
    root.geometry("+0+0")
    try:
        root.state("zoomed")                 # Windows e macOS
        return
    except tk.TclError:
        pass
    try:
        root.attributes("-zoomed", True)    
    except tk.TclError:
        pass          


def main():
    root = tk.Tk()
    aplicacao = Aplicacao(root)
    aplicacao.ajustar_a_tela() 
    maximizar(root)
    root.resizable(False, False)
    root.mainloop()


if __name__ == "__main__":
    main()
