
# Estrutura de dados do desenho (item d do enunciado): ponto, reta,
# circunferencia, poligono e preenchimento.
#


import math

# cores (R, G, B) - cada tipo tem a sua pra ficar facil de diferenciar na tela
COR_PONTO = (20, 20, 20)
COR_DDA = (0, 90, 200)         
COR_BRESENHAM = (0, 150, 60)   
COR_CIRCUNFERENCIA = (150, 40, 180)
COR_POLIGONO = (220, 120, 0)
COR_SELECIONADO = (230, 20, 20)  


class Objeto(object):
    # Base comum: guarda se o objeto esta selecionado e qual a cor dele.

    def __init__(self, cor_base):
        self.cor_base = cor_base
        self.selecionado = False
        # guarda qual algoritmo de recorte foi aplicado neste objeto
        # ("cs" ou "lb"). serve pra desenhar em cinza o que ficou de fora.
        self.recorte = None

    def cor(self):
        return COR_SELECIONADO if self.selecionado else self.cor_base

    def pontos_controle(self):
        raise NotImplementedError

    def set_pontos_controle(self, pontos):
        raise NotImplementedError


class Ponto(Objeto):
    def __init__(self, x, y):
        Objeto.__init__(self, COR_PONTO)
        self.x = float(x)
        self.y = float(y)

    def pontos_controle(self):
        return [(self.x, self.y)]

    def set_pontos_controle(self, pontos):
        self.x, self.y = pontos[0]

    def __repr__(self):
        return "Ponto(%.1f, %.1f)" % (self.x, self.y)


class Reta(Objeto):
    def __init__(self, x1, y1, x2, y2, algoritmo="dda"):
        cor = COR_DDA if algoritmo == "dda" else COR_BRESENHAM
        Objeto.__init__(self, cor)
        self.x1 = float(x1)
        self.y1 = float(y1)
        self.x2 = float(x2)
        self.y2 = float(y2)
        self.algoritmo = algoritmo   # "dda" ou "bresenham"

    def pontos_controle(self):
        return [(self.x1, self.y1), (self.x2, self.y2)]

    def set_pontos_controle(self, pontos):
        (self.x1, self.y1), (self.x2, self.y2) = pontos

    def __repr__(self):
        return "Reta(%s)" % self.algoritmo


class Circunferencia(Objeto):
    # Guardo o centro E um ponto da borda. Parece estranho, mas e o que deixa
    # escala, rotacao e reflexao funcionarem

    def __init__(self, xc, yc, raio):
        Objeto.__init__(self, COR_CIRCUNFERENCIA)
        self.xc = float(xc)
        self.yc = float(yc)
        self.xb = float(xc) + float(raio)   # ponto da borda
        self.yb = float(yc)

    @property
    def raio(self):
        return math.hypot(self.xb - self.xc, self.yb - self.yc)

    def pontos_controle(self):
        return [(self.xc, self.yc), (self.xb, self.yb)]

    def set_pontos_controle(self, pontos):
        (self.xc, self.yc), (self.xb, self.yb) = pontos

    def __repr__(self):
        return "Circunferencia(r=%.1f)" % self.raio


class Preenchimento(Objeto):
    # Guardo so a semente, a cor e qual algoritmo usar. O preenchimento em si e
    # refeito na hora de desenhar, depois que as figuras ja foram rasterizadas,
    # porque ele depende das bordas que estiverem na matriz naquele momento.

    def __init__(self, x, y, cor, algoritmo="flood", cor_borda=None):
        Objeto.__init__(self, cor)
        self.x = float(x)
        self.y = float(y)
        self.cor_preenchimento = cor
        self.algoritmo = algoritmo      
        self.cor_borda = cor_borda       

    def cor(self):
        # a tinta mantem a cor mesmo selecionado; quem marca a selecao e o
        # quadradinho vermelho desenhado em cima da semente
        return self.cor_preenchimento

    def pontos_controle(self):
        return [(self.x, self.y)]

    def set_pontos_controle(self, pontos):
        self.x, self.y = pontos[0]

    def __repr__(self):
        return "Preenchimento(%s)" % self.algoritmo


class Poligono(Objeto):
    def __init__(self, vertices, algoritmo="bresenham"):
        Objeto.__init__(self, COR_POLIGONO)
        self.vertices = [(float(x), float(y)) for (x, y) in vertices]
        self.algoritmo = algoritmo
        self.cor_preenchimento = None   # TP2: cor do interior (scanline), ou None

    def pontos_controle(self):
        return list(self.vertices)

    def set_pontos_controle(self, pontos):
        self.vertices = [(float(x), float(y)) for (x, y) in pontos]

    def arestas(self):
        # Lista de lados do poligono, ja fechando o ultimo com o primeiro.
        n = len(self.vertices)
        return [(self.vertices[i], self.vertices[(i + 1) % n]) for i in range(n)]

    def __repr__(self):
        return "Poligono(%d vertices)" % len(self.vertices)
