# Algoritmos de preenchimento de area.
#
# Flood-Fill e Boundary-Fill (TP1) trabalham direto na matriz de pixels,
# comecando de um pixel semente que o usuario escolhe com o mouse.
# O scanline (TP2) preenche um poligono a partir dos vertices dele.
#

import math


def flood_fill(tela, x, y, cor_nova):
    # Flood-Fill (preenchimento por inundacao).
    #
    # Olha a cor do pixel clicado e troca toda a mancha ligada a ele que tenha
    # ESSA MESMA COR. Ou seja, ele para em qualquer cor diferente da inicial.
    x, y = int(x), int(y)
    if not tela.dentro(x, y):
        return []

    cor_antiga = tela.ler(x, y)
    if cor_antiga == cor_nova:      # ja esta pintado, nao tem o que fazer
        return []

    pintados = []
    pilha = [(x, y)]
    while pilha:
        px, py = pilha.pop()
        if tela.ler(px, py) != cor_antiga:
            continue                # outro caminho ja passou aqui
        tela.pinta(px, py, cor_nova)
        pintados.append((px, py))
        for vx, vy in ((px + 1, py), (px - 1, py), (px, py + 1), (px, py - 1)):
            if tela.dentro(vx, vy) and tela.ler(vx, vy) == cor_antiga:
                pilha.append((vx, vy))
    return pintados


def boundary_fill(tela, x, y, cor_nova, cor_borda):
    # Boundary-Fill (preenchimento por borda).
    #
    # Pinta tudo a partir da semente ate esbarrar na COR DA BORDA. A diferenca
    # para o Flood-Fill e essa: aqui so a cor da borda segura a tinta, entao o
    # que estiver dentro da regiao e pintado por cima, mesmo tendo outra cor.
    x, y = int(x), int(y)
    if not tela.dentro(x, y):
        return []
    if cor_nova == cor_borda:       # senao a propria tinta viraria borda
        return []

    pintados = []
    pilha = [(x, y)]
    while pilha:
        px, py = pilha.pop()
        atual = tela.ler(px, py)
        if atual == cor_borda or atual == cor_nova:
            continue                # chegou na borda, ou ja foi pintado
        tela.pinta(px, py, cor_nova)
        pintados.append((px, py))
        for vx, vy in ((px + 1, py), (px - 1, py), (px, py + 1), (px, py - 1)):
            if tela.dentro(vx, vy):
                vizinho = tela.ler(vx, vy)
                if vizinho != cor_borda and vizinho != cor_nova:
                    pilha.append((vx, vy))
    return pintados


def scanline(tela, vertices, cor):
    # Preenchimento de poligono por varredura (scanline). Usado no TP2.
    #
    # Para cada linha y da matriz, acha onde ela cruza as arestas do poligono,
    # ordena esses x e pinta entre eles de dois em dois (regra par-impar).
    # Um pixel entra quando o centro dele esta dentro do poligono.
    #
    # Os vertices estao na escala da matriz, com o centro do pixel nos inteiros.
    # Diferente do Flood-Fill, nao depende de semente nem das bordas desenhadas,
    # entao funciona igual em qualquer resolucao.
    n = len(vertices)
    if n < 3:
        return
    ys = [v[1] for v in vertices]
    y_inicio = max(0, int(math.ceil(min(ys))))
    y_fim = min(tela.altura - 1, int(math.floor(max(ys))))
    cor_pixel = bytes(bytearray(cor))

    for y in range(y_inicio, y_fim + 1):
        cruzamentos = _cruzamentos(vertices, y)
        for i in range(0, len(cruzamentos) - 1, 2):
            x_inicio = max(0, int(math.ceil(cruzamentos[i])))
            x_fim = min(tela.largura, int(math.ceil(cruzamentos[i + 1])))
            if x_fim > x_inicio:
                # pinta o trecho inteiro da linha de uma vez
                ini = (y * tela.largura + x_inicio) * 3
                tela.pixels[ini:ini + (x_fim - x_inicio) * 3] = cor_pixel * (x_fim - x_inicio)


def dentro_do_poligono(x, y, vertices):
    # Diz se o ponto esta dentro do poligono, com a mesma regra par-impar do
    # scanline: conta quantas arestas ficam a direita do ponto nessa linha.
    return len([cx for cx in _cruzamentos(vertices, y) if cx > x]) % 2 == 1


def _cruzamentos(vertices, y):
    # x de cada aresta que a linha horizontal y atravessa, em ordem.
    # A aresta vale no intervalo [y menor, y maior), assim o vertice que fica
    # entre duas arestas nao e contado duas vezes.
    xs = []
    n = len(vertices)
    for i in range(n):
        (x1, y1), (x2, y2) = vertices[i], vertices[(i + 1) % n]
        if (y1 <= y < y2) or (y2 <= y < y1):
            xs.append(x1 + (y - y1) * (x2 - x1) / float(y2 - y1))
    xs.sort()
    return xs
