# Acessibilidade do Finch.stat

Auditoria feita em 13/12/2026, no mesmo formato da do Silk.web. Meta: WCAG 2.2 nível AA em todas as telas do jogo, da ementa e das aulas.

## Como foi feita

O script `testes/acessibilidade.mjs` abre o site no Chromium (Playwright) e passa o [axe-core](https://github.com/dequelabs/axe-core) com as regras WCAG 2.0, 2.1 e 2.2 (A e AA) e as boas práticas. Além do axe, ele confere em cada tela:

- se a página rola para o lado (não pode);
- se algum alvo de toque fica menor que 24 × 24 px (WCAG 2.5.8), fora links dentro de texto corrido;
- se o foco do teclado aparece (contorno ou sombra de pelo menos 2 px) ao andar com Tab;
- se, com "reduzir movimento" ligado, o Finch e a trilha ficam parados.

Ele roda em três tamanhos: computador (1280 × 900), celular (iPhone 13) e uma tela de 320 px de largura (WCAG 1.4.10, refluxo).

## Telas auditadas

- Início na primeira visita e com progresso (os 16 mundos, com os futuros travados).
- Lição em tela focada: ideia, palavra nova, exemplo resolvido, conferência com erro e certa.
- Missão: previsão com grau de certeza, bancada depois da previsão, mapa de amostragem, pontos arrastáveis, correlação, árvore de probabilidades, ajuste de modelos, simulação repetida, laboratório de amostragem, rede de intervalos, bootstrap, permutação, simulação de valores-p, reta de regressão, sorteio de parcelas, priori e posteriori, gráfico de floresta, retorno de erro e acerto com o botão fixo.
- Bancadas dos Atos II a IV: a árvore tem uma lista de botões (com o produto de cada caminho) que faz o mesmo que clicar no desenho; os gráficos de simulação, modelo, amostragem, intervalos, reamostragem, poder, regressão, Bayes e floresta têm descrição em texto que se atualiza (frequência, média, desvio padrão, forma) e tabelas com os números; os controles de parâmetro são deslizantes nativos com rótulo e valor lido em voz alta.
- Diagnóstico "Já sei um pouco": pergunta, retorno e resultado.
- Diário de campo, revisão espaçada, certificado e a janela de ajustes.
- Início em inglês.
- Ementa (`/ementa/`), duas aulas (`/aulas/...`) e a página 404.

## O que a auditoria achou e como ficou

| Problema | Onde | Critério | Correção |
|---|---|---|---|
| Pontos arrastáveis com menos de 24 px | bancadas de distribuição e de arrastar, no celular | 2.5.8 | círculo de toque invisível que cresce quando o gráfico encolhe |
| Parcelas do mapa com menos de 24 px | mapa da reserva em 320 px | 2.5.8 | colunas com mínimo de 24 px e espaçamento menor em telas estreitas |
| Títulos pulando nível (h1 → h3) | previsão e bancada da missão | 1.3.1 | títulos viraram h2 |
| Resumos de "Como funciona" pequenos | início | 2.5.8 | altura mínima de 32 px e marcador próprio |
| Cabeçalho de coluna vazio | tabela de calibração do diário | 1.3.1 | coluna ganhou o nome "Proporção" |
| Página rolando para o lado | diário em celular e 320 px | 1.4.10 | a tabela rola dentro de uma região com nome e foco de teclado |
| Nome acessível diferente do texto visível | botão EN/PT da ementa | 2.5.3 | o nome começa com o texto visível ("EN: Switch to English") |
| Link da marca sem nome no celular | ementa | 2.4.4 / 4.1.2 | `aria-label="Finch.stat"` |
| "< Code Fauna" e trilha de navegação pequenos | ementa, aulas e 404 | 2.5.8 | altura mínima de 24 px |

Resultado: **0 problemas** nas três larguras.

## Revisão de UI e UX (13/12/2026)

- "< Code Fauna" agora aparece também no topo da tela focada (lição, missão e diagnóstico), antes da marca, como manda o padrão dos jogos. No celular fica só "<".
- Revisão sem nada para revisar: a tela explica quando a revisão começa, em vez de mostrar duas frases que se contradiziam.
- Botões de volta com o mesmo texto: "Voltar ao início" no topo das telas e "Seguir a jornada" como ação principal.
- Título da aba do jogo igual ao título da página ("Curso de estatística grátis, jogando, do zero").
- Conferidos: todos os textos fixos existem em PT e EN; privacidade e termos no rodapé do início; sistema mostra onde a pessoa está (barra de progresso, contador "Missão n/8", nível e XP); erro nunca trava (cada resposta vem explicada e dá para tentar de novo); fechar (×) e voltar sempre visíveis.

## Tela inicial em caderno de campo (13/12/2026)

A tela inicial virou um caderno de campo desenhado (nanquim e aquarela, anotações à mão, trilha pelos 16 mundos). Cuidados:

- Todo desenho é decorativo (`aria-hidden`); o que importa (mundo, tema, progresso, missões) continua em texto.
- A letra manuscrita (Caveat) só aparece em anotações e títulos grandes, sempre com contraste AA; o texto corrido segue em Atkinson Hyperlegible.
- O número de cada mundo, que agora fica no carimbo, também está no título para leitor de tela ("Mundo 01: Field Notes").
- Aves voando, folha caindo e a página que vira param com "reduzir movimento" (a auditoria confere).
- Auditoria refeita: 0 problemas nas três larguras.

## Lições e missões em caderno de campo (13/12/2026)

As telas focadas ganharam o mesmo estilo: página pautada com espiral, previsão como bilhete, retornos como fichas presas e regra do diário com carimbo. Os textos continuam em Atkinson Hyperlegible; a letra manuscrita fica nos rótulos curtos (etapa, quem fala, títulos de retorno). Em 320 px a página encolhe as margens para o mapa da reserva manter parcelas de 24 px. A auditoria agora espera a página terminar de virar antes de medir e, com `PRINTS=pasta`, guarda uma imagem de cada tela. Resultado: 0 problemas.

## Conferido à mão

- Tudo funciona só com teclado: Tab para andar, Enter ou Espaço para escolher, setas para mover os pontos arrastáveis.
- Mensagens de acerto, erro e mudança de tela são anunciadas numa região `aria-live`.
- O idioma da página muda junto com o texto (`lang`), e nomes em inglês dentro do texto em português têm `lang="en"`.
- A opção "Reduzir movimento" nos ajustes funciona mesmo sem a preferência do sistema.

## O que ainda falta

- Teste com leitor de tela de verdade (NVDA, VoiceOver no iPhone e TalkBack).
- Teste com pessoas, incluindo quem usa ampliação de tela ou só teclado.
- Uma tabela alternativa com os números de cada gráfico das bancadas ajudaria quem usa leitor de tela.

## Como rodar

```sh
npm i --no-save playwright axe-core@4
python3 -m http.server 8000
node testes/acessibilidade.mjs http://localhost:8000/
```

O CI roda essa auditoria em todo PR, e o PR só entra com zero problemas.
- Projeto final: cada pergunta é um grupo de opções (radiogroup) rotulado pelo próprio enunciado, o número tem rótulo; a nota é anunciada, recebe o foco e a rubrica vem numa tabela; o retorno aparece junto de cada pergunta a revisar. A auditoria cobre a tela do projeto e a nota com retornos.
