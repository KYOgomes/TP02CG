# Recorte de reta contra uma janela retangular (item c do enunciado).
#
# Os dois recebem a reta e a janela (xmin, ymin, xmax, ymax) e devolvem a reta
# ja cortada (x1, y1, x2, y2), ou None quando ela fica toda pra fora.
#
# Sao dois caminhos bem diferentes pro mesmo resultado: o Cohen-Sutherland
# pensa por regiao e o Liang-Barsky pensa pela equacao parametrica.

# codigos de regiao do Cohen-Sutherland 
DENTRO = 0    # 0000
ESQUERDA = 1  # 0001
DIREITA = 2   # 0010
ABAIXO = 4    # 0100
ACIMA = 8     # 1000


def codigo_regiao(x, y, janela):
    # Descobre em qual das 9 regioes o ponto esta, em forma de bits.
    xmin, ymin, xmax, ymax = janela
    codigo = DENTRO
    if x < xmin:
        codigo |= ESQUERDA
    elif x > xmax:
        codigo |= DIREITA
    if y < ymin:
        codigo |= ABAIXO
    elif y > ymax:
        codigo |= ACIMA
    return codigo


def cohen_sutherland(x1, y1, x2, y2, janela):
    # Recorte por regioes codificadas (Cohen-Sutherland).
    # Vai cortando a reta na borda da janela ate os dois pontos ficarem dentro.
    xmin, ymin, xmax, ymax = janela
    c1 = codigo_regiao(x1, y1, janela)
    c2 = codigo_regiao(x2, y2, janela)

    while True:
        if c1 == 0 and c2 == 0:
            return (x1, y1, x2, y2)      # aceitacao trivial: os dois dentro
        if c1 & c2:
            return None                  # rejeicao trivial: os dois do mesmo lado de fora

        fora = c1 if c1 != 0 else c2     # pega um ponto que ainda esta fora

        # calcula onde a reta cruza a borda daquele lado
        if fora & ACIMA:
            x = x1 + (x2 - x1) * (ymax - y1) / float(y2 - y1)
            y = ymax
        elif fora & ABAIXO:
            x = x1 + (x2 - x1) * (ymin - y1) / float(y2 - y1)
            y = ymin
        elif fora & DIREITA:
            y = y1 + (y2 - y1) * (xmax - x1) / float(x2 - x1)
            x = xmax
        else:  # ESQUERDA
            y = y1 + (y2 - y1) * (xmin - x1) / float(x2 - x1)
            x = xmin

        # troca o ponto que estava fora pelo ponto na borda e repete
        if fora == c1:
            x1, y1 = x, y
            c1 = codigo_regiao(x1, y1, janela)
        else:
            x2, y2 = x, y
            c2 = codigo_regiao(x2, y2, janela)


def liang_barsky(x1, y1, x2, y2, janela):
    # Recorte pela equacao parametrica (Liang-Barsky).
    # A reta vira P = P1 + t*(P2-P1) e a gente vai apertando o intervalo [t0, t1].
    xmin, ymin, xmax, ymax = janela
    dx = float(x2) - float(x1)
    dy = float(y2) - float(y1)

    # p = direcao em relacao a cada borda / q = distancia ate cada borda
    p = [-dx, dx, -dy, dy]
    q = [x1 - xmin, xmax - x1, y1 - ymin, ymax - y1]

    t0 = 0.0
    t1 = 1.0
    for i in range(4):
        if p[i] == 0:
            # reta paralela a essa borda: so serve se estiver do lado de dentro
            if q[i] < 0:
                return None
        else:
            t = q[i] / p[i]
            if p[i] < 0:        # a reta esta entrando na janela
                if t > t1:
                    return None
                if t > t0:
                    t0 = t
            else:               # a reta esta saindo da janela
                if t < t0:
                    return None
                if t < t1:
                    t1 = t

    return (x1 + t0 * dx, y1 + t0 * dy,
            x1 + t1 * dx, y1 + t1 * dy)
