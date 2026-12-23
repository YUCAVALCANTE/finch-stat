"""Finch.stat · Ato III · Infer (mundos 09 a 12): estimar, reamostrar, hipóteses e comparar.

Importado por ferramentas/gerar_missoes.py. Mesmo formato das missões do Ato I (veja a docstring de lá).
Bancadas novas deste ato (js/jogo/bancadas-exp.js): intervalos, reamostrar, poder.
Os valores-p de permutação são calculados aqui de forma exata (todas as divisões possíveis), para conferir a resposta.
"""
import itertools
import math
import statistics as st

from textos import P, op, termo


def p_permutacao(a, b):
    """Valor-p bilateral exato do teste de permutação para diferença de médias."""
    obs, todos, n = st.mean(a) - st.mean(b), a + b, len(a)
    total = extremos = 0
    for idx in itertools.combinations(range(len(todos)), n):
        dentro = set(idx)
        d = st.mean([todos[i] for i in idx]) - st.mean([todos[i] for i in range(len(todos)) if i not in dentro])
        total += 1
        extremos += abs(d) >= abs(obs) - 1e-9
    return extremos / total


def p_sinais(dif):
    """Valor-p bilateral exato do teste de troca de sinais (pares)."""
    obs = st.mean(dif)
    casos = list(itertools.product([1, -1], repeat=len(dif)))
    return sum(abs(st.mean([s * x for s, x in zip(sg, dif)])) >= abs(obs) - 1e-9 for sg in casos) / len(casos)


# ===================================================================================================
# MUNDO 09 · ESTIMATE
# ===================================================================================================
rede = {
    "id": "a-rede-de-intervalos", "mundo": "09", "quem": "tilia",
    "titulo": P("A rede de intervalos", "The net of intervals"),
    "seo": {"slug": "intervalo-de-confianca",
            "titulo": P("Intervalo de confiança: o que 95% quer dizer, com simulação (aula grátis)", "Confidence interval: what 95% means, with simulation (free lesson)"),
            "descricao": P("Construa intervalos de confiança para a média (média ± 1,96 × erro padrão), veja em simulação que cerca de 95% deles pegam a média verdadeira e entenda por que 99% de confiança deixa o intervalo mais largo.",
                           "Build confidence intervals for the mean (mean ± 1.96 × standard error), see in simulation that about 95% of them catch the true mean and understand why 99% confidence makes the interval wider.")},
    "abertura": P("Começa o Ato III, na Mata Fechada. O conselho não quer mais só a média das asas: quer saber **o quanto confiar** nela. Tília explica que uma estimativa sem margem é como um mapa sem escala. A ferramenta para isso é o intervalo de confiança, e ela quer mostrar o que ele promete (e o que não promete).",
                  "Act III begins, in the Deep Woods. The council no longer wants just the average wing: it wants to know **how far to trust** it. Tília explains that an estimate without a margin is like a map without a scale. The tool for that is the confidence interval, and she wants to show what it promises (and what it doesn't)."),
    "licao": {
        "ideia": [P("Uma **estimativa pontual** é um número só (a média da amostra). Um **intervalo de confiança** acrescenta a margem: estimativa ± multiplicador × erro padrão. Para 95%, o multiplicador é 1,96.",
                    "A **point estimate** is a single number (the sample mean). A **confidence interval** adds the margin: estimate ± multiplier × standard error. For 95%, the multiplier is 1.96."),
                  P("“95% de confiança” fala do **método**: se você repetisse a coleta muitas vezes, uns 95% dos intervalos construídos assim pegariam o valor verdadeiro. Um intervalo específico pegou ou não pegou; você só não sabe qual dos dois. Mais confiança (99%) exige um intervalo mais largo.",
                    "“95% confidence” is about the **method**: if you repeated the data collection many times, about 95% of the intervals built this way would catch the true value. One specific interval either caught it or didn't; you just don't know which. More confidence (99%) needs a wider interval.")],
        "termos": [
            termo("Estimativa pontual", "Point estimate", "Um único número calculado da amostra para chutar o parâmetro.", "A single number computed from the sample to estimate the parameter.",
                  "“Uns 30% dos alunos vêm de ônibus.”", "“About 30% of students come by bus.”", "Média de 50 mm nas asas da amostra.", "A 50 mm average wing in the sample."),
            termo("Intervalo de confiança", "Confidence interval", "Faixa de valores plausíveis para o parâmetro: estimativa ± margem de erro.", "A range of plausible values for the parameter: estimate ± margin of error.",
                  "Pesquisa: 30% ± 3 pontos.", "Poll: 30% ± 3 points.", "Asa média entre 46,08 e 53,92 mm.", "Average wing between 46.08 and 53.92 mm."),
            termo("Nível de confiança", "Confidence level", "A porcentagem de intervalos que pegariam o valor verdadeiro se o estudo fosse repetido muitas vezes.", "The percentage of intervals that would catch the true value if the study were repeated many times.",
                  "Uma rede que pega o peixe em 95 de cada 100 lançamentos.", "A net that catches the fish in 95 of every 100 casts.", "95 de 100 intervalos simulados pegando μ.", "95 of 100 simulated intervals catching μ."),
            termo("Margem de erro", "Margin of error", "A metade da largura do intervalo: multiplicador × erro padrão.", "Half the interval's width: multiplier × standard error.",
                  "Os “± 3 pontos” da pesquisa.", "The poll's “± 3 points”.", "1,96 × 2 = 3,92 mm.", "1.96 × 2 = 3.92 mm."),
        ],
        "exemplo": {
            "contexto": P("Pacotes de sementes: σ = 12 g, amostra de n = 36 pacotes com média 250 g. Qual o intervalo de 95%?", "Seed packets: σ = 12 g, a sample of n = 36 packets with mean 250 g. What's the 95% interval?"),
            "passos": [P("Erro padrão = 12 ÷ √36 = 12 ÷ 6 = **2 g**.", "Standard error = 12 ÷ √36 = 12 ÷ 6 = **2 g**."),
                       P("Margem = 1,96 × 2 = **3,92 g**.", "Margin = 1.96 × 2 = **3.92 g**."),
                       P("Intervalo: 250 ± 3,92 → **[246,08; 253,92] g**.", "Interval: 250 ± 3.92 → **[246.08; 253.92] g**."),
                       P("Interpretação: o método usado pega a média verdadeira em uns 95% das amostras. Não quer dizer que 95% dos pacotes estão nessa faixa.", "Interpretation: the method catches the true mean in about 95% of samples. It doesn't mean 95% of packets fall in that range.")],
            "conclusao": P("O intervalo é sobre a média, não sobre cada pacote; e a confiança é sobre o método, não sobre este intervalo.", "The interval is about the mean, not each packet; and the confidence is about the method, not this one interval."),
        },
        "confira": {
            "pergunta": P("Um intervalo de 95% para a altura média foi [1,60; 1,70] m. Isso quer dizer que…", "A 95% interval for average height was [1.60; 1.70] m. That means…"),
            "opcoes": [op("95% das pessoas têm altura entre 1,60 e 1,70 m", "95% of people are between 1.60 and 1.70 m tall", False, "O intervalo é para a **média**, não para cada pessoa. As alturas variam bem mais.", "The interval is for the **mean**, not each person. Heights vary much more."),
                       op("o método usado pega a média verdadeira em cerca de 95% das amostras", "the method used catches the true mean in about 95% of samples", True, "Isso: a confiança é do procedimento.", "Right: the confidence belongs to the procedure."),
                       op("a média verdadeira muda e fica nessa faixa 95% do tempo, e no resto do tempo sai dela", "the true mean changes and stays in that range 95% of the time, and leaves it the rest of the time", False, "A média verdadeira é fixa; quem varia de amostra para amostra é o intervalo.", "The true mean is fixed; what varies from sample to sample is the interval.")],
        },
    },
    "etapas": [
        {
            "quem": "tilia",
            "pergunta": [P("A bancada conhece a verdade (μ = 50 mm, σ = 10 mm), coisa que na vida real ninguém sabe. Cada amostra de 25 asas vira um intervalo de 95%. Gere **100 intervalos** e conte quantos pegam a linha da média verdadeira.",
                           "The bench knows the truth (μ = 50 mm, σ = 10 mm), something nobody knows in real life. Each sample of 25 wings becomes a 95% interval. Generate **100 intervals** and count how many catch the true-mean line.")],
            "previsao": {"pergunta": P("De 100 intervalos de 95%, quantos devem pegar a média verdadeira?", "Of 100 intervals at 95%, how many should catch the true mean?"),
                         "opcoes": [P("Uns 95, alguns a mais ou a menos", "About 95, give or take a few"), P("Todos os 100", "All 100"), P("Uns 50", "About 50")], "certa": 0,
                         "explica": P("95% é a taxa de acerto do método: em 100 tentativas, algo como 92 a 98 pegam, e uns poucos (em ocre) escapam.", "95% is the method's hit rate: in 100 tries, something like 92 to 98 catch it, and a few (in ochre) miss.")},
            "bancada": {"tipo": "intervalos", "pop": {"mu": 50, "sigma": 10}, "ns": [25], "niveis": [95], "semente": 91, "xr": [40, 60], "eixoX": P("asa (mm)", "wing (mm)"), "unidade": P("mm", "mm"),
                        "meta": [{"n": 25, "nivel": 95, "qtd": 100}]},
            "esperarMeta": True,
            "resposta": {"tipo": "escolha", "pergunta": P("Então, o que quer dizer “95% de confiança”?", "So what does “95% confidence” mean?"), "opcoes": [
                op("Que 95% das asas medidas na reserva ficam dentro do intervalo calculado", "That 95% of the wings measured in the reserve fall inside the interval", False, "Os intervalos têm uns 8 mm de largura; as asas variam de 30 a 70 mm. O intervalo é para a média.", "The intervals are about 8 mm wide; wings range from 30 to 70 mm. The interval is for the mean."),
                op("Que o método pega a média verdadeira em cerca de 95% das amostras", "That the method catches the true mean in about 95% of samples", True, "Isso: foi o que você viu, uns 95 de 100 intervalos em verde.", "Right: that's what you saw, about 95 of 100 intervals in green."),
                op("Que a média verdadeira está dentro de todos os intervalos", "That the true mean is inside every interval", False, "Os intervalos em ocre não pegaram: uns 5 em 100 escapam.", "The ochre intervals missed: about 5 in 100 get away.")]},
            "pistas": [P("Clique em “+ 100 amostras” e leia o painel “Pegaram a média verdadeira”.", "Click “+ 100 samples” and read the “Caught the true mean” panel."),
                       P("Linhas verdes cruzam a linha de μ; as ocre ficam todas de um lado.", "Green lines cross the μ line; ochre ones lie entirely to one side."),
                       P("Exemplo resolvido: uns 95 de 100 intervalos pegam μ. A confiança é a taxa de acerto do método.", "Worked example: about 95 of 100 intervals catch μ. Confidence is the method's hit rate.")],
            "regra": P("Confiança de 95% = o método acerta em ~95% das amostras. Cada intervalo, sozinho, pegou ou não pegou.", "95% confidence = the method succeeds in ~95% of samples. Each interval on its own either caught it or didn't."),
        },
        {
            "quem": "tilia",
            "pergunta": [P("Agora na vida real: uma amostra de **n = 25** asas deu **média 50 mm**, e sabemos que **σ = 10 mm**. Qual é o **limite de baixo** do intervalo de 95%?",
                           "Now in real life: a sample of **n = 25** wings gave a **mean of 50 mm**, and we know **σ = 10 mm**. What is the **lower limit** of the 95% interval?")],
            "resposta": {"tipo": "numero", "valor": 46.08, "tol": 0.02, "casas": 2, "unidade": P("mm", "mm"),
                         "erros": [{"valor": 48, "fb": P("48 = 50 − 2 tira só um erro padrão. Para 95%, multiplique o erro padrão por 1,96.", "48 = 50 − 2 subtracts just one standard error. For 95%, multiply the standard error by 1.96.")},
                                   {"valor": 30.4, "fb": P("50 − 1,96 × 10 usou σ, não o erro padrão. Divida σ por √n primeiro.", "50 − 1.96 × 10 used σ, not the standard error. Divide σ by √n first.")}]},
            "pistas": [P("Erro padrão = σ ÷ √n = 10 ÷ 5.", "Standard error = σ ÷ √n = 10 ÷ 5."),
                       P("Margem = 1,96 × 2.", "Margin = 1.96 × 2."),
                       P("Exemplo resolvido: EP = 2; margem = 3,92; intervalo = [**46,08**; 53,92] mm.", "Worked example: SE = 2; margin = 3.92; interval = [**46.08**; 53.92] mm.")],
            "concluir": P("Relato completo: “asa média de 50 mm (IC 95%: 46,08 a 53,92 mm; n = 25)”.", "Full report: “average wing 50 mm (95% CI: 46.08 to 53.92 mm; n = 25)”."),
            "regra": P("IC 95% da média = média ± 1,96 × σ ÷ √n.", "95% CI for the mean = mean ± 1.96 × σ ÷ √n."),
        },
        {
            "quem": "atlas",
            "pergunta": [P("O conselho quer “mais certeza”: 99%. Gere **100 intervalos de 90%** e **100 de 99%** e compare a cobertura e a largura média.", "The council wants “more certainty”: 99%. Generate **100 intervals at 90%** and **100 at 99%** and compare coverage and average width.")],
            "previsao": {"pergunta": P("Intervalos de 99% em relação aos de 90% serão…", "Intervals at 99% compared with 90% will be…"),
                         "opcoes": [P("mais estreitos, porque são mais confiáveis", "narrower, because they're more reliable"), P("mais largos", "wider"), P("da mesma largura", "the same width")], "certa": 1,
                         "explica": P("Para pegar μ mais vezes, a rede precisa ser maior: o multiplicador sobe de 1,645 para 2,576.", "To catch μ more often, the net has to be bigger: the multiplier rises from 1.645 to 2.576.")},
            "bancada": {"tipo": "intervalos", "pop": {"mu": 50, "sigma": 10}, "ns": [25], "niveis": [90, 95, 99], "semente": 92, "xr": [40, 60], "eixoX": P("asa (mm)", "wing (mm)"), "unidade": P("mm", "mm"),
                        "meta": [{"n": 25, "nivel": 90, "qtd": 100}, {"n": 25, "nivel": 99, "qtd": 100}]},
            "esperarMeta": True,
            "resposta": {"tipo": "escolha", "pergunta": P("Qual é o preço de subir de 90% para 99%?", "What's the price of going from 90% to 99%?"), "opcoes": [
                op("Nenhum: 99% é melhor em tudo, sem perda", "None: 99% is better in every way, with no loss", False, "Compare a largura média na tabela: o intervalo de 99% é bem mais largo.", "Compare the average width in the table: the 99% interval is much wider."),
                op("Intervalos mais largos, menos precisos", "Wider, less precise intervals", True, "Isso: mais confiança custa largura. Para ter as duas coisas, só aumentando n.", "Right: more confidence costs width. To have both, you need a bigger n."),
                op("Pegam μ menos vezes", "They catch μ less often", False, "É o contrário: os de 99% pegam quase sempre.", "It's the opposite: the 99% ones almost always catch it.")]},
            "pistas": [P("Escolha 90%, gere 100; depois 99%, gere 100.", "Choose 90%, generate 100; then 99%, generate 100."),
                       P("Olhe as colunas “pegaram μ” e “largura média”.", "Look at the “caught μ” and “average width” columns."),
                       P("Exemplo resolvido: 90% → largura ≈ 6,6 mm, cobre ~90%; 99% → largura ≈ 10,3 mm, cobre ~99%.", "Worked example: 90% → width ≈ 6.6 mm, covers ~90%; 99% → width ≈ 10.3 mm, covers ~99%.")],
            "regra": P("Mais confiança, intervalo mais largo. Para estreitar sem perder confiança, aumente n.", "More confidence, wider interval. To narrow it without losing confidence, increase n."),
        },
    ],
    "transferencia": {
        "quem": "atlas",
        "pergunta": [P("Na pesquisa da portaria, **40 de 100** visitantes disseram que voltariam. Para proporções, o erro padrão é √(p̂·(1 − p̂) ÷ n). Qual a **margem de erro** de 95%?",
                       "In the gate survey, **40 of 100** visitors said they'd come back. For proportions, the standard error is √(p̂·(1 − p̂) ÷ n). What's the 95% **margin of error**?")],
        "resposta": {"tipo": "numero", "valor": round(1.96 * math.sqrt(0.4 * 0.6 / 100), 3), "tol": 0.002, "casas": 3,
                     "erros": [{"valor": 0.049, "fb": P("0,049 é o erro padrão. A margem multiplica por 1,96.", "0.049 is the standard error. The margin multiplies by 1.96.")},
                               {"valor": 0.0047, "fb": P("Faltou a raiz: √(0,24 ÷ 100) = 0,049.", "The square root is missing: √(0.24 ÷ 100) = 0.049.")}]},
        "pistas": [P("p̂ = 0,4 e n = 100.", "p̂ = 0.4 and n = 100."),
                   P("EP = √(0,4 × 0,6 ÷ 100) = √0,0024 ≈ 0,049.", "SE = √(0.4 × 0.6 ÷ 100) = √0.0024 ≈ 0.049."),
                   P("Exemplo resolvido: margem = 1,96 × 0,049 ≈ **0,096**, ou seja, 40% ± 9,6 pontos: de 30,4% a 49,6%.", "Worked example: margin = 1.96 × 0.049 ≈ **0.096**, that is, 40% ± 9.6 points: from 30.4% to 49.6%.")],
        "regra": P("IC de proporção: p̂ ± 1,96 × √(p̂·(1 − p̂) ÷ n).", "CI for a proportion: p̂ ± 1.96 × √(p̂·(1 − p̂) ÷ n)."),
    },
    "revisao": [{"quem": "tilia", "pergunta": P("Um intervalo de 95% para a média deu [12; 18]. Qual frase está certa?", "A 95% interval for the mean came out [12; 18]. Which statement is right?"),
                 "resposta": {"tipo": "escolha", "opcoes": [
                     op("95% dos dados estão entre 12 e 18, e os outros 5% ficam fora dessa faixa", "95% of the data lie between 12 and 18, and the other 5% fall outside this range", False, "O intervalo é para a média, não para os dados.", "The interval is for the mean, not the data."),
                     op("Intervalos feitos desse jeito pegam a média verdadeira em uns 95% das amostras", "Intervals built this way catch the true mean in about 95% of samples", True, "Isso: confiança é a taxa de acerto do método.", "Right: confidence is the method's hit rate.")]}},
                {"quem": "tilia", "pergunta": P("σ = 20 e n = 100. Qual a margem de erro de 95% da média?", "σ = 20 and n = 100. What's the 95% margin of error for the mean?"),
                 "resposta": {"tipo": "numero", "valor": 3.92, "tol": 0.01, "casas": 2}}],
    "diario": P("Estimativa pontual + margem = intervalo. IC 95% da média: média ± 1,96·σ/√n; de proporção: p̂ ± 1,96·√(p̂(1−p̂)/n). A confiança é do método (~95% dos intervalos pegam o valor verdadeiro), não de um intervalo específico. Mais confiança → mais largo; mais n → mais estreito.",
                "Point estimate + margin = interval. 95% CI for a mean: mean ± 1.96·σ/√n; for a proportion: p̂ ± 1.96·√(p̂(1−p̂)/n). The confidence belongs to the method (~95% of intervals catch the true value), not to one interval. More confidence → wider; more n → narrower."),
}

# --------------------------------------------------------------------------------------------------
poucos = {
    "id": "poucos-ninhos", "mundo": "09", "quem": "bruma",
    "titulo": P("Poucos ninhos", "Few nests"),
    "seo": {"slug": "distribuicao-t-de-student",
            "titulo": P("Distribuição t de Student, viés e precisão: intervalo com amostras pequenas (aula grátis)", "Student's t distribution, bias and precision: intervals with small samples (free lesson)"),
            "descricao": P("Veja em simulação por que, com amostra pequena e desvio padrão estimado, o multiplicador 1,96 erra para menos e o t de Student corrige. Entenda também a diferença entre viés (erro sistemático) e imprecisão (erro aleatório).",
                           "See in simulation why, with a small sample and an estimated standard deviation, the 1.96 multiplier falls short and Student's t fixes it. Also understand the difference between bias (systematic error) and imprecision (random error).")},
    "abertura": P("Bruma só conseguiu medir 9 ninhos de beija-flor nesta temporada: subir nas árvores é caro e arriscado. Ninguém sabe o σ verdadeiro, então ela vai usar o desvio padrão da própria amostra. Com tão poucos dados, a receita “± 1,96 erros padrão” ainda serve?",
                  "Bruma only managed to measure 9 hummingbird nests this season: climbing trees is costly and risky. Nobody knows the true σ, so she'll use the sample's own standard deviation. With so little data, does the “± 1.96 standard errors” recipe still work?"),
    "licao": {
        "ideia": [P("Quando σ é desconhecido, usamos o **s** da amostra. Com amostra pequena, s erra bastante (às vezes sai pequeno demais), e os intervalos com 1,96 ficam curtos demais. A **distribuição t de Student** corrige isso com um multiplicador maior, que depende dos **graus de liberdade** (n − 1).",
                    "When σ is unknown, we use the sample's **s**. With a small sample, s is quite unreliable (sometimes too small), and intervals with 1.96 come out too short. **Student's t distribution** fixes this with a bigger multiplier that depends on the **degrees of freedom** (n − 1)."),
                  P("E dois tipos de erro que não se confundem: **viés** é erro sistemático, que puxa sempre para o mesmo lado e não some com mais dados; **imprecisão** é erro aleatório, que diminui quando n cresce.",
                    "And two kinds of error not to confuse: **bias** is systematic error that always pulls the same way and doesn't go away with more data; **imprecision** is random error, which shrinks as n grows.")],
        "termos": [
            termo("t de Student", "Student's t", "Distribuição parecida com a normal, mas com caudas mais pesadas, usada quando σ é estimado por s. Com n grande, vira a normal.",
                  "A distribution like the normal but with heavier tails, used when σ is estimated by s. With large n, it becomes the normal.",
                  "Usada em quase todo estudo com amostra pequena.", "Used in almost every small-sample study.", "t = 2,306 com 9 ninhos (8 graus de liberdade).", "t = 2.306 with 9 nests (8 degrees of freedom)."),
            termo("Graus de liberdade", "Degrees of freedom", "Aqui, n − 1: quanto mais, mais a t se parece com a normal e menor o multiplicador.", "Here, n − 1: the more, the closer t is to the normal and the smaller the multiplier.",
                  "Com 5 dados, 4 graus de liberdade.", "With 5 data points, 4 degrees of freedom.", "9 ninhos → 8 graus de liberdade.", "9 nests → 8 degrees of freedom."),
            termo("Viés", "Bias", "Erro sistemático: a estimativa erra sempre para o mesmo lado. Mais dados não resolvem.", "Systematic error: the estimate always misses the same way. More data doesn't fix it.",
                  "Uma balança que marca 2 kg a mais.", "A scale that reads 2 kg too high.", "Medir só ninhos perto da trilha.", "Measuring only nests near the trail."),
            termo("Imprecisão", "Imprecision", "Erro aleatório: a estimativa varia em volta do valor certo. Diminui com n maior.", "Random error: the estimate varies around the right value. It shrinks with a larger n.",
                  "Pesquisas pequenas dão resultados mais espalhados.", "Small polls give more scattered results.", "9 ninhos sorteados: média honesta, mas instável.", "9 randomly picked nests: an honest but unstable mean."),
        ],
        "exemplo": {
            "contexto": P("n = 16 caramujos, média 20 mm, s = 4 mm. Com 15 graus de liberdade, t = 2,131.", "n = 16 snails, mean 20 mm, s = 4 mm. With 15 degrees of freedom, t = 2.131."),
            "passos": [P("EP = s ÷ √n = 4 ÷ 4 = **1 mm**.", "SE = s ÷ √n = 4 ÷ 4 = **1 mm**."),
                       P("Margem = 2,131 × 1 = **2,131 mm** (com 1,96 seria 1,96 mm: curto demais).", "Margin = 2.131 × 1 = **2.131 mm** (with 1.96 it would be 1.96 mm: too short)."),
                       P("IC 95%: [17,87; 22,13] mm.", "95% CI: [17.87; 22.13] mm."),
                       P("Condições: caramujos independentes e sem assimetria forte nem valores muito fora da curva (com n pequeno, isso importa).", "Conditions: independent snails with no strong skew or extreme outliers (with small n, that matters).")],
            "conclusao": P("σ desconhecido + n pequeno → t. Com n grande, t e 1,96 quase coincidem.", "Unknown σ + small n → t. With large n, t and 1.96 nearly coincide."),
        },
        "confira": {
            "pergunta": P("Aumentar o tamanho da amostra resolve o viés de medir só ninhos perto da trilha?", "Does increasing the sample size fix the bias of measuring only nests near the trail?"),
            "opcoes": [op("Sim, com mais ninhos tudo se acerta: os erros de um lado e do outro se compensam", "Yes, with more nests everything evens out: errors on one side and the other cancel out", False, "Mais ninhos perto da trilha só dão uma estimativa mais precisa do lugar errado.", "More nests near the trail just give a more precise estimate of the wrong place."),
                       op("Não: viés é sistemático; é preciso mudar o jeito de escolher os ninhos", "No: bias is systematic; you have to change how nests are chosen", True, "Isso: n maior combate imprecisão, não viés.", "Right: a bigger n fights imprecision, not bias.")],
        },
    },
    "etapas": [
        {
            "quem": "bruma",
            "pergunta": [P("A bancada simula amostras de só **5 ninhos**, sem conhecer σ. Compare dois jeitos de fazer o intervalo de 95% com o s da amostra: **z = 1,96** e **t de Student**. Gere 200 de cada.",
                           "The bench simulates samples of only **5 nests**, without knowing σ. Compare two ways to build the 95% interval with the sample's s: **z = 1.96** and **Student's t**. Generate 200 of each.")],
            "previsao": {"pergunta": P("Com n = 5 e o multiplicador 1,96, os intervalos vão pegar μ…", "With n = 5 and the 1.96 multiplier, the intervals will catch μ…"),
                         "opcoes": [P("em uns 95% das vezes", "about 95% of the time"), P("em bem menos que 95%", "well under 95% of the time"), P("em mais que 95%", "more than 95% of the time")], "certa": 1,
                         "explica": P("Com 5 dados, s às vezes sai pequeno demais e o intervalo encolhe: a cobertura cai para perto de 88%. O t (2,776 com 4 graus de liberdade) devolve os 95%.", "With 5 data points, s sometimes comes out too small and the interval shrinks: coverage drops to about 88%. The t (2.776 with 4 degrees of freedom) restores 95%.")},
            "bancada": {"tipo": "intervalos", "pop": {"mu": 12, "sigma": 3}, "ns": [5], "niveis": [95], "metodos": ["z", "t"], "semente": 93, "xr": [4, 20], "eixoX": P("diâmetro do ninho (cm)", "nest diameter (cm)"), "unidade": P("cm", "cm"),
                        "meta": [{"n": 5, "nivel": 95, "metodo": "z", "qtd": 200}, {"n": 5, "nivel": 95, "metodo": "t", "qtd": 200}]},
            "esperarMeta": True,
            "resposta": {"tipo": "escolha", "pergunta": P("O que a tabela mostra?", "What does the table show?"), "opcoes": [
                op("Com z = 1,96 a cobertura fica abaixo de 95%; com t ela volta para perto de 95%", "With z = 1.96 coverage falls below 95%; with t it comes back to about 95%", True, "Isso: com amostra pequena e s estimado, o t é o multiplicador honesto.", "Right: with a small sample and estimated s, t is the honest multiplier."),
                op("Os dois cobrem 95%, então tanto faz usar z ou t, mesmo com amostras bem pequenas", "Both cover 95%, so it doesn't matter whether you use z or t, even in small samples", False, "Compare a coluna “pegaram μ”: o z fica visivelmente abaixo.", "Compare the “caught μ” column: z is visibly lower."),
                op("O t cobre menos porque é mais largo", "t covers less because it's wider", False, "Mais largo pega mais vezes, não menos.", "Wider catches more often, not less.")]},
            "pistas": [P("Escolha “z = 1,96”, gere 200; depois “t de Student”, gere 200.", "Choose “z = 1.96”, generate 200; then “Student's t”, generate 200."),
                       P("Compare as duas linhas da tabela.", "Compare the two table rows."),
                       P("Exemplo resolvido: z cobre perto de 88%; t, perto de 95%, com intervalos um pouco mais largos.", "Worked example: z covers about 88%; t, about 95%, with slightly wider intervals.")],
            "regra": P("σ desconhecido e n pequeno: use o multiplicador t com n − 1 graus de liberdade.", "Unknown σ and small n: use the t multiplier with n − 1 degrees of freedom."),
        },
        {
            "quem": "bruma",
            "pergunta": [P("Os 9 ninhos de verdade deram diâmetro médio de **12 cm** com **s = 3 cm**. Qual o **erro padrão** da média?", "The 9 real nests gave a mean diameter of **12 cm** with **s = 3 cm**. What's the **standard error** of the mean?")],
            "resposta": {"tipo": "numero", "valor": 1, "tol": 0.01, "casas": 2, "unidade": P("cm", "cm"),
                         "erros": [{"valor": 3, "fb": P("3 é o desvio padrão dos ninhos. Divida por √9.", "3 is the nests' standard deviation. Divide by √9.")},
                                   {"valor": 0.33, "fb": P("3 ÷ 9 divide por n. O erro padrão divide por √n = 3.", "3 ÷ 9 divides by n. The standard error divides by √n = 3.")}]},
            "pistas": [P("EP = s ÷ √n.", "SE = s ÷ √n."), P("√9 = 3.", "√9 = 3."),
                       P("Exemplo resolvido: 3 ÷ 3 = **1 cm**.", "Worked example: 3 ÷ 3 = **1 cm**.")],
            "regra": P("Sem σ, o erro padrão usa s: s ÷ √n.", "Without σ, the standard error uses s: s ÷ √n."),
        },
        {
            "quem": "finch",
            "pergunta": [P("Com 9 ninhos são **8 graus de liberdade**, e o t de 95% vale **2,306**. Qual o **limite de cima** do intervalo de 95%?", "With 9 nests there are **8 degrees of freedom**, and the 95% t is **2.306**. What is the **upper limit** of the 95% interval?")],
            "resposta": {"tipo": "numero", "valor": 14.306, "tol": 0.01, "casas": 2, "unidade": P("cm", "cm"),
                         "erros": [{"valor": 13.96, "fb": P("12 + 1,96 usou o multiplicador da normal. Com 9 ninhos e s estimado, use t = 2,306.", "12 + 1.96 used the normal multiplier. With 9 nests and estimated s, use t = 2.306.")},
                                   {"valor": 18.92, "fb": P("12 + 2,306 × 3 usou s em vez do erro padrão (1).", "12 + 2.306 × 3 used s instead of the standard error (1).")}]},
            "pistas": [P("Limite de cima = média + t × EP.", "Upper limit = mean + t × SE."), P("12 + 2,306 × 1.", "12 + 2.306 × 1."),
                       P("Exemplo resolvido: 12 + 2,306 = **14,31 cm**; o intervalo é [9,69; 14,31] cm.", "Worked example: 12 + 2.306 = **14.31 cm**; the interval is [9.69; 14.31] cm.")],
            "concluir": P("Com 1,96, o intervalo seria [10,04; 13,96]: estreito demais para tão poucos ninhos.", "With 1.96, the interval would be [10.04; 13.96]: too narrow for so few nests."),
            "regra": P("IC com t: média ± t(n − 1) × s ÷ √n. Confira as condições: independência e sem assimetria forte com n pequeno.", "t interval: mean ± t(n − 1) × s ÷ √n. Check the conditions: independence and no strong skew with small n."),
        },
    ],
    "transferencia": {
        "quem": "atlas",
        "pergunta": [P("O conselho listou problemas de outros estudos. Cada um é **viés** (erro sistemático) ou **imprecisão** (erro aleatório que cai com n)?", "The council listed problems from other studies. Is each one **bias** (systematic error) or **imprecision** (random error that falls with n)?")],
        "bancada": {"tipo": "classificar", "titulo": P("Viés ou imprecisão?", "Bias or imprecision?"),
                    "categorias": [{"id": "vi", "texto": P("Viés", "Bias")}, {"id": "im", "texto": P("Imprecisão", "Imprecision")}],
                    "itens": [
                        {"texto": P("A balança marca sempre **2 g a mais**", "The scale always reads **2 g too high**"), "certa": "vi", "fb": P("Erra sempre para cima: sistemático.", "Always errs upwards: systematic.")},
                        {"texto": P("Só **5 ninhos sorteados** foram medidos", "Only **5 randomly picked nests** were measured"), "certa": "im", "fb": P("Sorteio honesto, mas pouco dado: a média varia muito.", "Fair draw, but little data: the mean varies a lot.")},
                        {"texto": P("Questionário respondido **só por quem voltou** à reserva", "Questionnaire answered **only by those who came back** to the reserve"), "certa": "vi", "fb": P("Quem volta tende a gostar mais: puxa sempre para o mesmo lado.", "Those who return tend to like it more: always pulls the same way.")},
                        {"texto": P("Contagem de aves em **3 manhãs sorteadas**", "Bird count on **3 randomly picked mornings**"), "certa": "im", "fb": P("Sorteadas, mas poucas: estimativa instável.", "Random but few: an unstable estimate.")},
                        {"texto": P("Medir só os ninhos **visíveis da trilha**", "Measuring only nests **visible from the trail**"), "certa": "vi", "fb": P("Ninhos escondidos podem ser diferentes: sistemático.", "Hidden nests may differ: systematic.")},
                        {"texto": P("Régua precisa, mas **só 4 aves** medidas", "Precise ruler, but **only 4 birds** measured"), "certa": "im", "fb": P("O instrumento é bom; o problema é a amostra pequena.", "The instrument is fine; the problem is the small sample.")},
                    ]},
        "resposta": {"tipo": "meta"},
        "pistas": [P("Pergunte: com mil vezes mais dados, o problema some?", "Ask: with a thousand times more data, would the problem go away?"),
                   P("Se some, é imprecisão. Se continua puxando para um lado, é viés.", "If it goes away, it's imprecision. If it keeps pulling one way, it's bias."),
                   P("Exemplo resolvido: balança, questionário de quem voltou e ninhos da trilha → viés; 5 ninhos, 3 manhãs e 4 aves → imprecisão.", "Worked example: scale, returners' questionnaire and trail nests → bias; 5 nests, 3 mornings and 4 birds → imprecision.")],
        "regra": P("Viés não diminui com n; imprecisão sim. O intervalo de confiança só mede a imprecisão.", "Bias doesn't shrink with n; imprecision does. The confidence interval only measures imprecision."),
    },
    "revisao": [{"quem": "bruma", "pergunta": P("Com 4 dados e σ desconhecido, qual multiplicador usar no IC de 95%?", "With 4 data points and unknown σ, which multiplier should the 95% CI use?"),
                 "resposta": {"tipo": "escolha", "opcoes": [
                     op("1,96, como sempre", "1.96, as always", False, "Com n tão pequeno e s estimado, 1,96 dá intervalos curtos demais.", "With such a small n and estimated s, 1.96 gives intervals that are too short."),
                     op("O t com 3 graus de liberdade (3,182)", "The t with 3 degrees of freedom (3.182)", True, "Isso: n − 1 = 3 graus de liberdade.", "Right: n − 1 = 3 degrees of freedom.")]}}],
    "diario": P("σ desconhecido: use s e o multiplicador t com n − 1 graus de liberdade (maior que 1,96 com n pequeno). Condições: independência e sem assimetria forte. Viés é sistemático e não cai com n; imprecisão é aleatória e cai. O IC só mede imprecisão.",
                "Unknown σ: use s and the t multiplier with n − 1 degrees of freedom (bigger than 1.96 with small n). Conditions: independence and no strong skew. Bias is systematic and doesn't fall with n; imprecision is random and does. The CI only measures imprecision."),
}

# ===================================================================================================
# MUNDO 10 · RESAMPLE
# ===================================================================================================
FILHOTES = [3.2, 4.5, 2.1, 6.8, 3.9, 5.0, 2.7, 4.1, 7.5, 3.3, 4.8, 2.9]  # massa de 12 filhotes de sabiá (g), dia 5
_s = st.stdev(FILHOTES)
EP_BOOT = _s * math.sqrt((len(FILHOTES) - 1) / len(FILHOTES)) / math.sqrt(len(FILHOTES))
ESPERAS = [1.2, 0.8, 3.5, 2.1, 0.4, 9.8, 1.6, 2.7, 0.9, 14.2, 1.1, 4.3, 0.6, 2.2, 6.5]  # minutos até a primeira ave, 15 pontos

boot = {
    "id": "o-bootstrap-dos-filhotes", "mundo": "10", "quem": "tilia",
    "titulo": P("O bootstrap dos filhotes", "The chicks' bootstrap"),
    "seo": {"slug": "bootstrap",
            "titulo": P("Bootstrap: reamostragem com reposição para medir incerteza (aula grátis)", "Bootstrap: resampling with replacement to measure uncertainty (free lesson)"),
            "descricao": P("Aprenda o bootstrap: sortear da própria amostra, com reposição, para imitar novas coletas, calcular erro padrão e intervalo percentil sem fórmula, inclusive para a mediana, e escolher a unidade certa de reamostragem.",
                           "Learn the bootstrap: drawing from your own sample, with replacement, to imitate new collections, compute the standard error and a percentile interval without formulas, even for the median, and choose the right resampling unit.")},
    "abertura": P("Tília pesou 12 filhotes de sabiá no quinto dia de vida. Ela quer um intervalo para a massa média, mas não existe uma segunda temporada para comparar, e a fórmula do erro padrão não serve para tudo (para a mediana, por exemplo). A saída é engenhosa: usar a própria amostra como se fosse a população.",
                  "Tília weighed 12 thrush chicks on their fifth day. She wants an interval for the average mass, but there's no second season to compare with, and the standard error formula doesn't work for everything (the median, for instance). The way out is clever: use the sample itself as if it were the population."),
    "licao": {
        "ideia": [P("O **bootstrap** imita “coletar de novo” sorteando da amostra **com reposição**, do mesmo tamanho. Cada reamostragem dá uma estatística um pouco diferente; o espalhamento delas estima o **erro padrão**, e os percentis 2,5% e 97,5% formam um **intervalo de 95%**.",
                    "The **bootstrap** imitates “collecting again” by drawing from the sample **with replacement**, at the same size. Each resample gives a slightly different statistic; their spread estimates the **standard error**, and the 2.5% and 97.5% percentiles form a **95% interval**."),
                  P("Funciona para quase qualquer estatística (média, mediana, correlação) sem fórmula, mas tem regras: a amostra precisa representar a população, e é preciso reamostrar a **unidade independente**. Se os dados vêm em grupos (ninhos com vários filhotes), sorteia-se o ninho inteiro.",
                    "It works for almost any statistic (mean, median, correlation) without a formula, but it has rules: the sample must represent the population, and you must resample the **independent unit**. If data come in clusters (nests with several chicks), you draw whole nests.")],
        "termos": [
            termo("Reamostragem com reposição", "Resampling with replacement", "Sortear da amostra devolvendo cada valor depois de sorteá-lo: um mesmo valor pode sair duas vezes e outro nenhuma.", "Drawing from the sample and putting each value back: the same value may come out twice and another not at all.",
                  "Tirar um papel do chapéu, anotar e devolver.", "Pulling a slip from a hat, noting it and putting it back.", "Sortear 12 massas entre as 12 dos filhotes.", "Drawing 12 masses from the chicks' 12."),
            termo("Bootstrap", "Bootstrap", "Repetir a reamostragem muitas vezes e usar a variação da estatística para medir a incerteza.", "Repeating the resampling many times and using the statistic's variation to measure uncertainty.",
                  "Como imaginar muitas turmas a partir de uma só.", "Like imagining many classes from just one.", "1000 médias reamostradas dos filhotes.", "1000 resampled means of the chicks."),
            termo("Intervalo percentil", "Percentile interval", "Os valores que deixam 2,5% das estatísticas reamostradas abaixo e 2,5% acima.", "The values leaving 2.5% of the resampled statistics below and 2.5% above.",
                  "Cortar as pontas de uma fila ordenada.", "Trimming both ends of a sorted line.", "As linhas ocre no histograma da bancada.", "The ochre lines on the bench histogram."),
            termo("Unidade de reamostragem", "Resampling unit", "O que se sorteia: deve ser a unidade independente dos dados.", "What gets drawn: it must be the data's independent unit.",
                  "Sortear turmas inteiras, se os alunos de uma turma se parecem.", "Drawing whole classes, if students in a class are alike.", "Ninhos inteiros, não filhotes soltos.", "Whole nests, not individual chicks."),
        ],
        "exemplo": {
            "contexto": P("Amostra: 2, 5, 8. Média 5.", "Sample: 2, 5, 8. Mean 5."),
            "passos": [P("Reamostragem 1: 5, 5, 8 → média 6.", "Resample 1: 5, 5, 8 → mean 6."),
                       P("Reamostragem 2: 2, 2, 5 → média 3. Reamostragem 3: 8, 2, 5 → média 5.", "Resample 2: 2, 2, 5 → mean 3. Resample 3: 8, 2, 5 → mean 5."),
                       P("Depois de milhares, ordene as médias: as que ficam nos 2,5% de cada ponta marcam o intervalo de 95%.", "After thousands, sort the means: those at the 2.5% of each end mark the 95% interval.")],
            "conclusao": P("A amostra faz o papel da população; a variação entre reamostragens imita a variação entre coletas.", "The sample plays the population; the variation between resamples imitates the variation between collections."),
        },
        "confira": {
            "pergunta": P("Por que o bootstrap sorteia **com reposição**?", "Why does the bootstrap draw **with replacement**?"),
            "opcoes": [op("Para cada reamostragem ser diferente; sem reposição, sairia sempre a mesma amostra embaralhada", "So each resample differs; without replacement, you'd always get the same sample shuffled", True, "Isso: sem reposição, as 12 massas voltariam todas e a média seria sempre igual.", "Right: without replacement, all 12 masses would come back and the mean would always be the same."),
                       op("Para aumentar o tamanho da amostra: com reposição, cada ave passa a contar como várias aves novas", "To increase the sample size: with replacement, each bird counts as several brand-new birds in the data", False, "Cada reamostragem tem o mesmo tamanho da original. Bootstrap não cria informação nova.", "Each resample is the same size as the original. The bootstrap doesn't create new information.")],
        },
    },
    "etapas": [
        {
            "quem": "tilia",
            "pergunta": [P("Faça **1000 reamostragens** da massa dos 12 filhotes e olhe o histograma das médias.", "Run **1000 resamples** of the 12 chicks' mass and look at the histogram of means.")],
            "previsao": {"pergunta": P("As médias reamostradas vão ficar em volta de…", "The resampled means will cluster around…"),
                         "opcoes": [P("a média da amostra original", "the original sample's mean"), P("zero", "zero"), P("o maior valor da amostra", "the sample's largest value")], "certa": 0,
                         "explica": P("Cada reamostragem vem da mesma amostra, então as médias giram em volta da média original (4,23 g).", "Every resample comes from the same sample, so the means revolve around the original mean (4.23 g).")},
            "bancada": {"tipo": "reamostrar", "modo": "bootstrap", "dados": FILHOTES, "semente": 101, "xr": [2.5, 6], "eixoX": P("média reamostrada (g)", "resampled mean (g)"), "unidade": P("g", "g"), "meta": {"n": 1000}},
            "esperarMeta": True,
            "resposta": {"tipo": "escolha", "pergunta": P("O que o histograma das médias reamostradas representa?", "What does the histogram of resampled means represent?"), "opcoes": [
                op("A massa de cada filhote", "Each chick's mass", False, "As massas individuais vão de 2,1 a 7,5 g; o histograma é de médias, bem mais estreito.", "Individual masses range from 2.1 to 7.5 g; the histogram is of means, much narrower."),
                op("Quanto a média variaria se a coleta fosse repetida", "How much the mean would vary if the collection were repeated", True, "Isso: é uma estimativa da distribuição amostral da média, feita só com os dados que temos.", "Right: it estimates the sampling distribution of the mean, using only the data we have."),
                op("A população verdadeira de filhotes, com a massa de cada um", "The true population of chicks, with the mass of each one", False, "O bootstrap não conhece a população; ele só imita novas coletas a partir da amostra.", "The bootstrap doesn't know the population; it only imitates new collections from the sample.")]},
            "pistas": [P("Clique em “+ 1000”.", "Click “+ 1000”."), P("Compare a largura do histograma com a lista de massas originais.", "Compare the histogram's width with the list of original masses."),
                       P("Exemplo resolvido: as médias ficam entre uns 3,4 e 5,2 g, em volta de 4,23 g: é a variação esperada da média, não dos filhotes.", "Worked example: the means sit between about 3.4 and 5.2 g, around 4.23 g: that's the mean's expected variation, not the chicks'.")],
            "regra": P("Bootstrap: reamostre com reposição, do mesmo tamanho; a variação das estatísticas imita a variação entre coletas.", "Bootstrap: resample with replacement, at the same size; the statistics' variation imitates variation between collections."),
        },
        {
            "quem": "tilia",
            "pergunta": [P("Pelo painel da bancada, qual é o **erro padrão bootstrap** da massa média? (O desvio padrão das 1000 médias reamostradas.)", "From the bench panel, what is the **bootstrap standard error** of the mean mass? (The standard deviation of the 1000 resampled means.)")],
            "bancada": {"tipo": "reamostrar", "modo": "bootstrap", "dados": FILHOTES, "semente": 102, "xr": [2.5, 6], "eixoX": P("média reamostrada (g)", "resampled mean (g)"), "unidade": P("g", "g")},
            "resposta": {"tipo": "numero", "valor": round(EP_BOOT, 2), "tol": 0.06, "casas": 2, "unidade": P("g", "g"),
                         "erros": [{"valor": round(_s, 2), "fb": P("Esse é o desvio padrão das massas. O erro padrão é o desvio das **médias** reamostradas, bem menor.", "That's the masses' standard deviation. The standard error is the deviation of the resampled **means**, much smaller.")}]},
            "pistas": [P("Rode pelo menos 1000 reamostragens nesta bancada.", "Run at least 1000 resamples on this bench."), P("Leia “Erro padrão (bootstrap)” no painel.", "Read “Standard error (bootstrap)” in the panel."),
                       P(f"Exemplo resolvido: fica perto de **{EP_BOOT:.2f} g**".replace(".", ",") + ", parecido com s ÷ √n = " + f"{_s / math.sqrt(12):.2f}".replace(".", ",") + " g: o bootstrap concorda com a fórmula quando ela existe.",
                         f"Worked example: it's about **{EP_BOOT:.2f} g**, close to s ÷ √n = {_s / math.sqrt(12):.2f} g: the bootstrap agrees with the formula when one exists.")],
            "regra": P("Erro padrão bootstrap = desvio padrão das estatísticas reamostradas.", "Bootstrap standard error = standard deviation of the resampled statistics."),
        },
        {
            "quem": "finch",
            "pergunta": [P("Nova coleta: **4 ninhos**, com **3 filhotes pesados em cada um**. Filhotes do mesmo ninho comem a mesma comida e se parecem. Na hora do bootstrap, o que sortear?",
                           "New collection: **4 nests**, with **3 chicks weighed in each**. Chicks from the same nest eat the same food and are alike. When bootstrapping, what should be drawn?")],
            "resposta": {"tipo": "escolha", "opcoes": [
                op("Os 12 filhotes soltos, como antes", "The 12 chicks individually, as before", False, "Assim o bootstrap finge 12 informações independentes, quando na verdade são 4 ninhos. O intervalo sai estreito demais.", "That makes the bootstrap pretend there are 12 independent pieces of information when really there are 4 nests. The interval comes out too narrow."),
                op("Os ninhos inteiros (com seus 3 filhotes juntos)", "Whole nests (with their 3 chicks together)", True, "Isso: a unidade independente é o ninho. Sorteia-se o ninho e levam-se os filhotes dele.", "Right: the independent unit is the nest. You draw the nest and take its chicks along."),
                op("Só um filhote de cada ninho, e descarta os outros", "Just one chick per nest, discarding the rest", False, "Funcionaria, mas joga informação fora. Sortear ninhos inteiros usa tudo e respeita a dependência.", "It would work, but throws information away. Drawing whole nests uses everything and respects the dependence.")]},
            "pistas": [P("Pergunte: o que é independente de quê aqui?", "Ask: what is independent of what here?"), P("Filhotes do mesmo ninho não são independentes entre si.", "Chicks in the same nest aren't independent of each other."),
                       P("Exemplo resolvido: sortear 4 ninhos com reposição (um ninho pode sair duas vezes) e usar os 3 filhotes de cada.", "Worked example: draw 4 nests with replacement (a nest may come out twice) and use each one's 3 chicks.")],
            "regra": P("Reamostre a unidade independente: ninhos, turmas, parcelas. Reamostrar o que é dependente subestima a incerteza.", "Resample the independent unit: nests, classes, plots. Resampling dependent items underestimates uncertainty."),
        },
    ],
    "transferencia": {
        "quem": "atlas",
        "pergunta": [P("Tempo até a primeira ave em 15 pontos (muito torto, com dois pontos demorados). O conselho quer um intervalo para a **mediana**, que não tem fórmula simples. Faça 1000 reamostragens da mediana.",
                       "Time to the first bird at 15 points (very lopsided, with two slow points). The council wants an interval for the **median**, which has no simple formula. Run 1000 resamples of the median.")],
        "bancada": {"tipo": "reamostrar", "modo": "bootstrap", "stat": "mediana", "dados": ESPERAS, "semente": 103, "xr": [0, 6], "faixas": 30, "eixoX": P("mediana reamostrada (min)", "resampled median (min)"), "unidade": P("min", "min"), "meta": {"n": 1000}},
        "esperarMeta": True,
        "resposta": {"tipo": "escolha", "pergunta": P("Qual é a vantagem do bootstrap aqui?", "What's the bootstrap's advantage here?"), "opcoes": [
            op("Dá um intervalo para a mediana sem precisar de fórmula", "It gives an interval for the median with no formula needed", True, "Isso: a mesma receita serve para qualquer estatística.", "Right: the same recipe works for any statistic."),
            op("Transforma os tempos em dados normais, como manda a fórmula", "It turns the times into normal data, as the formula requires", False, "O bootstrap não muda os dados; só sorteia deles.", "The bootstrap doesn't change the data; it only draws from them."),
            op("Cria novos pontos de observação", "It creates new observation points", False, "Nenhum ponto novo: só os 15 originais, sorteados com reposição.", "No new points: only the original 15, drawn with replacement.")]},
        "pistas": [P("Clique em “+ 1000” e veja o intervalo percentil no painel.", "Click “+ 1000” and see the percentile interval in the panel."), P("Existe fórmula simples de erro padrão para a mediana?", "Is there a simple standard error formula for the median?"),
                   P("Exemplo resolvido: o intervalo percentil da mediana sai direto das 1000 medianas reamostradas, sem fórmula.", "Worked example: the median's percentile interval comes straight from the 1000 resampled medians, no formula.")],
        "regra": P("O bootstrap serve para estatísticas sem fórmula de erro padrão (mediana, razões, correlações).", "The bootstrap works for statistics with no standard error formula (median, ratios, correlations)."),
    },
    "revisao": [{"quem": "tilia", "pergunta": P("Dados de 30 alunos, de 6 turmas (5 por turma). No bootstrap, o que se sorteia?", "Data from 30 students, from 6 classes (5 per class). In the bootstrap, what gets drawn?"),
                 "resposta": {"tipo": "escolha", "opcoes": [
                     op("Os 30 alunos soltos", "The 30 students individually", False, "Alunos da mesma turma se parecem; sorteá-los soltos finge mais independência do que existe.", "Students in the same class are alike; drawing them individually pretends more independence than exists."),
                     op("As 6 turmas inteiras", "The 6 whole classes", True, "Isso: a turma é a unidade independente.", "Right: the class is the independent unit.")]}}],
    "diario": P("Bootstrap: reamostre com reposição, do mesmo tamanho, muitas vezes. Erro padrão = desvio das estatísticas reamostradas; IC percentil = cortes de 2,5% em cada ponta. Serve para qualquer estatística. Reamostre a unidade independente (ninho, turma), e lembre: não cria informação nova.",
                "Bootstrap: resample with replacement, at the same size, many times. Standard error = deviation of the resampled statistics; percentile CI = 2.5% cuts at each end. Works for any statistic. Resample the independent unit (nest, class), and remember: it creates no new information."),
}

# --------------------------------------------------------------------------------------------------
PERTO = [4.4, 5.4, 3.9, 5.1, 6.0, 4.2, 4.9, 5.5]   # cantos por minuto, pontos a menos de 100 m da estrada
LONGE = [5.9, 6.3, 4.9, 6.8, 5.4, 7.1, 5.0, 5.6]   # pontos a mais de 500 m
P_RUIDO = p_permutacao(PERTO, LONGE)
COMED_A = [12, 15, 9, 14, 11, 13, 10, 16]  # gramas de sementes consumidas por dia, comedouro de bambu
COMED_B = [11, 12, 13, 11, 14, 10, 12, 11]  # comedouro de garrafa
P_COMED = p_permutacao(COMED_A, COMED_B)

ruido = {
    "id": "o-ruido-da-estrada", "mundo": "10", "quem": "bruma",
    "titulo": P("O ruído da estrada", "The road noise"),
    "seo": {"slug": "teste-de-permutacao",
            "titulo": P("Teste de permutação: valor-p embaralhando rótulos (aula grátis)", "Permutation test: p-value by shuffling labels (free lesson)"),
            "descricao": P("Entenda o teste de permutação: se o grupo não importa, os rótulos são trocáveis; embaralhe muitas vezes, compare com a diferença observada e obtenha o valor-p. Inclui intercambiabilidade e o cuidado com dados pareados.",
                           "Understand the permutation test: if the group doesn't matter, the labels are interchangeable; shuffle many times, compare with the observed difference and get the p-value. Includes exchangeability and care with paired data.")},
    "abertura": P("A estrada nova passa a 100 metros da borda da reserva. Bruma gravou cantos de pássaros em 8 pontos perto da estrada e 8 pontos longe. Perto, a média foi quase um canto por minuto a menos. Mas 8 contra 8 é pouco: e se essa diferença for só sorte de quais pontos caíram em cada grupo?",
                  "The new road runs 100 metres from the reserve's edge. Bruma recorded birdsong at 8 points near the road and 8 far away. Near the road, the average was almost one song per minute lower. But 8 against 8 is little: what if the difference is just luck in which points landed in each group?"),
    "licao": {
        "ideia": [P("Comece supondo que **não há efeito**: a estrada não muda nada. Se isso fosse verdade, os rótulos “perto” e “longe” seriam só etiquetas, e qualquer outra divisão dos 16 valores seria igualmente possível (os rótulos são **intercambiáveis**).",
                    "Start by assuming **there's no effect**: the road changes nothing. If that were true, the labels “near” and “far” would be mere tags, and any other split of the 16 values would be just as possible (the labels are **exchangeable**)."),
                  P("O **teste de permutação** embaralha os rótulos muitas vezes e calcula a diferença a cada vez. A fração de embaralhamentos com diferença **tão ou mais extrema** que a observada é o **valor-p**. Se é pequena, a diferença real seria rara “por sorte”: evidência contra o “nenhum efeito”.",
                    "The **permutation test** shuffles the labels many times and computes the difference each time. The share of shuffles with a difference **as or more extreme** than the observed one is the **p-value**. If it's small, the real difference would be rare “by luck”: evidence against “no effect”.")],
        "termos": [
            termo("Teste de permutação", "Permutation test", "Comparar a diferença observada com as diferenças que surgem embaralhando os rótulos dos grupos.", "Comparing the observed difference with the differences that arise from shuffling the group labels.",
                  "Sortear de novo quem é “time A” e quem é “time B” para ver se a vitória foi sorte.", "Redrawing who's “team A” and who's “team B” to see whether the win was luck.", "Embaralhar “perto” e “longe” entre os 16 pontos.", "Shuffling “near” and “far” among the 16 points."),
            termo("Valor-p", "P-value", "Supondo nenhum efeito, a chance de ver uma diferença tão ou mais extrema que a observada.", "Assuming no effect, the chance of seeing a difference as or more extreme than the observed one.",
                  "Se a moeda fosse honesta, quão raro seria tirar 9 caras em 10?", "If the coin were fair, how rare would 9 heads in 10 be?", "3% dos embaralhamentos tão extremos quanto o real.", "3% of shuffles as extreme as the real one."),
            termo("Intercambiabilidade", "Exchangeability", "Sob “nenhum efeito”, trocar os rótulos entre as unidades não muda nada. É a condição do teste de permutação.", "Under “no effect”, swapping labels between units changes nothing. It's the permutation test's condition.",
                  "Cartas iguais de baralho: tanto faz em que mão caem.", "Identical playing cards: it doesn't matter which hand they land in.", "Pontos de escuta comparáveis, exceto pela distância.", "Listening points comparable except for distance."),
        ],
        "exemplo": {
            "contexto": P("Grupo A: 3, 5. Grupo B: 1, 3. Diferença A − B = 4 − 2 = 2.", "Group A: 3, 5. Group B: 1, 3. Difference A − B = 4 − 2 = 2."),
            "passos": [P("Os 4 valores (1, 3, 3, 5) podem ser divididos em 2 + 2 de 6 jeitos.", "The 4 values (1, 3, 3, 5) can be split 2 + 2 in 6 ways."),
                       P("Diferenças possíveis: 2, 0, 2 (com sinais trocados: −2, 0, −2).", "Possible differences: 2, 0, 2 (with swapped signs: −2, 0, −2)."),
                       P("Tão ou mais extremas que |2|: 4 de 6. Valor-p = **0,67**: nada raro. Com tão poucos dados, não há evidência de diferença.", "As or more extreme than |2|: 4 of 6. P-value = **0.67**: not rare at all. With so little data, there's no evidence of a difference.")],
            "conclusao": P("O valor-p compara o que aconteceu com o que o acaso faria sozinho.", "The p-value compares what happened with what chance would do on its own."),
        },
        "confira": {
            "pergunta": P("No teste de permutação, o que se embaralha?", "In a permutation test, what gets shuffled?"),
            "opcoes": [op("Os rótulos dos grupos entre os valores observados", "The group labels among the observed values", True, "Isso: os valores ficam; quem muda é o rótulo.", "Right: the values stay; the labels move."),
                       op("Os valores são trocados por números novos inventados", "The values are swapped for newly invented numbers", False, "Nada é inventado: são sempre os mesmos 16 valores, redistribuídos.", "Nothing is invented: it's always the same 16 values, redistributed.")],
        },
    },
    "etapas": [
        {
            "quem": "bruma",
            "pergunta": [P("Faça **1000 embaralhamentos** dos rótulos “perto” e “longe” e veja onde a diferença real cai no meio das diferenças do acaso.", "Run **1000 shuffles** of the “near” and “far” labels and see where the real difference falls among chance's differences.")],
            "previsao": {"pergunta": P("Se a estrada não fizesse diferença, as diferenças embaralhadas ficariam em volta de…", "If the road made no difference, the shuffled differences would centre on…"),
                         "opcoes": [P("zero", "zero"), P("−0,95, a diferença observada", "−0.95, the observed difference"), P("5, a média geral", "5, the overall mean")], "certa": 0,
                         "explica": P("Embaralhando ao acaso, ora um grupo fica maior, ora o outro: o centro é zero. A pergunta é se −0,95 fica longe desse centro.", "Shuffling at random, sometimes one group comes out bigger, sometimes the other: the centre is zero. The question is whether −0.95 lies far from it.")},
            "bancada": {"tipo": "reamostrar", "modo": "permutacao", "grupos": [{"rotulo": P("perto", "near"), "valores": PERTO}, {"rotulo": P("longe", "far"), "valores": LONGE}],
                        "semente": 104, "xr": [-1.6, 1.6], "faixas": 32, "eixoX": P("diferença de médias (perto − longe)", "difference in means (near − far)"), "unidade": P("cantos/min", "songs/min"), "meta": {"n": 1000}},
            "esperarMeta": True,
            "resposta": {"tipo": "escolha", "pergunta": P("O que é a proporção mostrada no painel?", "What is the proportion shown in the panel?"), "opcoes": [
                op("A chance de a estrada não ter efeito nenhum sobre o canto das aves, calculada com todos os embaralhamentos", "The chance that the road has no effect at all on the birds' song, worked out from all the shuffles made", False, "Esse é o mito mais comum. O valor-p **supõe** nenhum efeito; não mede a chance de ele ser verdade.", "That's the most common myth. The p-value **assumes** no effect; it doesn't measure the chance of that being true."),
                op("Supondo nenhum efeito, a fração de embaralhamentos com diferença tão ou mais extrema que a observada", "Assuming no effect, the share of shuffles with a difference as or more extreme than the observed one", True, "Isso: é o valor-p do teste de permutação.", "Right: that's the permutation test's p-value."),
                op("O tamanho do efeito da estrada", "The size of the road's effect", False, "O tamanho do efeito é a diferença (−0,95 canto/min). O valor-p diz quão rara ela seria por acaso.", "The effect size is the difference (−0.95 songs/min). The p-value says how rare it would be by chance.")]},
            "pistas": [P("Clique em “+ 1000” e olhe as barras ocre.", "Click “+ 1000” and look at the ochre bars."), P("Barras ocre = embaralhamentos tão ou mais extremos que −0,95 (para os dois lados).", "Ochre bars = shuffles as or more extreme than −0.95 (in both directions)."),
                       P("Exemplo resolvido: só uns 3% das divisões ao acaso dão uma diferença assim; é o valor-p.", "Worked example: only about 3% of random splits give a difference like that; that's the p-value.")],
            "regra": P("Valor-p = supondo nenhum efeito, a chance de algo tão ou mais extremo que o observado. Não é a chance de H0 ser verdadeira.", "P-value = assuming no effect, the chance of something as or more extreme than observed. It's not the chance that H0 is true."),
        },
        {
            "quem": "bruma",
            "pergunta": [P("Contando **todas** as divisões possíveis dos 16 pontos (são 12.870), qual é o valor-p exato? Use a sua simulação como estimativa.", "Counting **all** possible splits of the 16 points (there are 12,870), what's the exact p-value? Use your simulation as an estimate.")],
            "resposta": {"tipo": "numero", "valor": round(P_RUIDO, 3), "tol": 0.015, "casas": 3,
                         "erros": [{"valor": 0.95, "fb": P("0,95 é a diferença de médias, não o valor-p.", "0.95 is the difference in means, not the p-value.")},
                                   {"valor": 0.97, "fb": P("0,97 seria a fração **menos** extrema. O valor-p conta as tão ou mais extremas.", "0.97 would be the share that's **less** extreme. The p-value counts those as or more extreme.")}]},
            "pistas": [P("O painel da etapa anterior mostrava essa proporção.", "The previous step's panel showed this proportion."), P("Com 1000 embaralhamentos, a estimativa fica a um ou dois centésimos do valor exato.", "With 1000 shuffles, the estimate lands within a hundredth or two of the exact value."),
                       P(f"Exemplo resolvido: o valor exato é **{P_RUIDO:.3f}**".replace(".", ",") + " (390 das 12.870 divisões são tão ou mais extremas).", f"Worked example: the exact value is **{P_RUIDO:.3f}** (390 of the 12,870 splits are as or more extreme).")],
            "concluir": P("Uns 3%: se a estrada não fizesse nada, uma diferença dessas seria rara. Isso é evidência de diferença, não prova de causa: os pontos perto da estrada podem diferir em outras coisas (como a mata mais rala).",
                          "About 3%: if the road did nothing, a difference like this would be rare. That's evidence of a difference, not proof of cause: points near the road may differ in other ways (like thinner forest)."),
            "regra": P("Valor-p pequeno = resultado raro sob “nenhum efeito”. Causa exige desenho (sorteio), não só valor-p.", "Small p-value = result rare under “no effect”. Cause requires design (randomisation), not just a p-value."),
        },
        {
            "quem": "finch",
            "pergunta": [P("Bruma quer repetir o estudo com as **mesmas 8 aves**, gravando cada uma antes e depois da instalação de uma barreira de som. Como embaralhar nesse caso?",
                           "Bruma wants to repeat the study with the **same 8 birds**, recording each one before and after a sound barrier is installed. How should the shuffling work in that case?")],
            "resposta": {"tipo": "escolha", "opcoes": [
                op("Embaralhar os 16 valores livremente, como antes", "Shuffle all 16 values freely, as before", False, "Assim um valor de uma ave poderia ir parar no par de outra. As medidas da mesma ave não são intercambiáveis com as de outras.", "That way one bird's value could end up paired with another's. Measurements from the same bird aren't exchangeable with others'."),
                op("Só trocar “antes” e “depois” dentro de cada ave", "Only swap “before” and “after” within each bird", True, "Isso: sob nenhum efeito, só a ordem dentro do par é trocável. Equivale a trocar o sinal de cada diferença.", "Right: under no effect, only the order within the pair is exchangeable. That's equivalent to flipping each difference's sign."),
                op("Não dá para testar dados pareados", "Paired data can't be tested", False, "Dá, e com mais poder: o par remove a diferença entre aves. Volta no mundo 12.", "It can, and with more power: pairing removes the difference between birds. It comes back in world 12.")]},
            "pistas": [P("O que é trocável se a barreira não fizer nada?", "What's exchangeable if the barrier does nothing?"), P("Cada ave tem o seu próprio nível de canto.", "Each bird has its own singing level."),
                       P("Exemplo resolvido: dentro de cada ave, “antes” e “depois” podem trocar; entre aves, não.", "Worked example: within each bird, “before” and “after” may swap; between birds, they can't.")],
            "regra": P("Embaralhe só o que seria trocável sem efeito. Em dados pareados, troque dentro do par.", "Shuffle only what would be exchangeable with no effect. In paired data, swap within the pair."),
        },
    ],
    "transferencia": {
        "quem": "atlas",
        "pergunta": [P("Dois modelos de comedouro, 8 dias cada: o de bambu teve média um pouco maior de sementes consumidas. Faça 1000 embaralhamentos e decida o que dizer ao conselho.", "Two feeder models, 8 days each: the bamboo one had a slightly higher average of seeds eaten. Run 1000 shuffles and decide what to tell the council.")],
        "bancada": {"tipo": "reamostrar", "modo": "permutacao", "grupos": [{"rotulo": P("bambu", "bamboo"), "valores": COMED_A}, {"rotulo": P("garrafa", "bottle"), "valores": COMED_B}],
                    "semente": 105, "xr": [-3, 3], "faixas": 30, "eixoX": P("diferença de médias (bambu − garrafa)", "difference in means (bamboo − bottle)"), "unidade": P("g", "g"), "meta": {"n": 1000}},
        "esperarMeta": True,
        "resposta": {"tipo": "escolha", "pergunta": P(f"O valor-p ficou perto de {P_COMED:.2f}".replace(".", ",") + ". O que dizer?", f"The p-value came out near {P_COMED:.2f}. What should be said?"), "opcoes": [
            op("Os comedouros são iguais: um valor-p alto prova que não existe diferença nenhuma entre os dois modelos", "The feeders are the same: a high p-value proves that there is no difference at all between the two models", False, "Valor-p grande não prova igualdade: só diz que estes dados não mostram diferença clara.", "A large p-value doesn't prove equality: it only says these data show no clear difference."),
            op("Não há evidência de diferença com estes dados; pode haver uma diferença pequena que 8 dias não detectam", "There's no evidence of a difference with these data; there may be a small difference 8 days can't detect", True, "Isso: ausência de evidência não é evidência de ausência.", "Right: absence of evidence isn't evidence of absence."),
            op("O bambu é melhor, porque a média foi maior", "Bamboo is better, because its mean was higher", False, "Uma diferença assim aparece por acaso com muita frequência (barras ocre).", "A difference like this shows up by chance very often (ochre bars).")]},
        "pistas": [P("Rode “+ 1000” e veja quantas barras ficaram ocre.", "Run “+ 1000” and see how many bars turned ochre."), P("Valor-p grande: o observado é comum sob “nenhum efeito”.", "Large p-value: what was observed is common under “no effect”."),
                   P("Exemplo resolvido: mais de 40% dos embaralhamentos são tão extremos. Conclusão: sem evidência de diferença, o que não prova que são iguais.", "Worked example: over 40% of shuffles are as extreme. Conclusion: no evidence of a difference, which doesn't prove they're equal.")],
        "regra": P("Valor-p grande = sem evidência de diferença. Não é prova de que os grupos são iguais.", "Large p-value = no evidence of a difference. It's not proof the groups are equal."),
    },
    "revisao": [{"quem": "bruma", "pergunta": P("Um estudo deu p = 0,02. Qual leitura está certa?", "A study gave p = 0.02. Which reading is right?"),
                 "resposta": {"tipo": "escolha", "opcoes": [
                     op("Há 2% de chance de não haver efeito e, portanto, 98% de chance de o efeito ser real", "There's a 2% chance there's no effect and, therefore, a 98% chance that the effect is real", False, "O valor-p supõe nenhum efeito; não mede a chance disso.", "The p-value assumes no effect; it doesn't measure the chance of that."),
                     op("Se não houvesse efeito, resultados tão extremos apareceriam em cerca de 2% dos estudos", "If there were no effect, results this extreme would appear in about 2% of studies", True, "Isso.", "Right.")]}}],
    "diario": P("Teste de permutação: sob “nenhum efeito”, os rótulos são trocáveis; embaralhe muitas vezes e conte as diferenças tão ou mais extremas → valor-p. Valor-p não é P(H0). Pequeno = raro por acaso; grande = sem evidência (não prova igualdade). Pares: troque só dentro do par.",
                "Permutation test: under “no effect”, the labels are exchangeable; shuffle many times and count differences as or more extreme → p-value. The p-value isn't P(H0). Small = rare by chance; large = no evidence (doesn't prove equality). Pairs: swap only within the pair."),
}

# ===================================================================================================
# MUNDO 11 · HYPOTHESES
# ===================================================================================================
valorp = {
    "id": "o-valor-p-sem-mito", "mundo": "11", "quem": "atlas",
    "titulo": P("O valor-p sem mito", "The p-value without myths"),
    "seo": {"slug": "valor-p-e-teste-de-hipotese",
            "titulo": P("Valor-p e teste de hipótese: H0, significância, erros tipo I e II (aula grátis)", "P-value and hypothesis testing: H0, significance, type I and II errors (free lesson)"),
            "descricao": P("Entenda hipótese nula e alternativa, o que o valor-p é e o que não é, por que 5% dos testes sem efeito dão “significativo”, a diferença entre significância estatística e relevância prática e os erros tipo I e tipo II.",
                           "Understand null and alternative hypotheses, what the p-value is and isn't, why 5% of tests with no effect come out “significant”, the difference between statistical significance and practical relevance and type I and type II errors.")},
    "abertura": P("Atlas recebe todo mês relatórios com a frase “o resultado foi significativo (p < 0,05)”. Alguns propõem gastar o orçamento inteiro por causa disso. Antes de votar, ele quer que a equipe entenda o que esse número promete, e principalmente o que ele não promete.",
                  "Every month Atlas receives reports with the line “the result was significant (p < 0.05)”. Some propose spending the whole budget because of it. Before voting, he wants the team to understand what that number promises, and above all what it doesn't."),
    "licao": {
        "ideia": [P("Um teste começa com duas hipóteses: **H0** (nula: nenhum efeito, nenhuma diferença) e **H1** (alternativa: existe efeito). Antes de olhar os dados, escolhe-se o **nível de significância α** (em geral 0,05). Se o valor-p fica abaixo de α, diz-se que o resultado é **significativo** e rejeita-se H0.",
                    "A test starts with two hypotheses: **H0** (null: no effect, no difference) and **H1** (alternative: there is an effect). Before looking at the data, you choose the **significance level α** (usually 0.05). If the p-value falls below α, the result is called **significant** and H0 is rejected."),
                  P("Dois erros são possíveis: **tipo I** (rejeitar H0 quando ela é verdadeira, um alarme falso, com chance α) e **tipo II** (não rejeitar H0 quando há efeito, um efeito perdido). E “significativo” não quer dizer “grande” nem “importante”: para isso, olhe o **tamanho do efeito** e o intervalo de confiança.",
                    "Two errors are possible: **type I** (rejecting H0 when it's true, a false alarm, with chance α) and **type II** (not rejecting H0 when there is an effect, a missed effect). And “significant” doesn't mean “large” or “important”: for that, look at the **effect size** and the confidence interval.")],
        "termos": [
            termo("H0 e H1", "H0 and H1", "H0: nenhum efeito (a hipótese que o teste tenta derrubar). H1: existe efeito.", "H0: no effect (the hypothesis the test tries to knock down). H1: there is an effect.",
                  "H0: o remédio não muda nada. H1: muda.", "H0: the drug changes nothing. H1: it does.", "H0: o adubo não muda o crescimento.", "H0: the fertiliser doesn't change growth."),
            termo("Nível de significância (α)", "Significance level (α)", "O limite para o valor-p, decidido antes; também é a chance de erro tipo I.", "The threshold for the p-value, set in advance; it's also the chance of a type I error.",
                  "Combinar antes do jogo a regra do pênalti.", "Agreeing the penalty rule before the match.", "α = 0,05.", "α = 0.05."),
            termo("Erro tipo I e tipo II", "Type I and type II error", "**Tipo I**: alarme falso (rejeita H0 verdadeira). **Tipo II**: efeito perdido (não rejeita H0 falsa).", "**Type I**: false alarm (rejects a true H0). **Type II**: missed effect (fails to reject a false H0).",
                  "Alarme de incêndio sem fogo (I); fogo sem alarme (II).", "Fire alarm with no fire (I); fire with no alarm (II).", "Achar efeito do adubo que não existe (I).", "Finding a fertiliser effect that doesn't exist (I)."),
            termo("Relevância prática", "Practical relevance", "Se o efeito é grande o bastante para importar na vida real. Decide-se pelo tamanho do efeito e pelo intervalo, não pelo valor-p.", "Whether the effect is big enough to matter in real life. Judged by the effect size and the interval, not the p-value.",
                  "Um remédio que baixa a febre 0,01 °C pode ser “significativo” e inútil.", "A drug that lowers fever by 0.01 °C can be “significant” and useless.", "Crescimento extra de 0,4 cm quando só 1 cm importa.", "Extra growth of 0.4 cm when only 1 cm matters."),
        ],
        "exemplo": {
            "contexto": P("Uma moeda deu 9 caras em 10 jogadas. H0: a moeda é honesta.", "A coin gave 9 heads in 10 tosses. H0: the coin is fair."),
            "passos": [P("Se H0 for verdadeira, 9 ou mais caras (ou 9 ou mais coroas) saem com chance ≈ 0,021.", "If H0 is true, 9 or more heads (or 9 or more tails) happen with chance ≈ 0.021."),
                       P("Valor-p = 0,021 < 0,05: resultado significativo; rejeita-se H0.", "P-value = 0.021 < 0.05: significant result; H0 is rejected."),
                       P("Não quer dizer “2,1% de chance de a moeda ser honesta”. Quer dizer: uma moeda honesta raramente faria isso.", "It doesn't mean “2.1% chance the coin is fair”. It means: a fair coin would rarely do this.")],
            "conclusao": P("O valor-p olha os dados supondo H0; não olha H0 supondo os dados.", "The p-value looks at the data assuming H0; it doesn't look at H0 assuming the data."),
        },
        "confira": {
            "pergunta": P("Com α = 0,05, se você fizer 100 testes em que **não existe efeito nenhum**, quantos devem dar “significativo”?", "With α = 0.05, if you run 100 tests where **there's no effect at all**, how many should come out “significant”?"),
            "opcoes": [op("Nenhum", "None", False, "α é justamente a taxa de alarmes falsos: uns 5 em 100.", "α is precisely the false alarm rate: about 5 in 100."),
                       op("Uns 5", "About 5", True, "Isso: α = 0,05 é a chance de erro tipo I em cada teste.", "Right: α = 0.05 is the type I error chance in each test."),
                       op("Uns 50", "About 50", False, "Isso seria um teste que acerta no cara ou coroa. Com α = 0,05, são uns 5.", "That would be a coin-flip test. With α = 0.05, it's about 5.")],
        },
    },
    "etapas": [
        {
            "quem": "atlas",
            "pergunta": [P("A bancada simula estudos de adubo em que o efeito verdadeiro é **zero**: H0 é verdadeira em todos. Rode **1000 estudos** e veja quantos dão p < 0,05 mesmo assim.", "The bench simulates fertiliser studies where the true effect is **zero**: H0 is true in all of them. Run **1000 studies** and see how many give p < 0.05 anyway.")],
            "previsao": {"pergunta": P("Sem efeito nenhum, a fração de estudos “significativos” será…", "With no effect at all, the share of “significant” studies will be…"),
                         "opcoes": [P("zero", "zero"), P("perto de 5%", "about 5%"), P("perto de 50%", "about 50%")], "certa": 1,
                         "explica": P("Sob H0, o valor-p se espalha por igual entre 0 e 1: a faixa abaixo de 0,05 recebe 5% dos estudos. São os alarmes falsos.", "Under H0, the p-value spreads evenly between 0 and 1: the band below 0.05 gets 5% of studies. Those are the false alarms.")},
            "bancada": {"tipo": "poder", "efeito": {"min": 0, "max": 0, "passo": 0.1, "valor": 0}, "n": {"min": 20, "max": 20, "passo": 1, "valor": 20}, "semente": 111,
                        "meta": [{"stat": "estudos", "op": ">=", "valor": 1000}]},
            "esperarMeta": True,
            "resposta": {"tipo": "escolha", "pergunta": P("O que esses “significativos” são?", "What are these “significant” results?"), "opcoes": [
                op("Descobertas reais do adubo", "Real fertiliser discoveries", False, "O efeito verdadeiro é zero em todos os estudos. Nenhum desses é descoberta.", "The true effect is zero in every study. None of these is a discovery."),
                op("Erros tipo I: alarmes falsos, uns 5% como α promete", "Type I errors: false alarms, about 5% as α promises", True, "Isso: é por isso que um único “p < 0,05” isolado merece cautela.", "Right: that's why a single isolated “p < 0.05” deserves caution."),
                op("Erros de conta da simulação, que somem quando se arredonda menos", "Calculation errors in the simulation, which vanish with less rounding", False, "As contas estão certas: o acaso sozinho produz p pequenos de vez em quando.", "The calculations are right: chance alone produces small p-values now and then.")]},
            "pistas": [P("Clique em “+ 1000 estudos”.", "Click “+ 1000 studies”."), P("Olhe a barra ocre (p < 0,05) e o painel.", "Look at the ochre bar (p < 0.05) and the panel."),
                       P("Exemplo resolvido: uns 50 de 1000 estudos dão p < 0,05 sem efeito nenhum: a taxa de erro tipo I é α.", "Worked example: about 50 of 1000 studies give p < 0.05 with no effect at all: the type I error rate is α.")],
            "regra": P("Com α = 0,05, 1 em cada 20 testes sem efeito dá “significativo”: é o erro tipo I.", "With α = 0.05, 1 in every 20 tests with no effect comes out “significant”: that's the type I error."),
        },
        {
            "quem": "atlas",
            "pergunta": [P("Atlas juntou frases tiradas de relatórios. Quais estão **certas** e quais estão **erradas**?", "Atlas collected sentences from reports. Which are **right** and which are **wrong**?")],
            "bancada": {"tipo": "classificar", "titulo": P("O que o valor-p diz", "What the p-value says"),
                        "categorias": [{"id": "ce", "texto": P("Certa", "Right")}, {"id": "er", "texto": P("Errada", "Wrong")}],
                        "itens": [
                            {"texto": P("“p = 0,03: há 3% de chance de H0 ser verdadeira.”", "“p = 0.03: there's a 3% chance H0 is true.”"), "certa": "er", "fb": P("O valor-p supõe H0 verdadeira; não calcula a chance dela.", "The p-value assumes H0 is true; it doesn't calculate its chance.")},
                            {"texto": P("“p = 0,03: se H0 fosse verdadeira, resultados tão extremos sairiam em cerca de 3% dos estudos.”", "“p = 0.03: if H0 were true, results this extreme would come up in about 3% of studies.”"), "certa": "ce", "fb": P("Essa é a definição.", "That's the definition.")},
                            {"texto": P("“p muito pequeno prova que o efeito é grande.”", "“A very small p proves the effect is large.”"), "certa": "er", "fb": P("Com n enorme, efeitos minúsculos dão p minúsculo. Tamanho se mede com o efeito e o intervalo.", "With a huge n, tiny effects give tiny p-values. Size is measured with the effect and the interval.")},
                            {"texto": P("“p = 0,40 prova que não há efeito.”", "“p = 0.40 proves there's no effect.”"), "certa": "er", "fb": P("Só diz que estes dados não mostram evidência. O estudo pode ter tido pouco poder.", "It only says these data show no evidence. The study may have had little power.")},
                            {"texto": P("“α deve ser escolhido antes de olhar os dados.”", "“α should be chosen before looking at the data.”"), "certa": "ce", "fb": P("Escolher depois permite ajustar a regra ao resultado.", "Choosing afterwards lets the rule be bent to fit the result.")},
                        ]},
            "resposta": {"tipo": "meta"},
            "pistas": [P("O valor-p é calculado supondo H0. Pode ele medir a chance de H0?", "The p-value is computed assuming H0. Can it measure H0's chance?"), P("Valor-p e tamanho de efeito são coisas diferentes.", "P-value and effect size are different things."),
                       P("Exemplo resolvido: certas = a definição (“se H0 fosse verdadeira…”) e α escolhido antes; o resto está errado.", "Worked example: right = the definition (“if H0 were true…”) and α chosen in advance; the rest is wrong.")],
            "regra": P("Valor-p: chance de dados tão extremos SE H0 for verdadeira. Não é P(H0), não mede tamanho, não prova ausência.", "P-value: chance of data this extreme IF H0 is true. It isn't P(H0), doesn't measure size, doesn't prove absence."),
        },
        {
            "quem": "finch",
            "pergunta": [P("Relatório do adubo novo: as mudas cresceram **0,4 cm a mais**, **p = 0,03**, intervalo de 95% **[0,04; 0,76] cm**. Os viveiristas dizem que só vale a pena mudar de adubo se o ganho for de **pelo menos 1 cm**.",
                           "New fertiliser report: seedlings grew **0.4 cm more**, **p = 0.03**, 95% interval **[0.04; 0.76] cm**. The nursery staff say switching fertiliser is only worth it if the gain is **at least 1 cm**.")],
            "resposta": {"tipo": "escolha", "opcoes": [
                op("Trocar de adubo: o resultado é significativo, e isso já quer dizer que a diferença é grande e vale a pena", "Switch fertiliser: the result is significant, and that already means the difference is large in practice", False, "Significativo diz que o efeito provavelmente não é zero; não diz que é grande o bastante.", "Significant says the effect probably isn't zero; it doesn't say it's big enough."),
                op("Há evidência de efeito, mas o intervalo inteiro fica abaixo de 1 cm: provavelmente não vale a pena trocar", "There's evidence of an effect, but the whole interval sits below 1 cm: switching probably isn't worth it", True, "Isso: estatisticamente significativo, praticamente irrelevante. O intervalo responde as duas perguntas.", "Right: statistically significant, practically irrelevant. The interval answers both questions."),
                op("O adubo não funciona, porque 0,4 é pouco", "The fertiliser doesn't work, because 0.4 is small", False, "Funciona um pouco: o intervalo não inclui zero. Só não chega ao ganho que importa.", "It works a little: the interval doesn't include zero. It just doesn't reach the gain that matters.")]},
            "pistas": [P("O intervalo inclui zero? Então há evidência de efeito ou não?", "Does the interval include zero? So is there evidence of an effect or not?"), P("O intervalo chega a 1 cm?", "Does the interval reach 1 cm?"),
                       P("Exemplo resolvido: [0,04; 0,76] exclui 0 (há efeito) e fica todo abaixo de 1 (efeito pequeno demais). Significativo, mas sem relevância prática.", "Worked example: [0.04; 0.76] excludes 0 (there is an effect) and lies entirely below 1 (too small an effect). Significant, but not practically relevant.")],
            "regra": P("Significância estatística ≠ relevância prática. Compare o intervalo com o menor efeito que importa.", "Statistical significance ≠ practical relevance. Compare the interval with the smallest effect that matters."),
        },
    ],
    "transferencia": {
        "quem": "atlas",
        "pergunta": [P("Situações de outros projetos (a verdade só foi descoberta depois). Cada uma é **erro tipo I**, **erro tipo II** ou **decisão certa**?", "Situations from other projects (the truth was only found out later). Is each a **type I error**, a **type II error** or a **correct decision**?")],
        "bancada": {"tipo": "classificar", "titulo": P("Que tipo de decisão?", "What kind of decision?"),
                    "categorias": [{"id": "t1", "texto": P("Erro tipo I", "Type I error")}, {"id": "t2", "texto": P("Erro tipo II", "Type II error")}, {"id": "ok", "texto": P("Decisão certa", "Correct decision")}],
                    "itens": [
                        {"texto": P("O teste disse que a isca atrai mais aves, mas depois se viu que **não atrai**", "The test said the lure attracts more birds, but it later turned out **it doesn't**"), "certa": "t1", "fb": P("Rejeitou H0 verdadeira: alarme falso.", "Rejected a true H0: false alarm.")},
                        {"texto": P("O teste não achou efeito da poluição, mas ela **reduzia** os ninhos", "The test found no pollution effect, but it **did reduce** nests"), "certa": "t2", "fb": P("Não rejeitou H0 falsa: efeito perdido.", "Failed to reject a false H0: missed effect.")},
                        {"texto": P("O teste achou efeito do sombreamento, e ele **existia**", "The test found a shading effect, and it **did exist**"), "certa": "ok", "fb": P("Rejeitou H0 falsa: acerto.", "Rejected a false H0: correct.")},
                        {"texto": P("O teste não achou diferença entre trilhas, e de fato **não havia**", "The test found no difference between trails, and indeed **there was none**"), "certa": "ok", "fb": P("Não rejeitou H0 verdadeira: acerto.", "Didn't reject a true H0: correct.")},
                        {"texto": P("Estudo pequeno não viu efeito do ruído, que **existia** mas era moderado", "A small study didn't see the noise effect, which **existed** but was moderate"), "certa": "t2", "fb": P("Clássico de baixo poder: o efeito estava lá e o estudo não viu.", "A low-power classic: the effect was there and the study missed it.")},
                    ]},
        "resposta": {"tipo": "meta"},
        "pistas": [P("Primeiro: havia efeito de verdade? Depois: o teste disse que havia?", "First: was there really an effect? Then: did the test say there was?"), P("Tipo I = disse que sim, era não. Tipo II = disse que não, era sim.", "Type I = said yes, was no. Type II = said no, was yes."),
                   P("Exemplo resolvido: isca → I; poluição e ruído → II; sombreamento e trilhas → certas.", "Worked example: lure → I; pollution and noise → II; shading and trails → correct.")],
        "regra": P("Tipo I: efeito que não existe (chance α). Tipo II: efeito que existe e passou batido (cai com mais poder).", "Type I: an effect that doesn't exist (chance α). Type II: an effect that exists and was missed (falls with more power)."),
    },
    "revisao": [{"quem": "atlas", "pergunta": P("Um estudo com 1 milhão de pessoas deu p = 0,0001 para um efeito de 0,1% no sono. O que concluir?", "A study with 1 million people gave p = 0.0001 for a 0.1% effect on sleep. What to conclude?"),
                 "resposta": {"tipo": "escolha", "opcoes": [
                     op("O efeito é enorme, porque p é minúsculo, e p mede o tamanho do efeito", "The effect is huge, because p is tiny, and p measures the size of the effect", False, "Com n gigante, até efeitos minúsculos dão p minúsculo.", "With a giant n, even tiny effects give tiny p-values."),
                     op("Há evidência de efeito, mas ele é pequeno demais para importar", "There's evidence of an effect, but it's too small to matter", True, "Isso: significância não é tamanho.", "Right: significance isn't size.")]}}],
    "diario": P("H0 = nenhum efeito; α decidido antes. Valor-p = chance de dados tão extremos se H0 for verdadeira (não é P(H0)). Erro I = alarme falso (taxa α); erro II = efeito perdido. Significativo ≠ importante: compare o intervalo com o menor efeito que importa.",
                "H0 = no effect; α set in advance. P-value = chance of data this extreme if H0 is true (it isn't P(H0)). Type I = false alarm (rate α); type II = missed effect. Significant ≠ important: compare the interval with the smallest effect that matters."),
}

# --------------------------------------------------------------------------------------------------
poderm = {
    "id": "o-poder-do-estudo", "mundo": "11", "quem": "tilia",
    "titulo": P("O poder do estudo", "The study's power"),
    "seo": {"slug": "poder-estatistico-e-tamanho-de-efeito",
            "titulo": P("Poder estatístico e tamanho de efeito: quantos dados o estudo precisa (aula grátis)", "Statistical power and effect size: how much data a study needs (free lesson)"),
            "descricao": P("Aprenda o que é poder estatístico (a chance de detectar um efeito que existe), o tamanho de efeito padronizado (d de Cohen) e como escolher n para ter 80% de poder, com simulação de milhares de estudos.",
                           "Learn what statistical power is (the chance of detecting an effect that exists), the standardised effect size (Cohen's d) and how to choose n for 80% power, with a simulation of thousands of studies.")},
    "abertura": P("Tília quer testar se aves alimentadas no inverno ficam mais pesadas. Ela acha que o ganho é moderado, uns 3 g, com variação de 6 g entre aves. Antes de capturar qualquer ave, uma pergunta de planejamento: quantas aves por grupo para o estudo ter boa chance de enxergar esse efeito?",
                  "Tília wants to test whether birds fed in winter get heavier. She thinks the gain is moderate, about 3 g, with 6 g of variation between birds. Before catching any bird, a planning question: how many birds per group for the study to have a good chance of seeing that effect?"),
    "licao": {
        "ideia": [P("**Poder** é a chance de um estudo dar significativo **quando o efeito existe**: 1 − P(erro tipo II). Depende de três coisas: o **tamanho do efeito**, o **n** e o **α**. Efeito maior, mais dados ou α mais folgado → mais poder.",
                    "**Power** is the chance a study comes out significant **when the effect exists**: 1 − P(type II error). It depends on three things: the **effect size**, **n** and **α**. A bigger effect, more data or a looser α → more power."),
                  P("O tamanho de efeito costuma ser **padronizado**: diferença ÷ desvio padrão (o **d de Cohen**). Planejar com 80% de poder é o costume. E um estudo de pouco poder que dá “não significativo” quase não diz nada: o efeito pode estar lá, escondido no ruído.",
                    "Effect size is usually **standardised**: difference ÷ standard deviation (**Cohen's d**). Planning for 80% power is the custom. And a low-power study that comes out “not significant” says almost nothing: the effect may be there, hidden in the noise.")],
        "termos": [
            termo("Poder", "Power", "A chance de detectar um efeito que existe (dar p < α quando H1 é verdadeira).", "The chance of detecting an effect that exists (getting p < α when H1 is true).",
                  "Uma lupa forte enxerga letras pequenas; uma fraca, não.", "A strong magnifier sees small print; a weak one doesn't.", "80% dos estudos com 64 aves por grupo detectam d = 0,5.", "80% of studies with 64 birds per group detect d = 0.5."),
            termo("Tamanho de efeito (d)", "Effect size (d)", "A diferença em unidades de desvio padrão: d = diferença ÷ desvio padrão.", "The difference in standard deviation units: d = difference ÷ standard deviation.",
                  "Ganhar 5 cm de altura numa turma em que a altura varia 10 cm: d = 0,5.", "Gaining 5 cm of height in a class where height varies by 10 cm: d = 0.5.", "3 g a mais com variação de 6 g: d = 0,5.", "3 g more with 6 g of variation: d = 0.5."),
            termo("Cálculo de tamanho de amostra", "Sample size calculation", "Escolher n antes do estudo para atingir o poder desejado num efeito que importa.", "Choosing n before the study to reach the desired power for an effect that matters.",
                  "Quantas pessoas entrevistar para a margem de erro caber no orçamento.", "How many people to interview for the margin of error to fit the budget.", "Quantas aves capturar por grupo.", "How many birds to catch per group."),
        ],
        "exemplo": {
            "contexto": P("Dois tipos de ração; espera-se diferença de 4 kg com desvio padrão de 8 kg entre animais.", "Two kinds of feed; a 4 kg difference is expected with an 8 kg standard deviation between animals."),
            "passos": [P("d = 4 ÷ 8 = **0,5** (efeito “médio”).", "d = 4 ÷ 8 = **0.5** (a “medium” effect)."),
                       P("Com 20 animais por grupo, o poder fica em torno de 35%: o estudo perderia o efeito quase 2 vezes em 3.", "With 20 animals per group, power is around 35%: the study would miss the effect almost 2 times in 3."),
                       P("Com uns 64 por grupo, o poder chega a 80%.", "With about 64 per group, power reaches 80%.")],
            "conclusao": P("Poder se planeja antes. Depois do estudo, ele explica por que um resultado “não significativo” pode não querer dizer nada.", "Power is planned in advance. After the study, it explains why a “not significant” result may mean nothing."),
        },
        "confira": {
            "pergunta": P("Para aumentar o poder de um estudo, sem mudar o efeito, o mais direto é…", "To raise a study's power without changing the effect, the most direct way is…"),
            "opcoes": [op("aumentar n", "increase n", True, "Isso: mais dados, erro padrão menor, efeito mais fácil de ver.", "Right: more data, smaller standard error, effect easier to see."),
                       op("baixar α para 0,01", "lower α to 0.01", False, "α mais rígido reduz alarmes falsos, mas também reduz o poder.", "A stricter α reduces false alarms but also reduces power."),
                       op("olhar os dados e decidir o teste depois", "look at the data and choose the test afterwards", False, "Isso infla o erro tipo I; não é poder, é trapaça involuntária.", "That inflates the type I error; it's not power, it's accidental cheating.")],
        },
    },
    "etapas": [
        {
            "quem": "tilia",
            "pergunta": [P("O efeito esperado é **d = 0,5**. Mexa no número de aves por grupo até o **poder chegar a 80%**, e rode pelo menos 100 estudos para conferir na simulação.", "The expected effect is **d = 0.5**. Move the number of birds per group until **power reaches 80%**, and run at least 100 studies to check it in the simulation.")],
            "previsao": {"pergunta": P("Com 20 aves por grupo e d = 0,5, o poder é…", "With 20 birds per group and d = 0.5, the power is…"),
                         "opcoes": [P("mais de 80%", "over 80%"), P("perto de 35%", "about 35%"), P("perto de 5%", "about 5%")], "certa": 1,
                         "explica": P("Com 20 por grupo, só uns 35% dos estudos detectam d = 0,5. É preciso uns 64 por grupo para 80%.", "With 20 per group, only about 35% of studies detect d = 0.5. You need about 64 per group for 80%.")},
            "bancada": {"tipo": "poder", "efeito": {"min": 0.5, "max": 0.5, "passo": 0.1, "valor": 0.5}, "n": {"min": 10, "max": 100, "passo": 2, "valor": 20}, "semente": 112,
                        "meta": [{"stat": "poder", "op": ">=", "valor": 0.8}, {"stat": "estudos", "op": ">=", "valor": 100}], "solucao": {"n": 64}},
            "resposta": {"tipo": "meta"},
            "pistas": [P("Vá subindo n e olhe “Poder (calculado)”.", "Raise n step by step and watch “Power (calculated)”."), P("Depois de chegar a 80%, rode “+ 100 estudos” para ver a fração na prática.", "Once you hit 80%, run “+ 100 studies” to see the share in practice."),
                       P("Exemplo resolvido: **n = 64** por grupo dá poder ≈ 0,81; a simulação mostra uns 80% de estudos com p < 0,05.", "Worked example: **n = 64** per group gives power ≈ 0.81; the simulation shows about 80% of studies with p < 0.05.")],
            "concluir": P("128 aves no total. Se o orçamento só der 40, o estudo tem dois terços de chance de não ver o efeito: melhor saber disso antes.", "128 birds in total. If the budget only covers 40, the study has a two-thirds chance of missing the effect: better to know that beforehand."),
            "regra": P("Planeje n para ~80% de poder no menor efeito que importa. Efeito médio (d = 0,5) pede ~64 por grupo.", "Plan n for ~80% power at the smallest effect that matters. A medium effect (d = 0.5) needs ~64 per group."),
        },
        {
            "quem": "tilia",
            "pergunta": [P("De onde veio o d = 0,5? Tília espera **3 g** de ganho, e as aves variam com **desvio padrão de 6 g**. Calcule o tamanho de efeito padronizado.", "Where did d = 0.5 come from? Tília expects a **3 g** gain, and birds vary with a **6 g standard deviation**. Work out the standardised effect size.")],
            "resposta": {"tipo": "numero", "valor": 0.5, "tol": 0.005, "casas": 2,
                         "erros": [{"valor": 2, "fb": P("6 ÷ 3 inverteu a conta: é diferença ÷ desvio padrão.", "6 ÷ 3 flipped the calculation: it's difference ÷ standard deviation.")},
                                   {"valor": 3, "fb": P("3 g é a diferença bruta. O d divide pelo desvio padrão.", "3 g is the raw difference. d divides by the standard deviation.")}]},
            "pistas": [P("d = diferença ÷ desvio padrão.", "d = difference ÷ standard deviation."), P("3 ÷ 6.", "3 ÷ 6."),
                       P("Exemplo resolvido: d = 3 ÷ 6 = **0,5**: o ganho é meio desvio padrão.", "Worked example: d = 3 ÷ 6 = **0.5**: the gain is half a standard deviation.")],
            "regra": P("d = diferença ÷ desvio padrão. Permite comparar efeitos medidos em unidades diferentes.", "d = difference ÷ standard deviation. It lets you compare effects measured in different units."),
        },
        {
            "quem": "atlas",
            "pergunta": [P("Um estudo antigo, com **10 aves por grupo**, testou a alimentação de inverno e deu **p = 0,40**. O autor concluiu: “a alimentação não faz efeito”.", "An old study, with **10 birds per group**, tested winter feeding and gave **p = 0.40**. The author concluded: “feeding has no effect”.")],
            "resposta": {"tipo": "escolha", "opcoes": [
                op("Ele está certo: p = 0,40 é bem alto, e um valor-p tão alto assim prova que a alimentação não muda o peso das aves", "He's right: p = 0.40 is quite high, and a high p-value proves that feeding doesn't change the birds' weight", False, "Com 10 por grupo, o poder para d = 0,5 é uns 20%: o estudo perderia um efeito real 4 vezes em 5.", "With 10 per group, power for d = 0.5 is about 20%: the study would miss a real effect 4 times in 5."),
                op("Não dá para concluir isso: com tão pouco poder, um efeito moderado passaria despercebido na maioria das vezes", "That can't be concluded: with so little power, a moderate effect would go unnoticed most of the time", True, "Isso: “não significativo” num estudo fraco é falta de evidência, não evidência de ausência.", "Right: “not significant” in a weak study is lack of evidence, not evidence of absence."),
                op("O correto é dizer que a alimentação piora o peso", "The right thing is to say feeding lowers weight", False, "Nada nos dados aponta isso; p = 0,40 só diz que não há evidência clara.", "Nothing in the data points that way; p = 0.40 only says there's no clear evidence.")]},
            "pistas": [P("Na bancada anterior, ponha n = 10: qual o poder?", "On the previous bench, set n = 10: what's the power?"), P("Poder baixo = alta chance de erro tipo II.", "Low power = high chance of a type II error."),
                       P("Exemplo resolvido: n = 10 dá poder ≈ 0,2. Um p alto vindo de um estudo assim é quase o esperado, mesmo com efeito.", "Worked example: n = 10 gives power ≈ 0.2. A high p from a study like that is almost expected, even with an effect.")],
            "regra": P("Estudo com pouco poder + “não significativo” = inconclusivo, não “sem efeito”.", "Low-power study + “not significant” = inconclusive, not “no effect”."),
        },
    ],
    "transferencia": {
        "quem": "atlas",
        "pergunta": [P("Um estudo planejado tem **poder de 0,8** para o efeito que importa. Se o efeito existir mesmo, qual a chance de o estudo cometer um **erro tipo II**?", "A planned study has **0.8 power** for the effect that matters. If the effect really exists, what's the chance the study makes a **type II error**?")],
        "resposta": {"tipo": "numero", "valor": 0.2, "tol": 0.005, "casas": 2,
                     "erros": [{"valor": 0.05, "fb": P("0,05 é α, a chance de erro tipo I (quando não há efeito).", "0.05 is α, the type I error chance (when there's no effect).")},
                               {"valor": 0.8, "fb": P("0,8 é o poder, a chance de acertar. O erro tipo II é o que sobra.", "0.8 is the power, the chance of getting it right. Type II error is what's left.")}]},
        "pistas": [P("Poder = 1 − P(erro tipo II).", "Power = 1 − P(type II error)."), P("1 − 0,8.", "1 − 0.8."),
                   P("Exemplo resolvido: P(erro tipo II) = 1 − 0,8 = **0,2**: um em cada cinco estudos assim perderia o efeito.", "Worked example: P(type II error) = 1 − 0.8 = **0.2**: one in every five such studies would miss the effect.")],
        "regra": P("Poder = 1 − P(erro tipo II). α controla o erro tipo I; n e o tamanho do efeito controlam o tipo II.", "Power = 1 − P(type II error). α controls type I error; n and the effect size control type II."),
    },
    "revisao": [{"quem": "tilia", "pergunta": P("Dobrar o número de aves por grupo, mantendo o efeito, faz o poder…", "Doubling the number of birds per group, keeping the effect, makes power…"),
                 "resposta": {"tipo": "escolha", "opcoes": [
                     op("subir", "go up", True, "Isso: erro padrão menor, efeito mais visível.", "Right: smaller standard error, more visible effect."),
                     op("cair", "go down", False, "Mais dados nunca deixam o efeito mais difícil de ver.", "More data never makes the effect harder to see."),
                     op("ficar igual", "stay the same", False, "O poder depende de n.", "Power depends on n.")]}}],
    "diario": P("Poder = chance de detectar um efeito que existe = 1 − P(erro II). Sobe com efeito maior, n maior e α maior. d = diferença ÷ desvio padrão. Planeje ~80% de poder antes (d = 0,5 → ~64 por grupo). Pouco poder + p alto = inconclusivo.",
                "Power = chance of detecting an effect that exists = 1 − P(type II). It rises with a bigger effect, bigger n and bigger α. d = difference ÷ standard deviation. Plan ~80% power in advance (d = 0.5 → ~64 per group). Low power + high p = inconclusive."),
}

# ===================================================================================================
# MUNDO 12 · COMPARE
# ===================================================================================================
LAGOA_N = [18.2, 19.5, 17.8, 20.1, 18.9, 19.3, 18.4, 19.8]
LAGOA_C = [19.0, 20.4, 19.6, 21.2, 20.0, 19.4, 20.8, 20.2]
LAGOA_S = [21.5, 22.4, 20.9, 23.0, 21.8, 22.6, 21.2, 22.0]
CONT_HAB = {"legenda": P("Avistamentos por habitat · 100 registros", "Sightings by habitat · 100 records"),
            "colunas": [P("sabiá", "thrush"), P("tico-tico", "sparrow")], "linhas": [P("mata", "forest"), P("campo", "field")], "contagens": [[30, 20], [10, 40]]}

lagoas = {
    "id": "tres-lagoas", "mundo": "12", "quem": "bruma",
    "titulo": P("Três lagoas", "Three ponds"),
    "seo": {"slug": "anova-e-comparacoes-multiplas",
            "titulo": P("ANOVA, comparações múltiplas e qui-quadrado: comparar vários grupos (aula grátis)", "ANOVA, multiple comparisons and chi-square: comparing several groups (free lesson)"),
            "descricao": P("Entenda a ideia da ANOVA (variação entre grupos contra variação dentro dos grupos), por que fazer muitos testes infla os alarmes falsos, a correção de Bonferroni e as contagens esperadas do teste qui-quadrado.",
                           "Understand the idea of ANOVA (variation between groups against variation within groups), why running many tests inflates false alarms, the Bonferroni correction and the expected counts of the chi-square test.")},
    "abertura": P("A reserva tem três lagoas: Norte, Central e Sul. Bruma mediu o comprimento de 8 rãs em cada uma. As médias são diferentes, mas sempre são um pouco. A pergunta do conselho: as lagoas abrigam rãs de tamanhos realmente diferentes, ou isso é variação normal de amostra?",
                  "The reserve has three ponds: North, Central and South. Bruma measured the length of 8 frogs in each. The averages differ, but they always differ a little. The council's question: do the ponds really hold frogs of different sizes, or is this ordinary sample variation?"),
    "licao": {
        "ideia": [P("Com três ou mais grupos, a **ANOVA** faz uma pergunta só: as médias diferem mais do que se esperaria pela variação **dentro** de cada grupo? Ela compara a variação **entre** as médias com a variação **dentro** dos grupos (a estatística F).",
                    "With three or more groups, **ANOVA** asks a single question: do the means differ more than you'd expect from the variation **within** each group? It compares the variation **between** the means with the variation **within** the groups (the F statistic)."),
                  P("Por que não fazer um teste para cada par? Porque cada teste tem α de chance de alarme falso, e as chances se somam: com muitos testes, algum “significativo” aparece quase certamente. A **correção de Bonferroni** divide α pelo número de testes. Para contagens em categorias, o **qui-quadrado** compara o observado com o **esperado** se não houvesse associação.",
                    "Why not run one test per pair? Because each test has an α chance of a false alarm, and the chances add up: with many tests, some “significant” result almost certainly shows up. The **Bonferroni correction** divides α by the number of tests. For counts in categories, the **chi-square** compares observed with **expected** counts if there were no association.")],
        "termos": [
            termo("ANOVA", "ANOVA", "Análise de variância: testa se várias médias são iguais comparando a variação entre grupos com a variação dentro deles.", "Analysis of variance: tests whether several means are equal by comparing variation between groups with variation within them.",
                  "Comparar a nota média de cinco escolas de uma vez.", "Comparing five schools' average grades at once.", "Comprimento das rãs nas três lagoas.", "Frog length in the three ponds."),
            termo("Comparações múltiplas", "Multiple comparisons", "Fazer muitos testes aumenta a chance de pelo menos um alarme falso: 1 − (1 − α)^k, se forem independentes.", "Running many tests raises the chance of at least one false alarm: 1 − (1 − α)^k, if they are independent.",
                  "Comprar 20 bilhetes aumenta a chance de ganhar algum prêmio.", "Buying 20 tickets raises the chance of winning some prize.", "3 pares de lagoas = 3 testes.", "3 pairs of ponds = 3 tests."),
            termo("Bonferroni", "Bonferroni", "Usar α ÷ k em cada um de k testes, para manter o total de alarmes falsos perto de α.", "Using α ÷ k in each of k tests, to keep the overall false alarm rate near α.",
                  "Dividir um orçamento de erro entre várias tentativas.", "Splitting an error budget across several tries.", "0,05 ÷ 3 ≈ 0,0167 por comparação.", "0.05 ÷ 3 ≈ 0.0167 per comparison."),
            termo("Qui-quadrado", "Chi-square", "Teste para tabelas de contagens: soma (observado − esperado)² ÷ esperado. Esperado = total da linha × total da coluna ÷ total geral.", "Test for count tables: sum of (observed − expected)² ÷ expected. Expected = row total × column total ÷ grand total.",
                  "Preferência de sabor por idade.", "Flavour preference by age.", "Espécie avistada por habitat.", "Species sighted by habitat."),
        ],
        "exemplo": {
            "contexto": P("Duas situações com as mesmas médias (10, 12, 14) em três grupos.", "Two situations with the same means (10, 12, 14) in three groups."),
            "passos": [P("Situação A: dentro de cada grupo, os valores variam ± 0,5. As médias ficam muito separadas em relação a isso: F grande, evidência de diferença.", "Situation A: within each group, values vary ± 0.5. The means are far apart relative to that: large F, evidence of a difference."),
                       P("Situação B: dentro de cada grupo, variam ± 10. As médias quase se perdem no meio: F pequeno, sem evidência.", "Situation B: within each group, they vary ± 10. The means almost get lost in the spread: small F, no evidence."),
                       P("Mesmas médias, conclusões opostas: o que decide é a variação dentro dos grupos.", "Same means, opposite conclusions: what decides is the variation within groups.")],
            "conclusao": P("Diferença entre médias só significa algo comparada com o ruído dentro dos grupos.", "A difference between means only means something compared with the noise within groups."),
        },
        "confira": {
            "pergunta": P("Fazer 20 testes independentes com α = 0,05 onde não existe efeito nenhum. A chance de pelo menos um dar “significativo” é…", "Running 20 independent tests with α = 0.05 where there's no effect at all. The chance of at least one coming out “significant” is…"),
            "opcoes": [op("0,05", "0.05", False, "0,05 é por teste. Com 20 testes, as chances se acumulam.", "0.05 is per test. With 20 tests, the chances accumulate."),
                       op("cerca de 0,64", "about 0.64", True, "Isso: 1 − 0,95²⁰ ≈ 0,64. É quase certo achar algum alarme falso.", "Right: 1 − 0.95²⁰ ≈ 0.64. Finding some false alarm is nearly certain."),
                       op("1", "1", False, "Não é garantido, mas é mais provável do que não.", "It's not guaranteed, but it's more likely than not.")],
        },
    },
    "etapas": [
        {
            "quem": "bruma",
            "pergunta": [P("Compare as rãs das três lagoas. Olhe as médias, mas também o quanto as rãs variam dentro de cada lagoa.", "Compare the frogs from the three ponds. Look at the means, but also how much frogs vary within each pond.")],
            "bancada": {"tipo": "comparar", "titulo": P("Rãs das três lagoas", "Frogs of the three ponds"), "eixo": P("comprimento (mm)", "length (mm)"), "min": 17, "max": 24, "campos": ["media", "dp", "amplitude"],
                        "grupos": [{"rotulo": P("Norte", "North"), "valores": LAGOA_N}, {"rotulo": P("Central", "Central"), "valores": LAGOA_C}, {"rotulo": P("Sul", "South"), "valores": LAGOA_S}]},
            "resposta": {"tipo": "escolha", "pergunta": P("Há evidência de que as lagoas diferem?", "Is there evidence that the ponds differ?"), "opcoes": [
                op("Sim: a distância entre as médias (uns 3 mm de Norte a Sul) é grande perto da variação dentro de cada lagoa (desvio ≈ 0,8 mm)", "Yes: the distance between means (about 3 mm from North to South) is large next to the variation within each pond (SD ≈ 0.8 mm)", True, "Isso: é a lógica da ANOVA. Aqui o F seria enorme.", "Right: that's ANOVA's logic. Here F would be huge."),
                op("Não: as médias de amostras diferentes sempre diferem um pouco, então nenhuma diferença entre lagoas pode servir de evidência", "No: the means of different samples always differ a little, so no difference between ponds can ever count as evidence of anything", False, "Diferem, mas aqui as nuvens de pontos quase não se sobrepõem: a diferença é muito maior que o ruído.", "They do, but here the dot clouds barely overlap: the difference is much bigger than the noise."),
                op("Não dá para saber sem olhar só as médias", "Can't tell without looking at the means alone", False, "É o contrário: só as médias não bastam; é a comparação com a variação dentro dos grupos que decide.", "It's the opposite: the means alone aren't enough; it's the comparison with within-group variation that decides.")]},
            "pistas": [P("Compare a distância entre as médias com o desvio padrão de cada lagoa.", "Compare the distance between means with each pond's standard deviation."), P("As nuvens de pontos se sobrepõem muito?", "Do the dot clouds overlap much?"),
                       P("Exemplo resolvido: médias 19,0, 20,1 e 21,9 mm; desvios ≈ 0,8 mm. A diferença entre grupos é várias vezes o ruído: evidência forte.", "Worked example: means 19.0, 20.1 and 21.9 mm; SDs ≈ 0.8 mm. The difference between groups is several times the noise: strong evidence.")],
            "regra": P("ANOVA: compare a variação entre médias com a variação dentro dos grupos (F = entre ÷ dentro).", "ANOVA: compare variation between means with variation within groups (F = between ÷ within)."),
        },
        {
            "quem": "finch",
            "pergunta": [P("Depois da ANOVA, quer-se saber **quais** lagoas diferem: Norte × Central, Norte × Sul e Central × Sul. São **3 testes** com α = 0,05. Se nenhuma diferença fosse real, qual a chance de **pelo menos um** alarme falso? Faça a conta como se os testes fossem independentes.",
                           "After the ANOVA, you want to know **which** ponds differ: North × Central, North × South and Central × South. That's **3 tests** at α = 0.05. If no difference were real, what's the chance of **at least one** false alarm? Work it out as if the tests were independent.")],
            "previsao": {"pergunta": P("Com 3 testes, a chance de algum alarme falso fica…", "With 3 tests, the chance of some false alarm becomes…"),
                         "opcoes": [P("em 0,05", "0.05"), P("perto de 0,14", "about 0.14"), P("em 0,5", "0.5")], "certa": 1,
                         "explica": P("1 − 0,95³ ≈ 0,143: quase o triplo de α.", "1 − 0.95³ ≈ 0.143: almost triple α.")},
            "resposta": {"tipo": "numero", "valor": round(1 - 0.95 ** 3, 3), "tol": 0.003, "casas": 3,
                         "erros": [{"valor": 0.15, "fb": P("3 × 0,05 = 0,15 é uma aproximação (por cima). Se os testes fossem independentes, seria 1 − 0,95³ ≈ 0,143; aqui é um pouco menos.", "3 × 0.05 = 0.15 is an (upper) approximation. If the tests were independent, it would be 1 − 0.95³ ≈ 0.143; here it's a little less.")},
                                   {"valor": 0.05, "fb": P("0,05 vale para um teste só.", "0.05 holds for a single test.")}]},
            "pistas": [P("Chance de nenhum alarme falso em 3 testes independentes: 0,95³.", "Chance of no false alarm in 3 independent tests: 0.95³."), P("0,95³ ≈ 0,857.", "0.95³ ≈ 0.857."),
                       P("Exemplo resolvido: 1 − 0,857 = **0,143**.", "Worked example: 1 − 0.857 = **0.143**.")],
            "regra": P("k testes independentes: P(algum alarme falso) = 1 − (1 − α)^k. Cresce rápido. Aqui os pares repetem as lagoas, e a chance real fica um pouco menor, uns 12%.", "k independent tests: P(some false alarm) = 1 − (1 − α)^k. It grows fast. Here the pairs share ponds, so the real chance is a little lower, about 12%."),
        },
        {
            "quem": "finch",
            "pergunta": [P("Com a **correção de Bonferroni**, que α usar em **cada uma** das 3 comparações para manter o total perto de 0,05?", "With the **Bonferroni correction**, what α should be used in **each** of the 3 comparisons to keep the total near 0.05?")],
            "resposta": {"tipo": "numero", "valor": round(0.05 / 3, 4), "tol": 0.0005, "casas": 4,
                         "erros": [{"valor": 0.15, "fb": P("Multiplicar deixa cada teste mais folgado. Bonferroni divide.", "Multiplying makes each test looser. Bonferroni divides.")}]},
            "pistas": [P("Bonferroni: α ÷ número de testes.", "Bonferroni: α ÷ number of tests."), P("0,05 ÷ 3.", "0.05 ÷ 3."),
                       P("Exemplo resolvido: 0,05 ÷ 3 ≈ **0,0167**. Só p abaixo disso conta como diferença em cada par.", "Worked example: 0.05 ÷ 3 ≈ **0.0167**. Only p below that counts as a difference for each pair.")],
            "regra": P("Bonferroni: cada um dos k testes usa α ÷ k. Simples e conservador.", "Bonferroni: each of the k tests uses α ÷ k. Simple and conservative."),
        },
    ],
    "transferencia": {
        "quem": "atlas",
        "pergunta": [P("Outro tipo de comparação: **contagens**. 100 avistamentos de sabiá e tico-tico, na mata e no campo. Ligue as porcentagens e calcule a **contagem esperada** de sabiás na mata se espécie e habitat não tivessem relação.",
                       "Another kind of comparison: **counts**. 100 sightings of thrush and sparrow, in forest and field. Switch on the percentages and work out the **expected count** of thrushes in the forest if species and habitat were unrelated.")],
        "bancada": {"tipo": "contingencia", **CONT_HAB, "meta": True},
        "esperarMeta": True,
        "resposta": {"tipo": "numero", "valor": 20, "tol": 0.01, "casas": 0,
                     "pergunta": P("Contagem esperada de sabiás na mata (sem associação):", "Expected count of thrushes in the forest (no association):"),
                     "erros": [{"valor": 30, "fb": P("30 é a contagem observada. A esperada vem dos totais: linha × coluna ÷ total.", "30 is the observed count. The expected one comes from the totals: row × column ÷ total.")},
                               {"valor": 25, "fb": P("25 seria dividir a mata por igual entre as espécies; mas só 40% dos avistamentos são de sabiá.", "25 would split the forest evenly between species; but only 40% of sightings are thrushes.")}]},
        "pistas": [P("Total da linha “mata”: 50. Total da coluna “sabiá”: 40. Total geral: 100.", "Row total “forest”: 50. Column total “thrush”: 40. Grand total: 100."), P("Esperado = 50 × 40 ÷ 100.", "Expected = 50 × 40 ÷ 100."),
                   P("Exemplo resolvido: **20** esperados contra 30 observados; essa distância, somada nas 4 células, forma o qui-quadrado.", "Worked example: **20** expected against 30 observed; that gap, added across the 4 cells, forms the chi-square.")],
        "regra": P("Qui-quadrado: esperado = total da linha × total da coluna ÷ total geral; compare com o observado.", "Chi-square: expected = row total × column total ÷ grand total; compare with observed."),
    },
    "revisao": [{"quem": "bruma", "pergunta": P("Um pesquisador testou 40 espécies e relatou só as 2 com p < 0,05. O que pensar?", "A researcher tested 40 species and reported only the 2 with p < 0.05. What to think?"),
                 "resposta": {"tipo": "escolha", "opcoes": [
                     op("São duas descobertas firmes: cada teste vale por si, e os outros 38 não precisam ser contados", "They're two solid discoveries: each test stands on its own, and the other 38 don't need to be mentioned", False, "Com 40 testes, uns 2 alarmes falsos são esperados mesmo sem efeito nenhum.", "With 40 tests, about 2 false alarms are expected even with no effect."),
                     op("Podem ser só alarmes falsos de comparações múltiplas; é preciso corrigir e relatar os 40 testes", "They may just be multiple-comparison false alarms; correction is needed and all 40 tests should be reported", True, "Isso: transparência sobre quantos testes foram feitos.", "Right: transparency about how many tests were run.")]}}],
    "diario": P("Vários grupos: ANOVA compara variação entre médias com variação dentro (F). Muitos testes inflam o erro I: 1 − (1 − α)^k; Bonferroni usa α ÷ k. Contagens em tabela: qui-quadrado, com esperado = linha × coluna ÷ total. Relate todos os testes feitos.",
                "Several groups: ANOVA compares variation between means with variation within (F). Many tests inflate type I error: 1 − (1 − α)^k; Bonferroni uses α ÷ k. Counts in a table: chi-square, with expected = row × column ÷ total. Report every test you ran."),
}

# --------------------------------------------------------------------------------------------------
# Aves bem diferentes entre si: sem parear, a permutação de dois grupos dá p ≈ 0,53; com os pares, 0,016.
ANTES = [4.2, 2.8, 7.1, 5.6, 2.4, 3.9, 6.5, 3.1]
DIFS = [0.6, 0.9, -0.2, 0.5, 1.1, 0.3, 0.7, 0.4]
DEPOIS = [round(a + d, 1) for a, d in zip(ANTES, DIFS)]
P_PAR = p_sinais(DIFS)
TABELA_PARES = {"legenda": P("Cantos por minuto das mesmas 8 aves, antes e depois da barreira de som", "Songs per minute of the same 8 birds, before and after the sound barrier"),
                "colunas": [P("ave", "bird"), P("antes", "before"), P("depois", "after"), P("diferença", "difference")],
                "linhas": [[f"S-{i + 1:02d}", a, d, round(d - a, 1)] for i, (a, d) in enumerate(zip(ANTES, DEPOIS))]}

pares = {
    "id": "antes-e-depois", "mundo": "12", "quem": "atlas",
    "titulo": P("Antes e depois", "Before and after"),
    "seo": {"slug": "teste-t-pareado",
            "titulo": P("Teste pareado × independente: como escolher o teste certo (aula grátis)", "Paired × independent test: how to choose the right test (free lesson)"),
            "descricao": P("Aprenda quando os dados são pareados (as mesmas unidades medidas duas vezes), por que analisar as diferenças tira o ruído entre indivíduos, o teste de troca de sinais e como escolher entre t pareado, t independente, ANOVA, qui-quadrado e testes não paramétricos.",
                           "Learn when data are paired (the same units measured twice), why analysing the differences removes between-individual noise, the sign-flip test and how to choose between paired t, independent t, ANOVA, chi-square and non-parametric tests.")},
    "abertura": P("Instalaram uma barreira de som entre a estrada e a mata. Bruma gravou as **mesmas 8 aves** antes e depois. Algumas aves cantam muito, outras pouco, de qualquer jeito. Atlas quer saber se a barreira ajudou e, antes disso, qual é o teste certo para dados assim.",
                  "A sound barrier was installed between the road and the forest. Bruma recorded the **same 8 birds** before and after. Some birds sing a lot, others little, regardless. Atlas wants to know whether the barrier helped and, before that, which test is right for data like these."),
    "licao": {
        "ideia": [P("Dados são **pareados** quando cada valor de um grupo tem um par natural no outro: a mesma ave antes e depois, o mesmo visitante avaliando duas trilhas. Aí o certo é analisar as **diferenças** dentro de cada par, porque elas tiram do caminho a variação entre indivíduos.",
                    "Data are **paired** when each value in one group has a natural partner in the other: the same bird before and after, the same visitor rating two trails. Then the right move is to analyse the **differences** within each pair, because they clear away the variation between individuals."),
                  P("Escolher o teste é perguntar: que tipo de dado (medida ou contagem)? Quantos grupos? Pareados ou independentes? Medidas com dois grupos independentes → **t independente** (ou permutação); pareados → **t pareado** (ou troca de sinais); três ou mais grupos → **ANOVA**; contagens em categorias → **qui-quadrado**. Com amostras pequenas e muito tortas, os **não paramétricos** (baseados em postos) são mais seguros.",
                    "Choosing the test means asking: what kind of data (measurement or count)? How many groups? Paired or independent? Measurements with two independent groups → **independent t** (or permutation); paired → **paired t** (or sign flip); three or more groups → **ANOVA**; counts in categories → **chi-square**. With small, very skewed samples, **non-parametric** tests (based on ranks) are safer.")],
        "termos": [
            termo("Dados pareados", "Paired data", "Cada observação de um grupo tem um par natural no outro grupo.", "Each observation in one group has a natural partner in the other group.",
                  "Pressão de cada paciente antes e depois do remédio.", "Each patient's blood pressure before and after the drug.", "Cada ave antes e depois da barreira.", "Each bird before and after the barrier."),
            termo("Teste t pareado", "Paired t-test", "Teste t aplicado às diferenças dos pares: média das diferenças ÷ erro padrão das diferenças.", "A t-test on the pairs' differences: mean of differences ÷ standard error of differences.",
                  "Ver se uma dieta mudou o peso das mesmas pessoas.", "Checking whether a diet changed the same people's weight.", "Diferença depois − antes das 8 aves.", "After − before difference for the 8 birds."),
            termo("Não paramétrico", "Non-parametric", "Testes que usam a ordem (postos) dos dados, sem supor uma distribuição normal. Bons para amostras pequenas e tortas.", "Tests that use the order (ranks) of the data, without assuming a normal distribution. Good for small, skewed samples.",
                  "Comparar quem chegou antes numa corrida, sem olhar os tempos.", "Comparing who finished first in a race, without looking at times.", "Mann–Whitney para tempos de espera muito tortos.", "Mann–Whitney for very skewed waiting times."),
        ],
        "exemplo": {
            "contexto": P("5 alunos fazem uma prova antes e depois de um curso: diferenças +2, +3, +1, +2, +2.", "5 students take a test before and after a course: differences +2, +3, +1, +2, +2."),
            "passos": [P("Média das diferenças = 2; desvio das diferenças ≈ 0,71.", "Mean of differences = 2; SD of differences ≈ 0.71."),
                       P("EP = 0,71 ÷ √5 ≈ 0,32; t = 2 ÷ 0,32 ≈ 6,3: evidência fortíssima.", "SE = 0.71 ÷ √5 ≈ 0.32; t = 2 ÷ 0.32 ≈ 6.3: very strong evidence."),
                       P("Se tratasse como dois grupos independentes, a enorme diferença entre alunos (uns tiram 3, outros 9) esconderia esse ganho de 2 pontos.", "Treating them as two independent groups, the huge differences between students (some score 3, others 9) would hide this 2-point gain.")],
            "conclusao": P("Parear transforma cada indivíduo no seu próprio controle.", "Pairing makes each individual their own control."),
        },
        "confira": {
            "pergunta": P("O mesmo grupo de 20 visitantes deu nota para a trilha A e para a trilha B. Os dados são…", "The same group of 20 visitors rated trail A and trail B. The data are…"),
            "opcoes": [op("pareados", "paired", True, "Isso: cada visitante tem duas notas.", "Right: each visitor has two ratings."),
                       op("independentes", "independent", False, "Seriam independentes se cada trilha tivesse visitantes diferentes.", "They'd be independent if each trail had different visitors.")],
        },
    },
    "etapas": [
        {
            "quem": "atlas",
            "pergunta": [P("Estas são as gravações das 8 aves. Qual tipo de comparação os dados pedem?", "These are the 8 birds' recordings. What kind of comparison do the data call for?")],
            "dados": TABELA_PARES,
            "resposta": {"tipo": "escolha", "opcoes": [
                op("Dois grupos independentes: aves antes × aves depois", "Two independent groups: birds before × birds after", False, "As 8 aves são as mesmas nos dois momentos: cada “antes” tem o seu “depois”.", "The 8 birds are the same at both times: each “before” has its “after”."),
                op("Pareados: analisar a diferença de cada ave", "Paired: analyse each bird's difference", True, "Isso: a diferença tira o nível de canto de cada ave da conta.", "Right: the difference takes each bird's singing level out of the equation."),
                op("Qui-quadrado", "Chi-square", False, "Qui-quadrado é para contagens em categorias; aqui são medidas (cantos por minuto).", "Chi-square is for counts in categories; these are measurements (songs per minute).")]},
            "pistas": [P("A primeira coluna identifica a ave. Ela se repete nos dois momentos?", "The first column identifies the bird. Is it the same at both times?"), P("Mesmas unidades medidas duas vezes = pares.", "Same units measured twice = pairs."),
                       P("Exemplo resolvido: S-01 tem 4,2 antes e 4,8 depois. A análise usa +0,6, a diferença dela.", "Worked example: S-01 has 4.2 before and 4.8 after. The analysis uses +0.6, its difference.")],
            "regra": P("Mesmas unidades medidas duas vezes → dados pareados → analise as diferenças.", "Same units measured twice → paired data → analyse the differences."),
        },
        {
            "quem": "bruma",
            "pergunta": [P("Se a barreira não fizesse nada, cada diferença teria a mesma chance de ser + ou −. Rode **1000 trocas de sinal** e estime o valor-p.", "If the barrier did nothing, each difference would be equally likely to be + or −. Run **1000 sign flips** and estimate the p-value.")],
            "bancada": {"tipo": "reamostrar", "modo": "pareado", "pares": [[a, d] for a, d in zip(ANTES, DEPOIS)], "semente": 106, "xr": [-0.8, 0.8], "faixas": 32,
                        "eixoX": P("média das diferenças (cantos/min)", "mean of differences (songs/min)"), "unidade": P("cantos/min", "songs/min"), "meta": {"n": 1000}},
            "esperarMeta": True,
            "resposta": {"tipo": "numero", "valor": round(P_PAR, 3), "tol": 0.012, "casas": 3,
                         "pergunta": P("Valor-p (pelo painel):", "P-value (from the panel):"),
                         "erros": [{"valor": round(DIFS and sum(DIFS) / len(DIFS), 3), "fb": P("Essa é a média das diferenças, o tamanho do efeito. O valor-p está no painel.", "That's the mean difference, the effect size. The p-value is in the panel.")}]},
            "pistas": [P("Clique em “+ 1000” e leia o valor-p no painel.", "Click “+ 1000” and read the p-value in the panel."), P("Com 8 pares, há só 256 combinações de sinais possíveis.", "With 8 pairs, there are only 256 possible sign combinations."),
                       P(f"Exemplo resolvido: o valor exato é 4 em 256 = **{P_PAR:.3f}**".replace(".", ",") + ". Só a combinação real e mais três são tão extremas.", f"Worked example: the exact value is 4 in 256 = **{P_PAR:.3f}**. Only the real combination and three others are as extreme.")],
            "concluir": P("p ≈ 0,016 com só 8 aves: o pareamento tirou do caminho a diferença entre aves que cantam muito e pouco.", "p ≈ 0.016 with only 8 birds: pairing cleared away the difference between birds that sing a lot and a little."),
            "regra": P("Teste pareado: trabalha com as diferenças; sob H0, cada sinal é cara ou coroa.", "Paired test: works with the differences; under H0, each sign is heads or tails."),
        },
        {
            "quem": "finch",
            "pergunta": [P("Por que o teste pareado achou evidência com só 8 aves, quando um teste de grupos independentes com os mesmos números não acharia (p ≈ 0,53)?", "Why did the paired test find evidence with only 8 birds, when an independent-groups test on the same numbers wouldn't (p ≈ 0.53)?")],
            "resposta": {"tipo": "escolha", "opcoes": [
                op("Porque o teste pareado sempre dá um valor-p menor, quaisquer que sejam os dados e o tamanho da amostra", "Because the paired test always gives a smaller p-value, whatever the data and the sample size used in the whole study", False, "Não é sempre: se o pareamento for falso (aves diferentes), ele nem deveria ser usado.", "Not always: if the pairing is false (different birds), it shouldn't even be used."),
                op("Porque a diferença dentro de cada ave tira a variação entre aves, que é bem maior que o efeito", "Because the difference within each bird removes the variation between birds, which is much larger than the effect", True, "Isso: as aves variam de 2,4 a 7,1 cantos/min; o efeito é de uns 0,5. Sem parear, o efeito se perde nesse ruído.", "Right: birds range from 2.4 to 7.1 songs/min; the effect is about 0.5. Without pairing, the effect gets lost in that noise."),
                op("Porque 8 é um número grande", "Because 8 is a large number", False, "8 é pouco. O ganho veio do desenho, não do tamanho.", "8 is small. The gain came from the design, not the size.")]},
            "pistas": [P("Compare a variação entre aves (coluna “antes”) com o tamanho das diferenças.", "Compare the variation between birds (the “before” column) with the size of the differences."), P("No teste independente, o ruído é a variação entre aves.", "In the independent test, the noise is the between-bird variation."),
                       P("Exemplo resolvido: entre aves, ±1,8; efeito, +0,5. Parear zera a primeira parte e deixa o efeito à vista.", "Worked example: between birds, ±1.8; effect, +0.5. Pairing zeroes the first part and leaves the effect in sight.")],
            "regra": P("Parear (cada unidade como o próprio controle) aumenta o poder ao tirar a variação entre unidades.", "Pairing (each unit as its own control) raises power by removing between-unit variation."),
        },
    ],
    "transferencia": {
        "quem": "atlas",
        "pergunta": [P("Para fechar o Ato III: escolha o teste para cada pergunta do conselho.", "To close Act III: choose the test for each of the council's questions.")],
        "bancada": {"tipo": "classificar", "titulo": P("Qual teste?", "Which test?"),
                    "categorias": [{"id": "tp", "texto": P("t pareado", "Paired t")}, {"id": "ti", "texto": P("t independente ou permutação", "Independent t or permutation")}, {"id": "an", "texto": P("ANOVA", "ANOVA")},
                                   {"id": "qq", "texto": P("Qui-quadrado", "Chi-square")}, {"id": "np", "texto": P("Não paramétrico", "Non-parametric")}],
                    "itens": [
                        {"texto": P("Massa das **mesmas 15 aves** antes e depois do inverno", "Mass of the **same 15 birds** before and after winter"), "certa": "tp", "fb": P("Mesmas aves, duas medidas: pareado.", "Same birds, two measurements: paired.")},
                        {"texto": P("Massa de aves de **duas lagoas** diferentes", "Mass of birds from **two different ponds**"), "certa": "ti", "fb": P("Duas amostras sem pares, medida contínua.", "Two samples with no pairs, continuous measurement.")},
                        {"texto": P("Massa de aves em **quatro trilhas**", "Mass of birds on **four trails**"), "certa": "an", "fb": P("Mais de dois grupos de medidas: ANOVA.", "More than two groups of measurements: ANOVA.")},
                        {"texto": P("**Espécie × habitat** em contagens de avistamentos", "**Species × habitat** in sighting counts"), "certa": "qq", "fb": P("Contagens em categorias cruzadas.", "Counts in crossed categories.")},
                        {"texto": P("Tempo até a primeira ave em **6 pontos de cada trilha**, muito torto e com valores extremos", "Time to the first bird at **6 points per trail**, very skewed with extreme values"), "certa": "np", "fb": P("Amostra pequena e muito torta: postos são mais seguros que médias.", "Small and very skewed sample: ranks are safer than means.")},
                        {"texto": P("Notas de **20 visitantes** para a trilha A e a trilha B (cada um avaliou as duas)", "Ratings from **20 visitors** for trail A and trail B (each rated both)"), "certa": "tp", "fb": P("Cada visitante é o próprio par.", "Each visitor is their own pair.")},
                    ]},
        "resposta": {"tipo": "meta"},
        "pistas": [P("Pergunte em ordem: contagem ou medida? Quantos grupos? Pareados?", "Ask in order: count or measurement? How many groups? Paired?"), P("Amostra pequena e muito torta: desconfie da média.", "Small, very skewed sample: be wary of the mean."),
                   P("Exemplo resolvido: mesmas aves e mesmos visitantes → pareado; duas lagoas → independente; quatro trilhas → ANOVA; espécie × habitat → qui-quadrado; tempos tortos → não paramétrico.", "Worked example: same birds and same visitors → paired; two ponds → independent; four trails → ANOVA; species × habitat → chi-square; skewed times → non-parametric.")],
        "regra": P("Escolha do teste: tipo de dado → número de grupos → pareado ou não → forma da distribuição.", "Choosing the test: kind of data → number of groups → paired or not → shape of the distribution."),
    },
    "revisao": [{"quem": "atlas", "pergunta": P("Cada um de 12 jardins foi dividido ao meio: uma metade com adubo, a outra sem. Que análise usar?", "Each of 12 gardens was split in half: one half with fertiliser, the other without. Which analysis should be used?"),
                 "resposta": {"tipo": "escolha", "opcoes": [
                     op("Pareada, com a diferença dentro de cada jardim", "Paired, with the difference within each garden", True, "Isso: cada jardim é o próprio controle.", "Right: each garden is its own control."),
                     op("Dois grupos independentes de 12 metades, comparando as médias", "Two independent groups of 12 halves, comparing their means", False, "As metades do mesmo jardim têm o mesmo solo e sol: são pares.", "The halves of the same garden share soil and sun: they're pairs.")]}}],
    "diario": P("Mesmas unidades medidas duas vezes → pareado: analise as diferenças (t pareado ou troca de sinais); tira a variação entre unidades. Dois grupos independentes → t independente ou permutação; 3+ grupos → ANOVA; contagens → qui-quadrado; pequeno e torto → não paramétrico.",
                "Same units measured twice → paired: analyse the differences (paired t or sign flip); it removes between-unit variation. Two independent groups → independent t or permutation; 3+ groups → ANOVA; counts → chi-square; small and skewed → non-parametric."),
}

MUNDOS_ATO3 = [
    {"numero": "09", "nome": "Estimate", "tema": P("Intervalos de confiança, t e viés", "Confidence intervals, t and bias"),
     "resumo": P("Construir e interpretar intervalos de confiança, usar o t com amostras pequenas e separar viés de imprecisão.", "Build and interpret confidence intervals, use t with small samples and separate bias from imprecision."),
     "missoes": ["a-rede-de-intervalos", "poucos-ninhos"]},
    {"numero": "10", "nome": "Resample", "tema": P("Bootstrap e permutação", "Bootstrap and permutation"),
     "resumo": P("Reamostrar para medir incerteza sem fórmula e testar diferenças embaralhando rótulos, respeitando a unidade independente.", "Resample to measure uncertainty without formulas and test differences by shuffling labels, respecting the independent unit."),
     "missoes": ["o-bootstrap-dos-filhotes", "o-ruido-da-estrada"]},
    {"numero": "11", "nome": "Hypotheses", "tema": P("Valor-p, erros e poder", "P-values, errors and power"),
     "resumo": P("Ler o valor-p sem mitos, separar significância de relevância e planejar o poder de um estudo.", "Read the p-value without myths, separate significance from relevance and plan a study's power."),
     "missoes": ["o-valor-p-sem-mito", "o-poder-do-estudo"]},
    {"numero": "12", "nome": "Compare", "tema": P("ANOVA, qui-quadrado e pareamento", "ANOVA, chi-square and pairing"),
     "resumo": P("Comparar vários grupos sem inflar alarmes falsos, analisar contagens e escolher o teste certo para cada desenho.", "Compare several groups without inflating false alarms, analyse counts and choose the right test for each design."),
     "missoes": ["tres-lagoas", "antes-e-depois"]},
]
MISSOES_ATO3 = [rede, poucos, boot, ruido, valorp, poderm, lagoas, pares]
