

def dda(x1, y1, x2, y2):
    # Reta pelo algoritmo DDA (Digital Differential Analyzer).
    # Ideia: divide a reta em N passos iguais e arredonda x e y a cada passo.
    dx = float(x2) - float(x1)
    dy = float(y2) - float(y1)

    # o numero de passos e a maior variacao, assim nao sobra "buraco" na reta
    passos = int(max(abs(dx), abs(dy)))
    if passos == 0:
        return [(int(round(x1)), int(round(y1)))]

    incremento_x = dx / passos
    incremento_y = dy / passos

    pixels = []
    x = float(x1)
    y = float(y1)
    for _ in range(passos + 1):
        pixels.append((int(round(x)), int(round(y))))
        x += incremento_x
        y += incremento_y
    return pixels


def bresenham_reta(x1, y1, x2, y2):
    # Reta pelo algoritmo de Bresenham.
    # Ideia e usar so numero inteiro. Uma variavel de erro decide se o proximo
    # pixel anda so no eixo principal ou tambem no outro eixo.
    x1 = int(round(x1))
    y1 = int(round(y1))
    x2 = int(round(x2))
    y2 = int(round(y2))

    dx = abs(x2 - x1)
    dy = abs(y2 - y1)
    passo_x = 1 if x2 >= x1 else -1   
    passo_y = 1 if y2 >= y1 else -1   # direcao em y
    erro = dx - dy

    pixels = []
    while True:
        pixels.append((x1, y1))
        if x1 == x2 and y1 == y2:
            break
        erro2 = 2 * erro
        if erro2 > -dy:      # vale a pena andar em x
            erro -= dy
            x1 += passo_x
        if erro2 < dx:       # vale a pena andar em y
            erro += dx
            y1 += passo_y
    return pixels


def bresenham_circunferencia(xc, yc, raio):
    # Circunferencia pelo algoritmo de Bresenham (ponto medio).
    # Ideia: calcula so 1/8 da circunferencia e espelha nos 8 octantes.
    xc = int(round(xc))
    yc = int(round(yc))
    raio = int(round(raio))
    if raio <= 0:
        return [(xc, yc)]

    pixels = []
    x = 0
    y = raio
    d = 3 - 2 * raio   # parametro de decisao inicial

    while x <= y:
        pixels.extend(_espelhar_octantes(xc, yc, x, y))
        if d < 0:
            d += 4 * x + 6              # escolhe o pixel de cima (mantem y)
        else:
            d += 4 * (x - y) + 10       # escolhe o pixel da diagonal (desce y)
            y -= 1
        x += 1
    return pixels


def _espelhar_octantes(xc, yc, x, y):
    # Gera os 8 pontos simetricos a partir de um ponto do primeiro octante.
    return [
        (xc + x, yc + y), (xc - x, yc + y),
        (xc + x, yc - y), (xc - x, yc - y),
        (xc + y, yc + x), (xc - y, yc + x),
        (xc + y, yc - x), (xc - y, yc - x),
    ]
