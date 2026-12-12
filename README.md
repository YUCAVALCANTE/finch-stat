# Finch.stat

**Observe. Question. Infer.**
Jogo educacional gratuito e open source da [Code Fauna](https://yucavalcante.com/code-fauna/): estatística do zero, em português e inglês.

Página: **https://yucavalcante.com/finch-stat/** (em construção: por enquanto, a ementa)

## O jogo

Na Reserva Avelã, um conselho científico precisa decidir como proteger bosques, campos e lagos, mas os registros não batem entre regiões, estações e instrumentos. Você chega como pesquisador aprendiz, ao lado do tentilhão Finch, para reconstruir a confiança nas evidências. Não há vilão: os obstáculos são ruído, viés, recursos limitados e conclusões precipitadas. Uma conclusão inconclusiva bem justificada também é uma vitória.

| Ato | Mundos |
| --- | --- |
| I · Observe | 01 Field Notes, 02 Survey, 03 Shape, 04 Relations |
| II · Experiment | 05 Chance, 06 Models, 07 Repetition, 08 Sampling Lab |
| III · Infer | 09 Estimate, 10 Resample, 11 Hypotheses, 12 Compare |
| IV · Advise | 13 Regression, 14 Experiment Design, 15 Bayes, 16 Evidence |

Cada investigação segue seis etapas: perguntar, coletar, explorar, inferir, comunicar e revisar. O MVP cobre os mundos 01 a 04, com diário de campo, mapa da reserva e bancada de gráficos. Não exige programação: só a aritmética da escola.

A referência oficial é o GDD conceitual v1.0, no [hub da Code Fauna](https://github.com/YUCAVALCANTE/code-fauna/tree/main/docs/gdd).

## Estrutura

```
index.html                 a ementa, GERADA por ferramentas/gerar_pagina.py (não edite à mão)
ferramentas/conteudo.py    textos dos 16 mundos, ciclo, missões, personagens e rubrica (PT/EN)
404.html                   página de erro do GitHub Pages
manifest.webmanifest       nome, cores e ícones para instalar no celular
css/finch.css              identidade visual: caderno naturalista (verde floresta, marfim, grafite, ocre, azul ardósia)
js/finch.js                idioma PT/EN, animações pausáveis, revelação ao rolar, menu ativo
js/bancada.js              bancada de amostragem "O intervalo que se move" (mundo 09)
img/                       ícone, glifos dos mundos e emblemas (SVG), PNGs e imagem de compartilhamento
fontes/                    Newsreader, Atkinson Hyperlegible e IBM Plex Mono (SIL OFL, servidas localmente)
testes/e2e.js              testes no Chromium: conteúdo, bancada, idioma, acessibilidade, celular, 404
docs/github/               ruleset sugerido para proteger a main
```

Sem cookies, sem rastreamento e sem chamadas externas. As animações param sozinhas com "reduzir movimento" do sistema, e o botão de pausa no topo vale para qualquer pessoa. A bancada tem alternativa em tabela e descreve cada amostra em texto.

## Rodar localmente

```
python3 ferramentas/gerar_pagina.py                # depois de mudar ferramentas/conteudo.py
python3 -m http.server 8000                        # abra http://localhost:8000/
node testes/e2e.js http://localhost:8000/          # precisa do Playwright
node ferramentas/gerar_imagens.js http://localhost:8000/   # regenera PNGs e imagem de compartilhamento
```

## Licença

Código sob [AGPL-3.0](LICENSE). Conteúdo e arte original sob [CC BY-NC-SA 4.0](LICENSE-CONTEUDO): pode usar em aulas e projetos sem fins lucrativos, citando a fonte, mas não vender. Os nomes e logos da Code Fauna seguem a [política de marca](https://github.com/YUCAVALCANTE/code-fauna/blob/main/MARCA.md). As fontes seguem a SIL Open Font License (arquivos em `fontes/`).
