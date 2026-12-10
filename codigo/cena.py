# Rasterizador 2D do TP2.
#
# Desenha a cena (a mesma lista de objetos do TP1) numa matriz de pixels de
# qualquer resolucao, com fundo branco e traco preto, e aplica o
# antialiasing escolhido. Os algoritmos de reta, circunferencia e
# preenchimento sao os mesmos do TP1.
#
# Conversao de coordenadas: os objetos ficam guardados em pixels da area de
# desenho. Na hora de rasterizar, um ponto x vira (x + 0.5) * f, onde f e
# quantos pixels da matriz cabem em um pixel da area de desenho
# (f = escala da imagem * k). O 0.5 e o centro do pixel.

import antialiasing
import objetos
import preenchimento
import rasterizacao
import recorte
import tela as tela_modulo

PRETO = (0, 0, 0)
RAIO_MAXIMO = 4000   # circunferencia maior que isso nao aparece na tela mesmo

TECNICAS = ("nenhuma", "superamostragem", "ponderada")


def renderizar(lista, largura, altura, escala=1.0, tecnica="nenhuma", k=1):
    # Gera a imagem final da cena.
    #   largura, altura: tamanho da area de desenho
    #   escala: resolucao da imagem em relacao a area de desenho (0.5 = metade)
    #   tecnica: "nenhuma", "superamostragem" (media simples) ou "ponderada"
    #   k: fator da superamostragem (k x k subpixels por pixel)
    largura_final = int(largura * escala)
    altura_final = int(altura * escala)
    if tecnica == "nenhuma":
        k = 1

    # sem antialiasing e so desenhar direto no tamanho final
    grande = tela_modulo.Tela(largura_final * k, altura_final * k, 1)
    for obj in lista:
        desenhar_objeto(grande, obj, escala * k, k, PRETO)
    if tecnica == "nenhuma":
        return grande

    if tecnica == "superamostragem":
        mascara = antialiasing.mascara_media_simples(k)
    else:
        mascara = antialiasing.mascara_media_ponderada(k)
    return antialiasing.reduzir(grande, k, mascara)


def desenhar_objeto(tela, obj, f, k, cor):
    # Rasteriza um objeto na matriz.
    #   f: pixels da matriz por pixel da area de desenho
    #   k: espessura do traco em pixels da matriz. Na superamostragem o traco
    #      tem k subpixels, para continuar com 1 pixel depois da reducao.
    pincel = _pincel(k)

    if isinstance(obj, objetos.Ponto):
        # ponto e um quadradinho de 3 pixels, igual no TP1
        _pintar(tela, [_converter(obj.x, obj.y, f, k)], _pincel(3 * k), cor)

    elif isinstance(obj, objetos.Reta):
        _pintar(tela, _reta(tela, obj.x1, obj.y1, obj.x2, obj.y2,
                            obj.algoritmo, f, k), pincel, cor)

    elif isinstance(obj, objetos.Circunferencia):
        if obj.raio <= RAIO_MAXIMO:
            xc, yc = _converter(obj.xc, obj.yc, f, k)
            _pintar(tela, rasterizacao.bresenham_circunferencia(xc, yc, obj.raio * f),
                    pincel, cor)

    elif isinstance(obj, objetos.Poligono):
        # o interior vai primeiro, e o contorno passa por cima
        if obj.cor_preenchimento is not None:
            centros = [((x + 0.5) * f - 0.5, (y + 0.5) * f - 0.5) for (x, y) in obj.vertices]
            preenchimento.scanline(tela, centros, obj.cor_preenchimento)
        for (a, b) in obj.arestas():
            _pintar(tela, _reta(tela, a[0], a[1], b[0], b[1], obj.algoritmo, f, k),
                    pincel, cor)

    # O Flood-Fill e o Boundary-Fill do TP1 dependem da semente clicada e das
    # cores da tela do TP1, entao ficam so la. No TP2 o preenchimento e o
    # scanline do poligono, que funciona em qualquer resolucao.


def _converter(x, y, f, k):
    # Ponto da area de desenho -> pixel da matriz.
    # Com k impar o pincel tem um pixel no meio, entao a posicao e o centro do
    # pixel. Com k par o meio do pincel cai entre pixels, e a posicao fica
    # meio pixel deslocada para o traco cair exatamente em cima do original.
    meio = 0.5 * (k % 2)
    return ((x + 0.5) * f - meio, (y + 0.5) * f - meio)


def _reta(tela, x1, y1, x2, y2, algoritmo, f, k):
    # Pixels da reta ja na matriz. Antes recorta pelo tamanho da matriz, pra
    # nao rasterizar pedaco que nao aparece.
    x1, y1 = _converter(x1, y1, f, k)
    x2, y2 = _converter(x2, y2, f, k)
    margem = 2 * k
    visivel = recorte.cohen_sutherland(x1, y1, x2, y2,
                                       (-margem, -margem,
                                        tela.largura + margem, tela.altura + margem))
    if visivel is None:
        return []
    if algoritmo == "dda":
        return rasterizacao.dda(*visivel)
    return rasterizacao.bresenham_reta(*visivel)


def _pincel(diametro):
    # Deslocamentos de um pincel redondo com esse diametro. Redondo para o
    # traco ter a mesma grossura em qualquer inclinacao.
    # Com diametro 1 e so o proprio pixel, igual ao TP1.
    meio = (diametro - 1) / 2.0 - diametro // 2
    raio = diametro / 2.0
    pincel = []
    for dy in range(-(diametro // 2), diametro - diametro // 2):
        for dx in range(-(diametro // 2), diametro - diametro // 2):
            if (dx - meio) ** 2 + (dy - meio) ** 2 <= raio ** 2:
                pincel.append((dx, dy))
    return pincel


def _pintar(tela, pixels, pincel, cor):
    for (x, y) in pixels:
        for (dx, dy) in pincel:
            tela.pinta(x + dx, y + dy, cor)
