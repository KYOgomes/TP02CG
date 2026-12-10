# Artigo do TP2 (modelo SBC)

- `ARTIGO_TP02GC_final.pdf`: o artigo compilado
- `main.tex`: o fonte do artigo
- `referencias.bib`: as referências
- `sbc-template.sty` e `sbc.bst`: o modelo oficial da SBC para artigos
- `figuras/`: imagens geradas pelo programa e recortes ampliados

## Como compilar

**Overleaf:** em *New Project → Upload Project*, envie um `.zip` com `main.tex`,
`referencias.bib`, `sbc-template.sty`, `sbc.bst` e a pasta `figuras/`. Compile o
`main.tex` com pdfLaTeX.

**TeX Live / MacTeX local:**

```bash
pdflatex main
bibtex main
pdflatex main
pdflatex main
```

As figuras de `figuras/` vêm das imagens de `../imagens/`, que foram geradas pelo
botão *Comparar técnicas* do programa.
