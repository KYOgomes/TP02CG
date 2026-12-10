# TP2 — Rasterizador 2D com Antialiasing (Computação Gráfica, PUC Minas)

Implementação, do zero, dos algoritmos de Computação Gráfica numa aplicação
interativa em que a área de desenho é uma **matriz de pixels de verdade**.
Como o enunciado permite, o TP2 foi construído sobre a aplicação do TP1.

O painel tem duas abas no topo, que trabalham sobre a mesma cena:

- **TP1** — Algoritmos da Unidade 1: rasterização, transformações 2D, recorte
  e preenchimento.
- **TP2** — Rasterizador 2D com antialiasing: a cena em traço preto sobre fundo
  branco, sem antialiasing, com superamostragem ou com média ponderada, em
  quatro resoluções, com exportação em PNG.

Nenhuma figura usa função pronta de desenho: cada reta, circunferência,
polígono e preenchimento é escrito pixel a pixel num vetor de bytes. A
biblioteca gráfica só abre a janela e mostra a imagem já formada. Toda a
entrada é feita com o **mouse**, sem uso do teclado.

**Alunos:** Caio Gomes Alcântara Glória (matrícula 763989) e Lucas Araújo Barduino Rodrigues
**Disciplina:** Computação Gráfica — Profa. Rosilane Mota

**Vídeo de apresentação:** (link do vídeo do TP2)

---

## O que está implementado

### TP1

| Item do enunciado | Algoritmos |
|---|---|
| Rasterização de retas | DDA e Bresenham |
| Rasterização de circunferência | Bresenham |
| Transformações 2D | translação, rotação, escala e reflexões X / Y / XY |
| Recorte de retas | Cohen-Sutherland e Liang-Barsky |
| Preenchimento de área | Flood-Fill e Boundary-Fill |

A estrutura de dados cobre pontos, retas, circunferências, polígonos e
preenchimentos, todos selecionáveis por uma região retangular arrastada na
interface.

### TP2

| Item do enunciado | Como foi feito |
|---|---|
| a) três primitivas | Retas (DDA e Bresenham), circunferência (Bresenham) e polígonos |
| b) preenchimento de polígonos | Scanline com a regra par-ímpar |
| c) superamostragem | Cena desenhada k vezes maior; cada pixel recebe a média de k × k subpixels |
| d) segunda técnica | Média ponderada com filtro em tenda (o centro do pixel pesa mais) |
| e) com e sem antialiasing | Botões de técnica sobre a mesma cena; botão *Comparar técnicas* |
| f) resolução e parâmetros | Resolução 1/4, 1/2, 1× ou 2×; fator k de 2 a 4 |
| g) exportar imagem | PNG gravado pelo próprio programa, sem biblioteca externa |

## Pastas

| Entregável do enunciado | Onde está |
|---|---|
| Código-fonte completo | `codigo/` (e os testes em `testes/`) |
| Executável | `executavel/`: macOS (`.zip` com o `.app`) e Windows (instalador e `.zip` portátil) |
| Imagens produzidas pela aplicação | `imagens/` |
| Documento técnico | `artigo/ARTIGO_TP02GC_final.pdf` (fonte LaTeX no modelo da SBC em `artigo/`) |
| Manual de utilização | `MANUAL_TP2.pdf` |
| Apresentação de 5 minutos | vídeo (link acima); roteiro em `video/ROTEIRO_VIDEO.md` |

```
codigo/        o programa: main.py (interface) e os módulos dos algoritmos
testes/        os três testes automáticos
executavel/    scripts que geram os executáveis do macOS e do Windows
artigo/        documento técnico (PDF e fonte LaTeX)
imagens/       imagens geradas pelo programa e prints da interface
video/         roteiro do vídeo de apresentação
MANUAL_TP2.pdf manual de utilização
tempos.csv     tempos de geração medidos
rodar_macos.command, rodar_windows.bat   abrem o programa com duplo clique
```

## Como rodar

Precisa de **Python 3 com Tkinter**. Não há dependência externa.

```bash
python3 codigo/main.py
```

No macOS, use uma versão atual do Tk. O Python que vem no sistema traz o Tk 8.5,
de 2007, que não desenha corretamente no modo escuro:

```bash
brew install python-tk@3.14
```

Atalhos de duplo clique: `rodar_macos.command` e `rodar_windows.bat`.

## Testes

```bash
python3 testes/teste_algoritmos.py     # 89 verificações dos algoritmos
python3 testes/teste_interface.py      # 55 verificações da interface (abre a janela)
python3 testes/teste_plataformas.py    # imagens idênticas às do macOS, pixel a pixel
```

Do TP1: as retas não têm buraco; todo pixel da circunferência fica a menos de
meio pixel do raio; girar 90 graus quatro vezes volta ao original;
Cohen-Sutherland e Liang-Barsky dão o mesmo resultado em 3000 retas sorteadas;
e os preenchimentos não vazam pela borda.

Do TP2: o scanline acerta a área de triângulos e não pinta o vão de polígonos
côncavos; as máscaras de antialiasing somam k²; sem antialiasing a imagem usa
exatamente os pixels do TP1; a reta continua com 1 pixel em todas as técnicas;
e o PNG guarda os pixels sem perda. O teste de interface clica em todos os
botões das duas abas, desenha com o mouse e confere o resultado na matriz.

O teste de plataformas desenha a mesma cena em todas as técnicas, fatores k e
resoluções, nas duas abas, e calcula uma assinatura (SHA-256) dos pixels. A
assinatura geral do macOS está gravada no teste; em outro sistema, o teste diz
se as imagens saíram **iguais** ou **diferentes** das do macOS.

## Onde está cada algoritmo

| Algoritmo | Arquivo | Linhas |
|---|---|---|
| DDA | `codigo/rasterizacao.py` | 3–24 |
| Bresenham (reta) | `codigo/rasterizacao.py` | 27–54 |
| Bresenham (circunferência) | `codigo/rasterizacao.py` | 57–79 |
| Cohen-Sutherland | `codigo/recorte.py` | 32–67 |
| Liang-Barsky | `codigo/recorte.py` | 70–102 |
| Flood-Fill | `codigo/preenchimento.py` | 11–35 |
| Boundary-Fill | `codigo/preenchimento.py` | 38–64 |
| Transformações | `codigo/transformacoes.py` | 14–59 |
| Scanline (TP2) | `codigo/preenchimento.py` | 67–113 |
| Superamostragem e média ponderada (TP2) | `codigo/antialiasing.py` | 23–72 |
| Rasterizador do TP2 (coordenadas, pincel, resolução) | `codigo/cena.py` | 26–128 |

## Organização do código

O projeto é dividido em camadas, e a dependência só anda para baixo. Nenhum
arquivo de algoritmo importa outro arquivo do projeto, e nenhum deles sabe que
existe uma janela. É por isso que dá para testar tudo sem abrir interface.

| Camada | Arquivos |
|---|---|
| Algoritmos | `rasterizacao.py`, `transformacoes.py`, `recorte.py`, `preenchimento.py`, `antialiasing.py` |
| Dados e saída | `objetos.py`, `tela.py`, `cena.py` |
| Aplicação | `main.py` |

Todos esses arquivos ficam na pasta `codigo/`. O documento técnico do TP2 está
em `artigo/`.

## Executável

Os executáveis abrem direto a interface, com as abas TP1 e TP2 no topo do
painel, e não precisam de Python instalado. Os prontos estão em `executavel/`:

| Arquivo | Como usar |
|---|---|
| `TP1eTP2ComputacaoGrafica_macOS.zip` | Descompacte e abra o `TP1eTP2ComputacaoGrafica.app` (Mac Intel ou Apple Silicon, macOS 11 ou mais novo) |
| `InstaladorTP1eTP2ComputacaoGrafica.exe` | Instalador do Windows: instala e cria o atalho |
| `TP1eTP2ComputacaoGrafica_Windows_portatil.zip` | Windows sem instalar: descompacte e abra o `TP1eTP2ComputacaoGrafica.exe` |

Os dois foram gerados e testados pelo GitHub Actions
(`.github/workflows/executaveis.yml`), em máquinas Windows e macOS: os três
testes passam nos dois sistemas, as imagens saem idênticas pixel a pixel, e o
executável e o programa instalado abrem a janela.

Em telas com menos de cerca de 850 pixels de altura (por exemplo, 1366 × 768),
os últimos botões da aba TP1 ficam abaixo da borda da tela. A aba TP2 cabe
inteira.

Para gerar de novo, cada sistema usa o seu script da pasta `executavel/`:

| Sistema | Script | O que sai |
|---|---|---|
| macOS | `gerar_executavel_macos.command` | `executavel/macos/TP1eTP2ComputacaoGrafica.app` e um `.zip` dele |
| Windows | `gerar_executavel_windows.bat` | `executavel\windows\...\TP1eTP2ComputacaoGrafica.exe`, um `.zip` portátil e, com o Inno Setup instalado, o instalador |

Antes de gerar, os dois scripts rodam os três testes e só continuam se tudo
passar, inclusive a comparação das imagens com as do macOS.

No macOS, o script usa o Python do [python.org](https://www.python.org/downloads/macos/)
(instalador *universal2*). Assim, o app roda em Mac Intel e Apple Silicon, do
macOS 11 em diante. O Python do Homebrew gera um app que só abre na mesma
versão do macOS da máquina em que foi gerado.

Na primeira vez que o programa é aberto, o sistema avisa que ele não é de um
desenvolvedor identificado, porque não é assinado:

- **macOS:** clique com o botão direito no app e escolha *Abrir*. Se não
  aparecer a opção, vá em *Ajustes do Sistema → Privacidade e Segurança* e clique
  em *Abrir Mesmo Assim*.
- **Windows:** na tela azul do SmartScreen, clique em *Mais informações* e
  depois em *Executar assim mesmo*.
