# Teste automatico dos algoritmos do TP1 e do TP2.
#
# Pra rodar (na pasta do projeto):  python3 testes/teste_algoritmos.py

import math
import os
import random
import sys
import tempfile
import zlib

# os modulos do programa ficam na pasta codigo, ao lado desta
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "codigo"))

import antialiasing
import cena
import objetos
import preenchimento
import rasterizacao
import recorte
import tela as tela_modulo
import transformacoes

_total = [0, 0]   # [testes ok, testes com erro]


def checar(nome, condicao, extra=""):
    if condicao:
        _total[0] += 1
        print("  [OK]    " + nome)
    else:
        _total[1] += 1
        print("  [ERRO]  " + nome + ("  " + str(extra) if extra else ""))


def testar_rasterizacao():
    print("\n--- Rasterizacao ---")

    # reta horizontal: tem que dar um pixel por coluna
    checar("DDA reta horizontal",
           rasterizacao.dda(0, 0, 5, 0) == [(0, 0), (1, 0), (2, 0), (3, 0), (4, 0), (5, 0)])

    # reta diagonal perfeita: DDA e Bresenham tem que concordar
    checar("DDA diagonal 45 graus",
           rasterizacao.dda(0, 0, 4, 4) == [(0, 0), (1, 1), (2, 2), (3, 3), (4, 4)])
    checar("Bresenham diagonal 45 graus",
           rasterizacao.bresenham_reta(0, 0, 4, 4) == [(0, 0), (1, 1), (2, 2), (3, 3), (4, 4)])

    # reta pra tras e inclinada (testa os outros octantes)
    pixels = rasterizacao.bresenham_reta(20, 10, 3, 17)
    checar("Bresenham comeca e termina certo",
           pixels[0] == (20, 10) and pixels[-1] == (3, 17))
    checar("Bresenham sem buraco (passo maximo de 1 pixel)",
           all(abs(pixels[i + 1][0] - pixels[i][0]) <= 1 and
               abs(pixels[i + 1][1] - pixels[i][1]) <= 1
               for i in range(len(pixels) - 1)))

    # ponto degenerado
    checar("Reta de tamanho zero vira 1 pixel",
           rasterizacao.dda(7, 7, 7, 7) == [(7, 7)] and
           rasterizacao.bresenham_reta(7, 7, 7, 7) == [(7, 7)])

    # circunferencia: todo pixel tem que estar a uma distancia perto do raio
    raio = 30
    pontos = rasterizacao.bresenham_circunferencia(100, 100, raio)
    erro_maximo = max(abs(math.hypot(x - 100, y - 100) - raio) for (x, y) in pontos)
    checar("Bresenham circunferencia fica em cima do raio", erro_maximo < 1.0,
           "erro=%.3f" % erro_maximo)
    checar("Bresenham circunferencia fecha os 4 quadrantes",
           (100 + raio, 100) in pontos and (100 - raio, 100) in pontos and
           (100, 100 + raio) in pontos and (100, 100 - raio) in pontos)


def testar_transformacoes():
    print("\n--- Transformacoes 2D ---")

    p = [(10.0, 20.0)]

    r = transformacoes.aplicar(transformacoes.translacao(5, -3), p)
    checar("Translacao", r == [(15.0, 17.0)], r)

    r = transformacoes.aplicar(transformacoes.escala(2, 3), p)
    checar("Escala", r == [(20.0, 60.0)], r)

    # rotacao de 90 graus na origem leva (1,0) pra (0,1)
    r = transformacoes.aplicar(transformacoes.rotacao(90), [(1.0, 0.0)])
    checar("Rotacao 90 graus", abs(r[0][0]) < 1e-9 and abs(r[0][1] - 1) < 1e-9, r)

    r = transformacoes.aplicar(transformacoes.reflexao("x"), p)
    checar("Reflexao em X (inverte y)", r == [(10.0, -20.0)], r)
    r = transformacoes.aplicar(transformacoes.reflexao("y"), p)
    checar("Reflexao em Y (inverte x)", r == [(-10.0, 20.0)], r)
    r = transformacoes.aplicar(transformacoes.reflexao("xy"), p)
    checar("Reflexao em XY (inverte os dois)", r == [(-10.0, -20.0)], r)

    # rotacionar em volta de um ponto nao pode mexer nesse ponto
    m = transformacoes.em_torno_de(transformacoes.rotacao(37), 50, 50)
    r = transformacoes.aplicar(m, [(50.0, 50.0)])
    checar("Pivo fica parado na rotacao",
           abs(r[0][0] - 50) < 1e-9 and abs(r[0][1] - 50) < 1e-9, r)

    # girar 4 vezes 90 graus tem que voltar pro lugar
    pontos = [(12.0, 7.0), (40.0, 90.0)]
    atual = pontos
    m = transformacoes.em_torno_de(transformacoes.rotacao(90), 30, 30)
    for _ in range(4):
        atual = transformacoes.aplicar(m, atual)
    checar("4 rotacoes de 90 graus voltam ao original",
           all(abs(a[0] - b[0]) < 1e-6 and abs(a[1] - b[1]) < 1e-6
               for a, b in zip(atual, pontos)), atual)


def testar_recorte():
    print("\n--- Recorte ---")
    janela = (10, 10, 100, 80)

    # reta inteira dentro: nao muda nada
    dentro = (20, 20, 90, 70)
    checar("Cohen-Sutherland aceita reta toda dentro",
           recorte.cohen_sutherland(20, 20, 90, 70, janela) == dentro)
    checar("Liang-Barsky aceita reta toda dentro",
           recorte.liang_barsky(20, 20, 90, 70, janela) == dentro)

    # reta inteira fora: some
    checar("Cohen-Sutherland rejeita reta toda fora",
           recorte.cohen_sutherland(0, 0, 5, 5, janela) is None)
    checar("Liang-Barsky rejeita reta toda fora",
           recorte.liang_barsky(0, 0, 5, 5, janela) is None)

    # reta horizontal atravessando a janela inteira
    r = recorte.cohen_sutherland(0, 50, 200, 50, janela)
    checar("Cohen-Sutherland corta nas bordas laterais",
           r is not None and abs(r[0] - 10) < 1e-9 and abs(r[2] - 100) < 1e-9, r)
    r = recorte.liang_barsky(0, 50, 200, 50, janela)
    checar("Liang-Barsky corta nas bordas laterais",
           r is not None and abs(r[0] - 10) < 1e-9 and abs(r[2] - 100) < 1e-9, r)

    # o teste mais importante: os dois algoritmos tem que dar o MESMO resultado
    random.seed(1)
    iguais = True
    diferenca = None
    for _ in range(3000):
        x1 = random.uniform(-60, 180)
        y1 = random.uniform(-60, 160)
        x2 = random.uniform(-60, 180)
        y2 = random.uniform(-60, 160)
        a = recorte.cohen_sutherland(x1, y1, x2, y2, janela)
        b = recorte.liang_barsky(x1, y1, x2, y2, janela)
        if (a is None) != (b is None):
            iguais = False
            diferenca = (x1, y1, x2, y2, a, b)
            break
        if a is not None and max(abs(u - v) for u, v in zip(a, b)) > 1e-6:
            iguais = False
            diferenca = (x1, y1, x2, y2, a, b)
            break
    checar("Cohen-Sutherland e Liang-Barsky concordam em 3000 retas aleatorias",
           iguais, diferenca)

    # o pedaco que sobra tem que estar todo dentro da janela
    ok = True
    for _ in range(3000):
        x1 = random.uniform(-60, 180)
        y1 = random.uniform(-60, 160)
        x2 = random.uniform(-60, 180)
        y2 = random.uniform(-60, 160)
        r = recorte.liang_barsky(x1, y1, x2, y2, janela)
        if r is None:
            continue
        for (x, y) in [(r[0], r[1]), (r[2], r[3])]:
            if not (janela[0] - 1e-6 <= x <= janela[2] + 1e-6 and
                    janela[1] - 1e-6 <= y <= janela[3] + 1e-6):
                ok = False
    checar("O pedaco recortado fica sempre dentro da janela", ok)


def _cenario():
    # Tela branca com um retangulo de borda preta e uma reta vermelha dentro.
    t = tela_modulo.Tela(200, 150, 1)
    for x in range(20, 181):                 # borda de cima e de baixo
        t.pinta(x, 20, (0, 0, 0))
        t.pinta(x, 130, (0, 0, 0))
    for y in range(20, 131):                 # borda da esquerda e da direita
        t.pinta(20, y, (0, 0, 0))
        t.pinta(180, y, (0, 0, 0))
    for x in range(21, 180):                 # divisoria vermelha no meio
        t.pinta(x, 75, (255, 0, 0))
    return t


def testar_preenchimento():
    print("\n--- Preenchimento de area ---")
    AMARELO = (255, 210, 0)
    BRANCO = (255, 255, 255)

    # Flood-Fill: troca a mancha branca de cima e para na divisoria vermelha
    t = _cenario()
    pintados = preenchimento.flood_fill(t, 100, 50, AMARELO)
    checar("Flood-Fill pinta a regiao clicada", t.ler(100, 50) == AMARELO)
    checar("Flood-Fill nao vaza pra fora da borda", t.ler(5, 5) == BRANCO)
    checar("Flood-Fill para na cor diferente (divisoria)",
           t.ler(100, 100) == BRANCO)
    checar("Flood-Fill nao apaga a borda", t.ler(100, 20) == (0, 0, 0))
    checar("Flood-Fill nao apaga a divisoria", t.ler(100, 75) == (255, 0, 0))
    checar("Flood-Fill devolve a lista de pixels que pintou",
           len(pintados) > 1000 and all(t.ler(x, y) == AMARELO for x, y in pintados))

    # rodar de novo no mesmo lugar nao deve pintar nada
    checar("Flood-Fill na cor que ja esta la nao faz nada",
           preenchimento.flood_fill(t, 100, 50, AMARELO) == [])

    # Boundary-Fill: so a cor da borda segura a tinta
    t = _cenario()
    preenchimento.boundary_fill(t, 100, 50, AMARELO, (0, 0, 0))
    checar("Boundary-Fill pinta a regiao clicada", t.ler(100, 50) == AMARELO)
    checar("Boundary-Fill passa por cima da divisoria vermelha",
           t.ler(100, 75) == AMARELO)
    checar("Boundary-Fill chega do outro lado da divisoria",
           t.ler(100, 100) == AMARELO)
    checar("Boundary-Fill para na cor da borda", t.ler(100, 20) == (0, 0, 0))
    checar("Boundary-Fill nao vaza pra fora", t.ler(5, 5) == BRANCO)
    checar("Boundary-Fill com tinta igual a borda nao faz nada",
           preenchimento.boundary_fill(_cenario(), 100, 50,
                                       (0, 0, 0), (0, 0, 0)) == [])

    # area grande: os dois usam pilha, entao nao podem estourar a recursao
    grande = tela_modulo.Tela(300, 300, 1)
    p = preenchimento.flood_fill(grande, 150, 150, AMARELO)
    checar("Flood-Fill aguenta area grande sem estourar a pilha",
           len(p) == 300 * 300)
    grande2 = tela_modulo.Tela(300, 300, 1)
    p2 = preenchimento.boundary_fill(grande2, 150, 150, AMARELO, (0, 0, 0))
    checar("Boundary-Fill aguenta area grande sem estourar a pilha",
           len(p2) == 300 * 300)


def testar_scanline():
    print("\n--- Preenchimento scanline (TP2) ---")
    AZUL = (0, 130, 255)

    # quadrado com vertices nos centros dos pixels 10 e 19: pinta de 10 a 18
    t = tela_modulo.Tela(40, 40, 1)
    preenchimento.scanline(t, [(10, 10), (19, 10), (19, 19), (10, 19)], AZUL)
    pintados = set((x, y) for y in range(40) for x in range(40) if t.ler(x, y) == AZUL)
    checar("Scanline pinta o quadrado certinho (9 x 9)",
           pintados == set((x, y) for y in range(10, 19) for x in range(10, 19)), len(pintados))

    # triangulo: a area pintada tem que ficar perto da area de verdade
    t = tela_modulo.Tela(200, 200, 1)
    preenchimento.scanline(t, [(10, 10), (190, 30), (60, 180)], AZUL)
    area = len([1 for y in range(200) for x in range(200) if t.ler(x, y) == AZUL])
    area_real = abs((190 - 10) * (180 - 10) - (60 - 10) * (30 - 10)) / 2.0
    checar("Scanline: area do triangulo bate com a formula", abs(area - area_real) / area_real < 0.02,
           (area, area_real))

    # poligono concavo (forma de U): o vao do meio fica sem pintar
    u = [(10, 10), (90, 10), (90, 90), (60, 90), (60, 40), (40, 40), (40, 90), (10, 90)]
    t = tela_modulo.Tela(100, 100, 1)
    preenchimento.scanline(t, u, AZUL)
    checar("Scanline em poligono concavo pinta os bracos do U",
           t.ler(20, 70) == AZUL and t.ler(80, 70) == AZUL)
    checar("Scanline em poligono concavo nao pinta o vao do U", t.ler(50, 70) == (255, 255, 255))

    # poligono que passa da tela nao pode dar erro nem escrever fora
    t = tela_modulo.Tela(50, 50, 1)
    preenchimento.scanline(t, [(-100, -100), (300, -50), (20, 400)], AZUL)
    checar("Scanline com poligono maior que a tela", len(t.pixels) == 50 * 50 * 3 and t.ler(25, 25) == AZUL)

    checar("Ponto dentro do poligono (dentro do U)", preenchimento.dentro_do_poligono(20, 70, u))
    checar("Ponto fora do poligono (vao do U)", not preenchimento.dentro_do_poligono(50, 70, u))
    checar("Ponto fora do poligono (longe)", not preenchimento.dentro_do_poligono(200, 200, u))


def testar_antialiasing():
    print("\n--- Antialiasing (TP2) ---")
    BRANCO = (255, 255, 255)

    for k in (2, 3, 4):
        simples = antialiasing.mascara_media_simples(k)
        ponderada = antialiasing.mascara_media_ponderada(k)
        checar("k=%d: media simples usa k x k subpixels" % k, len(simples) == k * k)
        soma = sum(p for (_, _, p) in ponderada)
        checar("k=%d: media ponderada soma k x k (filtro normalizado)" % k, abs(soma - k * k) < 1e-9, soma)
        centro = max(ponderada, key=lambda m: m[2])
        checar("k=%d: na ponderada o subpixel do meio pesa mais" % k,
               0 <= centro[0] < k and 0 <= centro[1] < k)

    # imagem toda de uma cor continua igual depois de reduzir
    grande = tela_modulo.Tela(40, 40, 1)
    grande.limpar((10, 200, 90))
    for nome, mascara in (("simples", antialiasing.mascara_media_simples(4)),
                          ("ponderada", antialiasing.mascara_media_ponderada(4))):
        r = antialiasing.reduzir(grande, 4, mascara)
        checar("Reduzir (%s) mantem imagem de uma cor so" % nome,
               (r.largura, r.altura) == (10, 10) and
               all(r.ler(x, y) == (10, 200, 90) for x in range(10) for y in range(10)))

    # metade do pixel preta: media simples da cinza 50%
    grande = tela_modulo.Tela(4, 4, 1)
    for y in range(4):
        for x in range(2):
            grande.pinta(x, y, (0, 0, 0))
    r = antialiasing.reduzir(grande, 4, antialiasing.mascara_media_simples(4))
    checar("Pixel meio coberto vira cinza 50%", r.ler(0, 0) == (128, 128, 128), r.ler(0, 0))

    # um subpixel preto so no canto: a ponderada da menos peso que a simples
    grande = tela_modulo.Tela(12, 12, 1)
    grande.pinta(4, 4, (0, 0, 0))
    s = antialiasing.reduzir(grande, 4, antialiasing.mascara_media_simples(4)).ler(1, 1)[0]
    p = antialiasing.reduzir(grande, 4, antialiasing.mascara_media_ponderada(4)).ler(1, 1)[0]
    checar("Subpixel do canto pesa menos na ponderada", 255 > p > s, (s, p))

    # cena de teste
    reta = objetos.Reta(5, 20, 70, 5, "bresenham")
    horizontal = objetos.Reta(5, 30, 70, 30, "bresenham")
    circ = objetos.Circunferencia(40, 30, 15)
    pol = objetos.Poligono([(10, 35), (30, 35), (20, 45)])
    pol.cor_preenchimento = (255, 210, 0)
    lista = [reta, horizontal, circ, pol]

    sem = cena.renderizar(lista, 80, 50, 1.0, "nenhuma")
    cores = set(sem.ler(x, y) for y in range(50) for x in range(80))
    checar("Sem antialiasing: so preto, branco e a cor do preenchimento",
           cores == {(0, 0, 0), BRANCO, (255, 210, 0)}, cores)
    so_contorno = cena.renderizar([reta, circ], 80, 50, 1.0, "nenhuma")
    pretos = set((x, y) for y in range(50) for x in range(80) if so_contorno.ler(x, y) == (0, 0, 0))
    checar("Sem antialiasing usa os pixels do Bresenham do TP1",
           set(rasterizacao.bresenham_reta(5, 20, 70, 5)) <= pretos and
           set(rasterizacao.bresenham_circunferencia(40, 30, 15)) <= pretos)

    for tecnica in ("superamostragem", "ponderada"):
        for k in (2, 3, 4):
            img = cena.renderizar(lista, 80, 50, 1.0, tecnica, k)
            cinzas = set(img.ler(x, y) for y in range(50) for x in range(80)
                         if img.ler(x, y)[0] == img.ler(x, y)[1] == img.ler(x, y)[2]) - {(0, 0, 0), BRANCO}
            checar("%s k=%d: tamanho certo e bordas com tons de cinza" % (tecnica, k),
                   (img.largura, img.altura) == (80, 50) and len(cinzas) >= 3, len(cinzas))
            # a reta horizontal cai em cima de uma linha de pixels: fica escura
            # e continua fina (a 2 pixels de distancia ja esta branco).
            # x = 65 fica longe da circunferencia
            meio = img.ler(65, 30)[0]
            checar("%s k=%d: reta horizontal escura e fina" % (tecnica, k),
                   meio < 100 and img.ler(65, 28) == BRANCO and img.ler(65, 32) == BRANCO,
                   (img.ler(65, 28), meio, img.ler(65, 32)))
            checar("%s k=%d: interior do poligono preenchido" % (tecnica, k),
                   img.ler(20, 38) == (255, 210, 0), img.ler(20, 38))

    # superamostragem com media simples: horizontal alinhada fica preta pura
    img = cena.renderizar([horizontal], 80, 50, 1.0, "superamostragem", 4)
    checar("Superamostragem: reta horizontal alinhada fica preta pura",
           img.ler(65, 30) == (0, 0, 0) and img.ler(65, 29) == BRANCO and img.ler(65, 31) == BRANCO,
           (img.ler(65, 29), img.ler(65, 30), img.ler(65, 31)))

    # resolucao: o tamanho da imagem acompanha a escala
    for escala in (0.25, 0.5, 2.0):
        img = cena.renderizar(lista, 80, 48, escala, "superamostragem", 2)
        checar("Resolucao %gx gera imagem %dx%d" % (escala, img.largura, img.altura),
               (img.largura, img.altura) == (int(80 * escala), int(48 * escala)))

    # objeto fora da tela nao pode dar erro
    longe = [objetos.Reta(-5000, -5000, 9000, 7000), objetos.Circunferencia(-300, -300, 50)]
    img = cena.renderizar(longe, 80, 50, 1.0, "superamostragem", 3)
    checar("Objetos fora da tela nao quebram o rasterizador", img.largura == 80)


def testar_png():
    print("\n--- Exportar PNG (TP2) ---")
    t = tela_modulo.Tela(7, 5, 1)
    t.pinta(0, 0, (255, 0, 0))
    t.pinta(6, 4, (1, 2, 3))
    caminho = os.path.join(tempfile.mkdtemp(), "teste.png")
    t.salvar_png(caminho)
    dados = open(caminho, "rb").read()
    checar("PNG comeca com a assinatura certa", dados[:8] == b"\x89PNG\r\n\x1a\n")

    # le os blocos de volta e confere o CRC e os pixels
    pos = 8
    blocos = {}
    crc_ok = True
    while pos < len(dados):
        n = int.from_bytes(dados[pos:pos + 4], "big")
        tipo = dados[pos + 4:pos + 8]
        conteudo = dados[pos + 8:pos + 8 + n]
        crc = int.from_bytes(dados[pos + 8 + n:pos + 12 + n], "big")
        crc_ok = crc_ok and crc == (zlib.crc32(tipo + conteudo) & 0xFFFFFFFF)
        blocos[tipo] = conteudo
        pos += 12 + n
    checar("PNG com blocos IHDR, IDAT e IEND e CRC certo",
           set(blocos) == {b"IHDR", b"IDAT", b"IEND"} and crc_ok)
    checar("PNG guarda largura e altura",
           blocos[b"IHDR"][:8] == (7).to_bytes(4, "big") + (5).to_bytes(4, "big"))
    cru = zlib.decompress(blocos[b"IDAT"])
    linhas = [cru[y * 22 + 1:(y + 1) * 22] for y in range(5)]
    checar("PNG guarda os pixels certos", b"".join(linhas) == bytes(t.pixels))


if __name__ == "__main__":
    print("=" * 62)
    print("TESTE DOS ALGORITMOS DO TP1 E DO TP2")
    print("=" * 62)
    testar_rasterizacao()
    testar_transformacoes()
    testar_recorte()
    testar_preenchimento()
    testar_scanline()
    testar_antialiasing()
    testar_png()
    print("\n" + "=" * 62)
    print("RESULTADO: %d teste(s) OK, %d com erro" % (_total[0], _total[1]))
    print("=" * 62)
