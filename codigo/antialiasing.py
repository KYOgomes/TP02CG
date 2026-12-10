# Antialiasing por superamostragem (TP2, itens c e d).
#
# A cena e desenhada numa matriz k vezes maior em cada direcao, ou seja, cada
# pixel da imagem final vira k x k subpixels. Depois essa matriz grande e
# reduzida: cada pixel final recebe a media das cores dos subpixels.
#
# O que muda entre as duas tecnicas e o peso de cada subpixel nessa media
# (a "mascara"):
#
# - media simples: so os k x k subpixels do proprio pixel entram, todos com
#   o mesmo peso.
# - media ponderada: o peso cai em linha reta conforme o subpixel se afasta
#   do centro do pixel (filtro em tenda), e chega a zero no centro dos
#   pixels vizinhos. O meio do pixel pesa mais, e um pouco dos vizinhos
#   tambem entra.
#
# Cada item da mascara e (dx, dy, peso), com dx e dy contados em subpixels a
# partir do canto de cima e da esquerda do pixel.

import tela as tela_modulo


def mascara_media_simples(k):
    return [(dx, dy, 1.0) for dy in range(k) for dx in range(k)]


def mascara_media_ponderada(k):
    mascara = []
    for dy in range(-k, 2 * k):
        for dx in range(-k, 2 * k):
            peso = _tenda(dx, k) * _tenda(dy, k)
            if peso > 0:
                mascara.append((dx, dy, peso))
    return mascara


def _tenda(d, k):
    # Peso do subpixel d numa direcao. A distancia e medida do centro do
    # subpixel ate o centro do pixel, em pixels da imagem final:
    # vale 1 no centro e 0 a um pixel de distancia.
    distancia = abs(d + 0.5 - k / 2.0) / k
    return max(0.0, 1.0 - distancia)


def reduzir(grande, k, mascara):
    # Reduz a matriz grande (k vezes maior) para o tamanho final, fazendo em
    # cada pixel a media das cores dos subpixels, com os pesos da mascara.
    # Subpixel que cairia fora da matriz e ignorado, e a media e feita so com
    # os que existem.
    largura = grande.largura // k
    altura = grande.altura // k
    final = tela_modulo.Tela(largura, altura, 1)
    origem = grande.pixels
    destino = final.pixels

    for y in range(altura):
        for x in range(largura):
            r = g = b = total = 0.0
            for (dx, dy, peso) in mascara:
                sx = x * k + dx
                sy = y * k + dy
                if 0 <= sx < grande.largura and 0 <= sy < grande.altura:
                    i = (sy * grande.largura + sx) * 3
                    r += peso * origem[i]
                    g += peso * origem[i + 1]
                    b += peso * origem[i + 2]
                    total += peso
            j = (y * largura + x) * 3
            destino[j] = int(r / total + 0.5)
            destino[j + 1] = int(g / total + 0.5)
            destino[j + 2] = int(b / total + 0.5)
    return final
