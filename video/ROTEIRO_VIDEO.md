# Roteiro do vídeo — TP2 (até 5 minutos)

Vídeo de demonstração das funções do TP2. A ideia é mostrar, não explicar: cada
fala tem uma frase só.

## Antes de gravar

- Abra o programa e clique na aba **TP2**, com a tela limpa (*Limpar tudo*).
- Deixe **Superamostragem**, **k = 3** e **1x** selecionados.
- Crie uma pasta vazia na Área de Trabalho, por exemplo `imagens_video`.
- Grave a tela com o microfone ligado. No Mac, use Cmd+Shift+5 → *Gravar a Tela
  Inteira*; no Windows, use Win+Alt+R ou o OBS.
- Salve o vídeo nesta pasta, como `apresentacao_tp2.mp4`.

## Roteiro

| Tempo | O que fazer na tela | O que falar |
|---|---|---|
| 0:00–0:15 | Programa aberto na aba TP2. | "TP2 de Computação Gráfica, rasterizador 2D com antialiasing. Caio Glória e Lucas Rodrigues." |
| 0:15–1:00 | **Reta DDA**: dois cliques. **Reta Bresenham**: dois cliques, com a reta quase deitada. **Circunferência**: clique no centro e arraste. **Polígono**: clique 5 vértices e feche com o botão direito. | "Item a: retas DDA e Bresenham, circunferência e polígono, em preto sobre fundo branco." |
| 1:00–1:20 | **Preencher polígono**: escolha uma cor na paleta e clique dentro do polígono. | "Item b: preenchimento do polígono por scanline." |
| 1:20–2:10 | Clique em **Sem antialiasing**, depois em **Superamostragem**, depois em **Média ponderada**. Repita uma vez, passando o mouse sobre a borda da circunferência. | "Itens c, d e e: a mesma cena sem antialiasing, com superamostragem e com média ponderada." |
| 2:10–2:40 | Em **Superamostragem**, arraste o **fator k** de 2 até 4. Aponte o tempo abaixo dos botões de resolução. | "Item f: o fator k define k vezes k amostras por pixel; o tempo de geração aparece aqui." |
| 2:40–3:30 | Clique em **1/4** e alterne **Sem antialiasing** e **Superamostragem**. Depois clique em **1/2**, **1x** e **2x**. | "Ainda o item f: a resolução da imagem. Em resolução baixa, o serrilhado aparece mais e o antialiasing faz mais diferença." |
| 3:30–4:00 | Volte para **1x**. **Exportar PNG**: salve na pasta `imagens_video`. | "Item g: exportação da imagem em PNG." |
| 4:00–4:40 | **Comparar técnicas**: escolha a pasta `imagens_video`. Mostre os tempos na barra de título. Abra a pasta e mostre as 3 imagens. | "A comparação salva a cena nas três técnicas, com o tempo de cada uma." |
| 4:40–5:00 | Clique na aba **TP1** e volte para **TP2**. | "As duas abas usam a mesma cena. Obrigado." |

## Cuidados

- Não use **2x** com **Média ponderada** e **k = 4**: essa combinação leva cerca de 8
  segundos e a janela fica parada nesse tempo.
- Se errar um clique, use **Desfazer** e continue; não precisa regravar.
