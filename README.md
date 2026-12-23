# Finch.stat

**Observe. Question. Infer.**
Jogo educacional gratuito e open source da [Code Fauna](https://yucavalcante.com/code-fauna/): estatística do zero, em português e inglês.

Jogo: **https://yucavalcante.com/finch-stat/** (mundos 01 a 16) · Ementa: **https://yucavalcante.com/finch-stat/ementa/**

## O jogo

Na Reserva Avelã, um conselho científico precisa decidir como proteger bosques, campos e lagos, mas os registros não batem entre regiões, estações e instrumentos. Você chega como pesquisador aprendiz, ao lado do tentilhão Finch, para reconstruir a confiança nas evidências. Não há vilão: os obstáculos são ruído, viés, recursos limitados e conclusões precipitadas. Uma conclusão inconclusiva bem justificada também é uma vitória.

| Ato | Mundos |
| --- | --- |
| I · Observe | 01 Field Notes, 02 Survey, 03 Shape, 04 Relations |
| II · Experiment | 05 Chance, 06 Models, 07 Repetition, 08 Sampling Lab |
| III · Infer | 09 Estimate, 10 Resample, 11 Hypotheses, 12 Compare |
| IV · Advise | 13 Regression, 14 Experiment Design, 15 Bayes, 16 Evidence |

Cada investigação segue seis etapas: perguntar, coletar, explorar, inferir, comunicar e revisar. Os 16 mundos (Atos I a IV) estão jogáveis, com diário de campo, mapa da reserva e bancadas de experimento. Não exige programação: só a aritmética da escola.

## Como se joga (mundos 01 a 16)

São 32 missões, duas por mundo. Cada uma tem três etapas e um caso novo no fim (transferência):

Como nos primeiros jogos da coleção: a tela inicial tem a cena da reserva com o Finch, o botão "Começar a jornada", nível, XP e sequência de dias, e os 16 mundos da reserva. As missões abrem em ordem; o diagnóstico "Já sei um pouco" libera as que você já domina e para no ato em que você erra duas perguntas. Lição e missão abrem em tela focada: um passo por vez, barra de progresso no topo e botão fixo embaixo.

1. **Lição curta** antes da missão: a ideia, os termos com exemplo do dia a dia e um exemplo resolvido.
2. **Previsão com grau de certeza** (chute, acho, tenho certeza) antes de cada experimento. Errar com certeza não tira ponto: a surpresa é o que fixa a ideia, e o Diário de campo mostra a sua calibração.
3. **Bancada**: um experimento com meta, não um formulário. São 22 tipos: no Ato I, classificar fichas, amostrar parcelas no mapa e repetir o plano 200 vezes, arrastar pontos de uma distribuição, desenhar o boxplot à mão, adivinhar a correlação, mover um ponto atípico, separar grupos, tabela de contingência e outros; no Ato II, árvore de probabilidades, simulação repetida (frequência rumo à probabilidade, sequências), ajuste de modelos binomial/Poisson/normal/uniforme aos dados e laboratório de amostragem (centenas de amostras, erro padrão e TCL); no Ato III, rede de intervalos de confiança (cobertura, nível, z × t), reamostragem (bootstrap, permutação e troca de sinais em pares) e simulação de poder (valores-p de milhares de estudos); no Ato IV, reta de regressão ajustada à mão (resíduos, R² e mínimos quadrados), sorteio de parcelas simples × em blocos, priori e posteriori bayesianas (Beta) e gráfico de floresta para combinar estudos.
4. **Pistas em degraus**: a última é um exemplo resolvido. Nada de vidas nem cronômetro.
5. **Regra do diário** ao fim de cada etapa e revisão espaçada (Leitner) nos dias seguintes.

Depois das 32 missões vem o **projeto final "O estado da Reserva Avelã"** (#/projeto): um dossiê de experimento e nove perguntas distribuídas nos cinco critérios da rubrica do GDD (pergunta e desenho 20, exploração e qualidade 20, inferência e método 25, interpretação 25, comunicação 10). Aprova com 80 pontos e sem erro crítico (afirmar causa sem desenho que a sustente ou ler o valor-p como probabilidade da hipótese nula); dá para revisar e reenviar. O conteúdo é gerado de ferramentas/projeto_final.py para conteudo/projeto.json.

Os dados da reserva são simulados e isso é dito na tela. Login (Google ou GitHub) é opcional: guarda o progresso na nuvem e libera o certificado com código de validação ao concluir as 32 missões e ser aprovado no projeto final (o projeto aprovado entra no progresso como missoes["projeto-final"], por isso o mínimo do certificado no banco é 33).

A referência oficial é o GDD conceitual v1.0, no [hub da Code Fauna](https://github.com/YUCAVALCANTE/code-fauna/tree/main/docs/gdd).

## Estrutura

```
index.html                 o jogo (o endereço raiz abre o jogo, como no Coral.py e no Silk.web)
ementa/index.html          a ementa, GERADA por ferramentas/gerar_pagina.py (não edite à mão)
ferramentas/conteudo.py    textos dos 16 mundos, ciclo, missões, personagens e rubrica (PT/EN)
404.html                   página de erro do GitHub Pages
manifest.webmanifest       nome, cores e ícones para instalar no celular
css/finch.css              identidade visual: caderno naturalista (verde floresta, marfim, grafite, ocre, azul ardósia)
js/finch.js                idioma PT/EN, animações pausáveis, revelação ao rolar, menu ativo
js/bancada.js              bancada de amostragem "O intervalo que se move" (mundo 09)
img/                       ícone, glifos dos mundos e emblemas (SVG), PNGs e imagem de compartilhamento
fontes/                    Newsreader, Atkinson Hyperlegible, IBM Plex Mono e Caveat (SIL OFL, servidas localmente)
testes/e2e.js              testes no Chromium: conteúdo, bancada, idioma, acessibilidade, celular, 404
docs/github/               ruleset sugerido para proteger a main
jogar/index.html           redireciona o endereço antigo para a raiz (mantém a rota)
                           rotas do jogo: #/ (início), #/diagnostico, #/licao/<id>, #/missao/<id>, #/diario, #/revisao, #/projeto, #/certificado
js/jogo/                   motor, bancadas (bancadas-exp.js: as dos Atos II a IV), lógica estatística, estado, revisão, conquistas, conta, métricas, certificado;
                           floresta.js desenha a Reserva Avelã em nanquim e aquarela (cena inicial); mapa.js monta o mapa dos 16 lugares
css/jogo.css               visual do jogo
ferramentas/gerar_missoes.py   FONTE das missões (PT/EN): Ato I no próprio arquivo, Atos II a IV em missoes_ato2.py, missoes_ato3.py e missoes_ato4.py;
                               gera conteudo/mundos.json e conteudo/missoes/*.json
ferramentas/mapa/              pinta o mapa, os 16 lugares e a mesa das lições (gerar_mapa.py; posições em conteudo/mapa.json)
ferramentas/gerar_aulas.py     gera as páginas de aula aulas/<slug>/ (SEO) a partir das missões
supabase/esquema.sql       tabela progresso_stat, certificado FST e métricas 'stat' (rodar no SQL Editor)
testes/jogo.mjs            joga todas as missões de ponta a ponta no Chromium (com axe, se instalado)
testes/acessibilidade.mjs  auditoria WCAG 2.2 AA de todas as telas (computador, celular e 320 px)
ACESSIBILIDADE.md          resultado da auditoria e o que ainda falta
```

Sem cookies e sem rastreamento. A página da ementa não faz chamadas externas; o jogo só fala com o Supabase da Code Fauna quando a pessoa entra na conta ou para métricas anônimas de uso (nunca o que ela digita). As animações param sozinhas com "reduzir movimento" do sistema, e o botão de pausa no topo vale para qualquer pessoa. A bancada tem alternativa em tabela e descreve cada amostra em texto.

## Rodar localmente

```
python3 ferramentas/gerar_missoes.py               # depois de mudar as missões
python3 ferramentas/gerar_aulas.py                 # páginas de aula (e lista de URLs para o sitemap)
python3 ferramentas/gerar_pagina.py                # depois de mudar ferramentas/conteudo.py
python3 -m http.server 8000                        # abra http://localhost:8000/
node testes/e2e.js http://localhost:8000/          # precisa do Playwright
node testes/jogo.mjs http://localhost:8000/        # o jogo inteiro (npm i --no-save axe-core@4 para o axe)
node testes/acessibilidade.mjs http://localhost:8000/  # auditoria de acessibilidade (axe-core@4)
node ferramentas/gerar_imagens.js http://localhost:8000/   # regenera PNGs e imagem de compartilhamento
```

## Licença

Código sob [AGPL-3.0](LICENSE). Conteúdo e arte original sob [CC BY-NC-SA 4.0](LICENSE-CONTEUDO): pode usar em aulas e projetos sem fins lucrativos, citando a fonte, mas não vender. Os nomes e logos da Code Fauna seguem a [política de marca](https://github.com/YUCAVALCANTE/code-fauna/blob/main/MARCA.md). As fontes seguem a SIL Open Font License (arquivos em `fontes/`). A biblioteca de login supabase-js 2.119.2, usada só na conta opcional, é MIT (em `js/vendor/`).
