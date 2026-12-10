# Aqui fica a Area de Desenho, que e a matriz de pixels.
# 


import os
import struct
import tempfile
import tkinter as tk
import zlib


class Tela(object):
    def __init__(self, largura, altura, zoom=2):
        self.largura = largura
        self.altura = altura
        self.zoom = zoom                      # cada pixel vira um quadrado zoom x zoom
        self.pixels = bytearray(largura * altura * 3)
        self._arquivo = os.path.join(tempfile.gettempdir(), "cg_tp1_frame.ppm")
        self._foto = None                     # referencia pra imagem nao sumir
        self.limpar()

    def limpar(self, cor=(255, 255, 255)):
        # Pinta a matriz inteira de branco (ou da cor pedida).
        self.pixels[:] = bytes(bytearray(cor)) * (self.largura * self.altura)

    def pinta(self, x, y, cor):
        # Acende UM pixel da matriz. O que cai fora da tela e simplesmente ignorado.
        x = int(x)
        y = int(y)
        if 0 <= x < self.largura and 0 <= y < self.altura:
            i = (y * self.largura + x) * 3
            self.pixels[i] = cor[0]
            self.pixels[i + 1] = cor[1]
            self.pixels[i + 2] = cor[2]

    def dentro(self, x, y):
        # Diz se o pixel existe na matriz. Os preenchimentos usam muito isso.
        return 0 <= x < self.largura and 0 <= y < self.altura

    def ler(self, x, y):
        # Devolve a cor (R, G, B) de um pixel da matriz.
        i = (int(y) * self.largura + int(x)) * 3
        return (self.pixels[i], self.pixels[i + 1], self.pixels[i + 2])

    def pinta_bloco(self, x, y, cor, raio=1):
        # Acende um quadradinho, so pra ponto solto ficar visivel.
        for dy in range(-raio, raio + 1):
            for dx in range(-raio, raio + 1):
                self.pinta(x + dx, y + dy, cor)

    def gerar_imagem(self):
        # Converte a matriz de pixels numa imagem que o Tk consegue desenhar.
        cabecalho = ("P6\n%d %d\n255\n" % (self.largura, self.altura)).encode("ascii")
        with open(self._arquivo, "wb") as arquivo:
            arquivo.write(cabecalho)
            arquivo.write(bytes(self.pixels))

        foto = tk.PhotoImage(file=self._arquivo)
        if self.zoom > 1:
            foto = foto.zoom(self.zoom)
        self._foto = foto
        return foto

    def salvar_png(self, caminho):
        # Grava a matriz num arquivo PNG (TP2, item g), sem biblioteca externa.
        # O PNG e: assinatura + bloco IHDR (tamanho e tipo) + bloco IDAT (os
        # pixels comprimidos com zlib) + bloco IEND. Cada linha da imagem
        # comeca com um byte 0, que quer dizer "linha sem filtro".
        tamanho_linha = self.largura * 3
        linhas = b"".join(b"\x00" + bytes(self.pixels[y * tamanho_linha:(y + 1) * tamanho_linha])
                          for y in range(self.altura))

        def bloco(tipo, dados):
            crc = zlib.crc32(tipo + dados) & 0xFFFFFFFF
            return struct.pack(">I", len(dados)) + tipo + dados + struct.pack(">I", crc)

        # 8 bits por canal, tipo de cor 2 (RGB), sem entrelacamento
        cabecalho = struct.pack(">IIBBBBB", self.largura, self.altura, 8, 2, 0, 0, 0)
        with open(caminho, "wb") as arquivo:
            arquivo.write(b"\x89PNG\r\n\x1a\n")
            arquivo.write(bloco(b"IHDR", cabecalho))
            arquivo.write(bloco(b"IDAT", zlib.compress(linhas, 9)))
            arquivo.write(bloco(b"IEND", b""))
