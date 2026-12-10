
# Transformacoes geometricas 2D com matriz homogenea 3x3 


import math


def identidade():
    return [[1.0, 0.0, 0.0],
            [0.0, 1.0, 0.0],
            [0.0, 0.0, 1.0]]


def translacao(dx, dy):
    # Desloca o objeto dx em x e dy em y.
    return [[1.0, 0.0, float(dx)],
            [0.0, 1.0, float(dy)],
            [0.0, 0.0, 1.0]]


def escala(sx, sy):
    # Multiplica o tamanho por sx em x e sy em y.
    return [[float(sx), 0.0, 0.0],
            [0.0, float(sy), 0.0],
            [0.0, 0.0, 1.0]]


def rotacao(graus):
    # Gira o objeto. O angulo entra em graus e vira radianos aqui dentro.
    a = math.radians(float(graus))
    return [[math.cos(a), -math.sin(a), 0.0],
            [math.sin(a),  math.cos(a), 0.0],
            [0.0, 0.0, 1.0]]


def reflexao(eixo):
    # Espelhamento. Reflexao em X inverte o y, em Y inverte o x,
    # e em XY inverte os dois (equivale a girar 180 graus).
    sx = -1.0 if eixo in ("y", "xy") else 1.0
    sy = -1.0 if eixo in ("x", "xy") else 1.0
    return escala(sx, sy)


def multiplicar(a, b):
    # Produto de duas matrizes 3x3.
    resultado = [[0.0] * 3 for _ in range(3)]
    for i in range(3):
        for j in range(3):
            resultado[i][j] = (a[i][0] * b[0][j] +
                               a[i][1] * b[1][j] +
                               a[i][2] * b[2][j])
    return resultado


def em_torno_de(matriz, px, py):
    # Faz a transformacao usar (px, py) como ponto fixo.
    # Truque classico: leva o ponto pra origem, aplica a matriz e devolve pro lugar.
    m = multiplicar(translacao(px, py), matriz)
    return multiplicar(m, translacao(-px, -py))


def aplicar(matriz, pontos):
    # Aplica a matriz numa lista de pontos [(x, y), ...].
    novos = []
    for (x, y) in pontos:
        nx = matriz[0][0] * x + matriz[0][1] * y + matriz[0][2]
        ny = matriz[1][0] * x + matriz[1][1] * y + matriz[1][2]
        novos.append((nx, ny))
    return novos


def centro(pontos):
    # Centro (media) de um monte de pontos. Serve de pivo pras transformacoes.
    if not pontos:
        return (0.0, 0.0)
    soma_x = sum(p[0] for p in pontos)
    soma_y = sum(p[1] for p in pontos)
    return (soma_x / len(pontos), soma_y / len(pontos))
