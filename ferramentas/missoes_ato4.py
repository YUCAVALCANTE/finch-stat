"""Finch.stat · Ato IV · Advise (mundos 13 a 16): regressão, desenho de experimentos, Bayes e síntese de evidências.

Importado por ferramentas/gerar_missoes.py. Mesmo formato das missões do Ato I (veja a docstring de lá).
Bancadas novas deste ato (js/jogo/bancadas-exp.js): reta, alocar, bayes, estudos.
As respostas numéricas são calculadas aqui a partir dos próprios dados, para não divergirem do que a bancada mostra.
"""
import math
import statistics as st

from textos import P, op, termo


def minimos_quadrados(pts):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    mx, my = st.mean(xs), st.mean(ys)
    b = sum((x - mx) * (y - my) for x, y in pts) / sum((x - mx) ** 2 for x in xs)
    a = my - b * mx
    sqr = sum((y - (a + b * x)) ** 2 for x, y in pts)
    sst = sum((y - my) ** 2 for y in ys)
    return a, b, 1 - sqr / sst, sqr


def sqr_de(pts, a, b):
    return sum((y - (a + b * x)) ** 2 for x, y in pts)


def virg(x, casas):
    """Número com vírgula decimal, para o texto em português."""
    return f"{x:.{casas}f}".replace(".", ",")


def poder_z(d, n, alfa=0.05):
    phi = lambda z: 0.5 * (1 + math.erf(z / math.sqrt(2)))
    z = 1.959964 if alfa == 0.05 else None
    nc = d * math.sqrt(n / 2)
    return phi(nc - z) + phi(-nc - z)


# ===================================================================================================
# MUNDO 13 · REGRESSION
# ===================================================================================================
CANTO = [[8, 6.6], [10, 6.2], [11, 7.9], [13, 8.0], [14, 10.1], [16, 9.1], [17, 10.8], [19, 12.2], [20, 10.8], [22, 13.5], [24, 13.6], [26, 15.2]]
A_C, B_C, R2_C, _ = minimos_quadrados(CANTO)
SOL_CANTO = {"a": 2.2, "b": 0.49}
assert sqr_de(CANTO, **SOL_CANTO) / minimos_quadrados(CANTO)[3] <= 1.1
A2, B2 = round(A_C, 2), round(B_C, 2)  # 2,15 e 0,49

reta_canto = {
    "id": "o-canto-e-o-frio", "mundo": "13", "quem": "finch",
    "titulo": P("O canto e o frio", "Song and the cold"),
    "seo": {"slug": "regressao-linear-simples",
            "titulo": P("Regressão linear simples: reta de mínimos quadrados, resíduos e R² (aula grátis)", "Simple linear regression: least-squares line, residuals and R² (free lesson)"),
            "descricao": P("Ajuste uma reta à mão até chegar na de mínimos quadrados, entenda intercepto, inclinação e resíduos, leia o R² e veja por que prever fora da faixa dos dados é arriscado.",
                           "Fit a line by hand until you reach the least-squares one, understand intercept, slope and residuals, read R² and see why predicting outside the data's range is risky.")},
    "abertura": P("Começa o Ato IV, no Mirante do Conselho. Aqui ninguém quer só saber se há diferença: o conselho quer **prever** e **decidir**. Finch passou doze manhãs contando os cantos do sabiá e anotando a temperatura. Dá para resumir essa relação numa reta e usá-la para prever?",
                  "Act IV begins, at the Council Lookout. Here nobody just wants to know whether there's a difference: the council wants to **predict** and **decide**. Finch spent twelve mornings counting the thrush's songs and noting the temperature. Can that relationship be summed up in a line and used to predict?"),
    "licao": {
        "ideia": [P("Uma **regressão linear** resume a relação entre x e y numa reta: ŷ = a + b·x. O **intercepto** a é o valor previsto quando x = 0; a **inclinação** b diz quanto y muda, em média, a cada unidade a mais de x.",
                    "A **linear regression** sums up the relationship between x and y in a line: ŷ = a + b·x. The **intercept** a is the predicted value when x = 0; the **slope** b says how much y changes, on average, for each extra unit of x."),
                  P("O **resíduo** de um ponto é observado − previsto. A reta de **mínimos quadrados** é a que deixa a soma dos resíduos ao quadrado a menor possível. O **R²** diz que fração da variação de y a reta explica. Fora da faixa dos dados, a reta é um chute sem evidência.",
                    "A point's **residual** is observed − predicted. The **least-squares** line is the one that makes the sum of squared residuals as small as possible. **R²** says what share of y's variation the line explains. Outside the data's range, the line is a guess without evidence.")],
        "termos": [
            termo("Inclinação", "Slope", "Quanto y muda, em média, quando x aumenta uma unidade.", "How much y changes, on average, when x goes up one unit.",
                  "Cada hora extra de estudo, +3 pontos na média.", "Each extra hour of study, +3 points on average.", "+0,49 canto por minuto a cada °C.", "+0.49 songs per minute per °C."),
            termo("Resíduo", "Residual", "Observado menos previsto: quanto a reta errou naquele ponto.", "Observed minus predicted: how much the line missed at that point.",
                  "O GPS previu 20 min e a viagem levou 24: resíduo de +4.", "The GPS predicted 20 min and the trip took 24: a residual of +4.", "Manhã de 20 °C: 10,8 cantos observados, 11,95 previstos.", "A 20 °C morning: 10.8 songs observed, 11.95 predicted."),
            termo("Mínimos quadrados", "Least squares", "O critério que escolhe a reta com a menor soma dos resíduos ao quadrado.", "The criterion that picks the line with the smallest sum of squared residuals.",
                  "A linha de tendência das planilhas.", "The trendline in spreadsheets.", "A reta tracejada da bancada.", "The dashed line on the bench."),
            termo("R²", "R²", "Fração da variação de y explicada pela reta, de 0 a 1. Na reta simples, é r ao quadrado.", "The share of y's variation explained by the line, from 0 to 1. In simple regression, it's r squared.",
                  "R² = 0,6: a reta explica 60% da variação.", "R² = 0.6: the line explains 60% of the variation.", f"R² = {virg(R2_C, 2)} para canto × temperatura.", f"R² = {R2_C:.2f} for song × temperature."),
        ],
        "exemplo": {
            "contexto": P("Reta ajustada para altura de mudas (cm) por semana: ŷ = 3 + 2,5·semana. Na semana 4, uma muda mediu 14 cm.", "Fitted line for seedling height (cm) by week: ŷ = 3 + 2.5·week. In week 4, a seedling measured 14 cm."),
            "passos": [P("Inclinação: cada semana, +2,5 cm em média. Intercepto: altura prevista na semana 0 (3 cm).", "Slope: each week, +2.5 cm on average. Intercept: predicted height at week 0 (3 cm)."),
                       P("Previsto na semana 4: 3 + 2,5 × 4 = **13 cm**.", "Predicted at week 4: 3 + 2.5 × 4 = **13 cm**."),
                       P("Resíduo: 14 − 13 = **+1 cm** (a muda cresceu mais que a reta previu).", "Residual: 14 − 13 = **+1 cm** (the seedling grew more than the line predicted)."),
                       P("Se os dados foram das semanas 1 a 6, prever a semana 52 (133 cm) é extrapolar: nada garante que o crescimento continue reto.", "If the data came from weeks 1 to 6, predicting week 52 (133 cm) is extrapolating: nothing guarantees growth stays straight.")],
            "conclusao": P("A reta resume a tendência dentro da faixa observada; resíduos mostram o quanto ela erra em cada ponto.", "The line sums up the trend within the observed range; residuals show how much it misses at each point."),
        },
        "confira": {
            "pergunta": P("Na reta ŷ = 3 + 2,5·semana, o que o 2,5 quer dizer?", "In the line ŷ = 3 + 2.5·week, what does 2.5 mean?"),
            "opcoes": [op("A altura média das mudas", "The seedlings' average height", False, "2,5 não é uma altura: é quanto a altura muda por semana.", "2.5 isn't a height: it's how much height changes per week."),
                       op("Quanto a altura aumenta, em média, a cada semana", "How much height increases, on average, each week", True, "Isso: é a inclinação.", "Right: it's the slope."),
                       op("A altura na semana 0", "The height at week 0", False, "Essa é o intercepto (3 cm).", "That's the intercept (3 cm).")],
        },
    },
    "etapas": [
        {
            "quem": "finch",
            "pergunta": [P("Os 12 pontos são as manhãs de Finch: temperatura (°C) e cantos por minuto. Mexa no **intercepto** e na **inclinação** até a soma dos resíduos ao quadrado ficar **no máximo 10% acima** da menor possível.",
                           "The 12 points are Finch's mornings: temperature (°C) and songs per minute. Move the **intercept** and the **slope** until the sum of squared residuals is **at most 10% above** the smallest possible.")],
            "previsao": {"pergunta": P("Se você só aumentar a inclinação, a reta…", "If you only increase the slope, the line…"),
                         "opcoes": [P("sobe por igual, sem girar", "moves up evenly, without turning"), P("gira, ficando mais íngreme", "turns, getting steeper"), P("fica mais curta", "gets shorter")], "certa": 1,
                         "explica": P("A inclinação controla o quanto a reta sobe por grau; o intercepto é que a desloca para cima ou para baixo.", "The slope controls how much the line rises per degree; the intercept is what shifts it up or down.")},
            "bancada": {"tipo": "reta", "pts": CANTO, "xr": [0, 30], "yr": [0, 20], "eixoX": P("temperatura da manhã (°C)", "morning temperature (°C)"), "eixoY": P("cantos por minuto", "songs per minute"),
                        "a": {"min": 0, "max": 8, "passo": 0.1, "valor": 6}, "b": {"min": 0, "max": 1, "passo": 0.01, "valor": 0.2},
                        "meta": [{"stat": "sqrRel", "op": "<=", "valor": 1.1}], "solucao": SOL_CANTO},
            "esperarMeta": True,
            "resposta": {"tipo": "escolha", "pergunta": P("O que a reta de mínimos quadrados faz ficar o menor possível?", "What does the least-squares line make as small as possible?"), "opcoes": [
                op("O número de pontos fora da reta", "The number of points off the line", False, "Quase todos os pontos ficam fora de qualquer reta. O critério olha o tamanho dos erros.", "Almost every point lies off any line. The criterion looks at the size of the errors."),
                op("A soma dos resíduos ao quadrado", "The sum of squared residuals", True, "Isso: os traços ocre ao quadrado, somados. Elevar ao quadrado impede que erros para cima e para baixo se cancelem.", "Right: the ochre segments squared and added up. Squaring stops errors up and down from cancelling out."),
                op("A inclinação", "The slope", False, "A inclinação é o que se ajusta; o que se minimiza são os erros.", "The slope is what gets adjusted; what gets minimised is the errors.")]},
            "pistas": [P("Primeiro gire a reta com a inclinação até acompanhar a nuvem; depois suba ou desça com o intercepto.", "First turn the line with the slope until it follows the cloud; then shift it up or down with the intercept."),
                       P("Traços ocre longos = resíduos grandes. Busque deixá-los curtos dos dois lados.", "Long ochre segments = large residuals. Aim to keep them short on both sides."),
                       P(f"Exemplo resolvido: intercepto ≈ 2,2 e inclinação ≈ 0,49 chegam perto da reta de mínimos quadrados (y = {virg(A2, 2)} + {virg(B2, 2)}·x).", f"Worked example: intercept ≈ 2.2 and slope ≈ 0.49 come close to the least-squares line (y = {A2:.2f} + {B2:.2f}·x).")],
            "concluir": P(f"A reta de mínimos quadrados é ŷ = {virg(A2, 2)} + {virg(B2, 2)}·temperatura (aperte o botão para vê-la tracejada).", f"The least-squares line is ŷ = {A2:.2f} + {B2:.2f}·temperature (press the button to see it dashed)."),
            "regra": P("Resíduo = observado − previsto. Mínimos quadrados = a reta com a menor soma de resíduos ao quadrado.", "Residual = observed − predicted. Least squares = the line with the smallest sum of squared residuals."),
        },
        {
            "quem": "finch",
            "pergunta": [P("A reta ficou **ŷ = 2,15 + 0,49 · temperatura**. Quantos cantos por minuto ela prevê numa manhã de **18 °C**?", "The line is **ŷ = 2.15 + 0.49 · temperature**. How many songs per minute does it predict on an **18 °C** morning?")],
            "resposta": {"tipo": "numero", "valor": round(A2 + B2 * 18, 2), "tol": 0.03, "casas": 2, "unidade": P("cantos/min", "songs/min"),
                         "erros": [{"valor": round(B2 * 18, 2), "fb": P("8,82 é só a inclinação vezes 18. Some o intercepto (2,15).", "8.82 is only the slope times 18. Add the intercept (2.15).")},
                                   {"valor": round((A2 + B2) * 18, 2), "fb": P("Só a inclinação multiplica a temperatura; o intercepto entra uma vez.", "Only the slope multiplies the temperature; the intercept goes in once.")}]},
            "pistas": [P("Troque “temperatura” por 18.", "Replace “temperature” with 18."), P("0,49 × 18 = 8,82.", "0.49 × 18 = 8.82."),
                       P(f"Exemplo resolvido: 2,15 + 8,82 = **{virg(A2 + B2 * 18, 2)}** cantos por minuto.", f"Worked example: 2.15 + 8.82 = **{A2 + B2 * 18:.2f}** songs per minute.")],
            "concluir": P("Leitura da inclinação: cada grau a mais, uns 0,49 canto por minuto a mais, em média. É uma associação: a reta sozinha não diz que o calor causa o canto.", "Reading the slope: each extra degree, about 0.49 more songs per minute, on average. It's an association: the line alone doesn't say warmth causes singing."),
            "regra": P("Prever com a reta: ŷ = a + b·x. A inclinação é a mudança média por unidade de x.", "Predicting with the line: ŷ = a + b·x. The slope is the average change per unit of x."),
        },
        {
            "quem": "atlas",
            "pergunta": [P(f"O R² da reta é {virg(R2_C, 2)}. Atlas quer usá-la para prever o canto num dia de **40 °C**, que nunca aconteceu na reserva (os dados vão de 8 a 26 °C). O que você responde?", f"The line's R² is {R2_C:.2f}. Atlas wants to use it to predict singing on a **40 °C** day, which has never happened in the reserve (the data run from 8 to 26 °C). What do you answer?")],
            "previsao": {"pergunta": P("Um R² alto garante boas previsões em qualquer temperatura?", "Does a high R² guarantee good predictions at any temperature?"),
                         "opcoes": [P("Sim, R² alto vale para qualquer valor de x", "Yes, a high R² holds for any value of x at all"), P("Não: só vale dentro da faixa observada", "No: it only holds within the observed range")], "certa": 1,
                         "explica": P("O R² mede o ajuste aos dados que existem. Fora deles, o calor extremo pode até calar as aves.", "R² measures the fit to the data that exist. Outside them, extreme heat might even silence the birds.")},
            "resposta": {"tipo": "escolha", "opcoes": [
                op(f"Prevejo {virg(A2 + B2 * 40, 1)} cantos por minuto, porque o R² é alto", f"I predict {A2 + B2 * 40:.1f} songs per minute, because R² is high", False, "Isso é extrapolar: a reta foi ajustada entre 8 e 26 °C. Nada nos dados diz como as aves reagem a 40 °C.", "That's extrapolating: the line was fitted between 8 and 26 °C. Nothing in the data says how birds react to 40 °C."),
                op("A reta não dá evidência para 40 °C: seria extrapolação; precisaríamos de dados de dias quentes", "The line gives no evidence for 40 °C: it would be extrapolation; we'd need data from hot days", True, "Isso: dentro da faixa, a reta resume bem; fora dela, é chute.", "Right: within the range, the line sums things up well; outside it, it's a guess."),
                op("A reta prevê zero canto", "The line predicts zero song", False, "A reta prevê mais canto, não zero. O problema é confiar nela fora da faixa.", "The line predicts more song, not zero. The problem is trusting it outside the range.")]},
            "pistas": [P("Compare 40 °C com a faixa dos dados (8 a 26 °C).", "Compare 40 °C with the data's range (8 to 26 °C)."), P("R² descreve o ajuste dentro da faixa observada.", "R² describes the fit within the observed range."),
                       P("Exemplo resolvido: 40 °C está 14 graus além do maior dado. Prever ali é extrapolar, e a resposta honesta é pedir dados de dias quentes.", "Worked example: 40 °C is 14 degrees past the largest data point. Predicting there is extrapolating, and the honest answer is to ask for data from hot days.")],
            "regra": P("Não extrapole: a reta só tem evidência dentro da faixa de x observada.", "Don't extrapolate: the line only has evidence within the observed range of x."),
        },
    ],
    "transferencia": {
        "quem": "bruma",
        "pergunta": [P("Bruma confere uma manhã: a **20 °C**, foram **10,8** cantos por minuto. Com a reta ŷ = 2,15 + 0,49·temperatura, qual é o **resíduo** dessa manhã?", "Bruma checks one morning: at **20 °C**, there were **10.8** songs per minute. With the line ŷ = 2.15 + 0.49·temperature, what is that morning's **residual**?")],
        "resposta": {"tipo": "numero", "valor": round(10.8 - (A2 + B2 * 20), 2), "tol": 0.02, "casas": 2,
                     "erros": [{"valor": round((A2 + B2 * 20) - 10.8, 2), "fb": P("O sinal ficou trocado: resíduo é observado − previsto.", "The sign is flipped: residual is observed − predicted.")},
                               {"valor": round(A2 + B2 * 20, 2), "fb": P("Esse é o valor previsto. Falta tirar do observado.", "That's the predicted value. Subtract it from the observed.")}]},
        "pistas": [P("Previsto: 2,15 + 0,49 × 20.", "Predicted: 2.15 + 0.49 × 20."), P("Previsto = 11,95.", "Predicted = 11.95."),
                   P("Exemplo resolvido: 10,8 − 11,95 = **−1,15**: naquela manhã, o sabiá cantou menos que a reta previa.", "Worked example: 10.8 − 11.95 = **−1.15**: that morning, the thrush sang less than the line predicted.")],
        "regra": P("Resíduo negativo: o ponto está abaixo da reta; positivo: acima.", "Negative residual: the point is below the line; positive: above."),
    },
    "revisao": [{"quem": "finch", "pergunta": P("Uma reta tem R² = 0,81. O que isso quer dizer?", "A line has R² = 0.81. What does that mean?"),
                 "resposta": {"tipo": "escolha", "opcoes": [
                     op("A reta explica 81% da variação de y", "The line explains 81% of y's variation", True, "Isso: os outros 19% ficam nos resíduos.", "Right: the other 19% stays in the residuals."),
                     op("81% dos pontos estão exatamente em cima da reta", "81% of the points lie exactly on the line", False, "R² não conta pontos: mede quanto da variação a reta explica.", "R² doesn't count points: it measures how much variation the line explains.")]}},
                {"quem": "finch", "pergunta": P("Reta: ŷ = 10 − 2·x. Quanto ela prevê para x = 3?", "Line: ŷ = 10 − 2·x. What does it predict for x = 3?"),
                 "resposta": {"tipo": "numero", "valor": 4, "tol": 0.01, "casas": 0}}],
    "diario": P("Regressão simples: ŷ = a + b·x (b = mudança média por unidade de x). Resíduo = observado − previsto; mínimos quadrados minimiza a soma dos resíduos². R² = fração da variação explicada. Não extrapole além dos dados; associação não é causa.",
                "Simple regression: ŷ = a + b·x (b = average change per unit of x). Residual = observed − predicted; least squares minimises the sum of residuals². R² = share of variation explained. Don't extrapolate beyond the data; association isn't causation."),
}

# --------------------------------------------------------------------------------------------------
COMEDOURO = [[1, 7.2], [2, 9.0], [3, 11.6], [4, 13.3], [5, 13.4], [6, 14.3], [7, 14.0], [8, 14.0], [9, 12.0], [10, 11.2], [11, 9.3], [12, 6.2]]
A_K, B_K, R2_K, SQR_K = minimos_quadrados(COMEDOURO)
SOL_COM = {"a": round(A_K, 1), "b": round(B_K, 2)}
assert sqr_de(COMEDOURO, **SOL_COM) / SQR_K <= 1.1
P_LOG = 1 / (1 + math.exp(-1))

curva = {
    "id": "a-curva-do-comedouro", "mundo": "13", "quem": "bruma",
    "titulo": P("A curva do comedouro", "The feeder curve"),
    "seo": {"slug": "regressao-multipla-e-residuos",
            "titulo": P("Regressão múltipla, diagnóstico de resíduos e regressão logística (aula grátis)", "Multiple regression, residual diagnostics and logistic regression (free lesson)"),
            "descricao": P("Veja por que um R² perto de zero não prova falta de relação, leia coeficientes ajustados (“mantendo o resto fixo”), entenda multicolinearidade, intervalo de predição e o básico da regressão logística.",
                           "See why an R² near zero doesn't prove there's no relationship, read adjusted coefficients (“holding the rest fixed”), understand multicollinearity, prediction intervals and the basics of logistic regression.")},
    "abertura": P("Bruma contou as visitas ao comedouro em cada hora depois do amanhecer. Ajustou uma reta, achou R² quase zero e escreveu “hora não importa”. Finch desconfiou: “antes de concluir, olhe os resíduos”.",
                  "Bruma counted visits to the feeder in each hour after dawn. She fitted a line, got an R² of almost zero and wrote “time doesn't matter”. Finch was suspicious: “before concluding, look at the residuals”."),
    "licao": {
        "ideia": [P("Toda reta tem **condições**: relação aproximadamente reta, resíduos sem padrão, espalhamento parecido. Se os resíduos formam uma curva (todos negativos nas pontas e positivos no meio), o modelo reto está errado, mesmo que haja uma relação forte.",
                    "Every line has **conditions**: a roughly straight relationship, residuals with no pattern, similar spread. If the residuals form a curve (all negative at the ends and positive in the middle), the straight model is wrong, even if there's a strong relationship."),
                  P("Na **regressão múltipla**, cada coeficiente é uma **associação ajustada**: quanto y muda com x₁ **mantendo os outros x fixos**. Se dois x andam muito juntos (**multicolinearidade**), os coeficientes ficam instáveis. Para desfechos sim/não, a **regressão logística** prevê uma probabilidade.",
                    "In **multiple regression**, each coefficient is an **adjusted association**: how much y changes with x₁ **holding the other x's fixed**. If two x's move together a lot (**multicollinearity**), the coefficients become unstable. For yes/no outcomes, **logistic regression** predicts a probability.")],
        "termos": [
            termo("Associação ajustada", "Adjusted association", "O efeito de uma variável comparando casos iguais nas outras variáveis do modelo.", "One variable's effect comparing cases that are equal on the model's other variables.",
                  "Salário por escolaridade, entre pessoas da mesma idade.", "Salary by schooling, among people of the same age.", "Massa por asa, entre aves da mesma idade.", "Mass by wing, among birds of the same age."),
            termo("Multicolinearidade", "Multicollinearity", "Quando preditores são muito correlacionados entre si e o modelo não consegue separar o efeito de cada um.", "When predictors are highly correlated with each other and the model can't separate each one's effect.",
                  "Altura em cm e em polegadas no mesmo modelo.", "Height in cm and in inches in the same model.", "Comprimento da asa e da cauda juntos.", "Wing length and tail length together."),
            termo("Intervalo de predição", "Prediction interval", "Faixa para um caso novo; é mais largo que o intervalo de confiança da média, porque soma a variação individual.", "A range for one new case; wider than the confidence interval for the mean, because it adds individual variation.",
                  "“Este apartamento deve custar entre…”", "“This flat should cost between…”", "A massa de UMA ave nova.", "The mass of ONE new bird."),
            termo("Regressão logística", "Logistic regression", "Modelo para desfecho sim/não: prevê log-chances, que viram probabilidade por p = 1 ÷ (1 + e^(−log-chance)).", "A model for a yes/no outcome: it predicts log-odds, which become a probability via p = 1 ÷ (1 + e^(−log-odds)).",
                  "Chance de um cliente cancelar.", "Chance a customer cancels.", "Chance de um ninho ter filhotes.", "Chance a nest has chicks."),
        ],
        "exemplo": {
            "contexto": P("Modelo: massa (g) = 5 + 0,3·asa (mm) + 0,8·idade (anos). Uma regressão só com a asa tinha dado inclinação 0,5.", "Model: mass (g) = 5 + 0.3·wing (mm) + 0.8·age (years). A regression with wing alone had given a slope of 0.5."),
            "passos": [P("0,3: entre aves **da mesma idade**, 1 mm de asa a mais vem com 0,3 g a mais, em média.", "0.3: among birds **of the same age**, 1 mm more wing comes with 0.3 g more, on average."),
                       P("Por que caiu de 0,5 para 0,3? Aves mais velhas têm asa maior **e** são mais pesadas: parte do 0,5 era a idade.", "Why did it fall from 0.5 to 0.3? Older birds have bigger wings **and** are heavier: part of the 0.5 was age."),
                       P("Previsão para asa 60 mm e idade 2: 5 + 18 + 1,6 = **24,6 g**.", "Prediction for a 60 mm wing and age 2: 5 + 18 + 1.6 = **24.6 g**.")],
            "conclusao": P("Ajustar pela idade separa o que é da asa do que é da idade, mas só para variáveis que entraram no modelo.", "Adjusting for age separates what belongs to wing from what belongs to age, but only for variables that went into the model."),
        },
        "confira": {
            "pergunta": P("Os resíduos de uma reta ficam negativos nas pontas e positivos no meio. O que isso indica?", "A line's residuals are negative at the ends and positive in the middle. What does that indicate?"),
            "opcoes": [op("Que a reta está ótima, pois os erros se compensam", "That the line is great, since the errors cancel each other out", False, "Resíduos com padrão mostram algo que a reta não capturou.", "Patterned residuals show something the line missed."),
                       op("Que a relação é curva e a reta não serve", "That the relationship is curved and the line doesn't fit", True, "Isso: um modelo curvo (ou uma transformação) seria melhor.", "Right: a curved model (or a transformation) would be better.")],
        },
    },
    "etapas": [
        {
            "quem": "bruma",
            "pergunta": [P("Horas depois do amanhecer × visitas por hora. Ajuste a **melhor reta** (soma dos resíduos² no máximo 10% acima da menor) e depois **olhe o desenho dos resíduos**.",
                           "Hours after dawn × visits per hour. Fit the **best line** (sum of residuals² at most 10% above the smallest) and then **look at the residuals' shape**.")],
            "previsao": {"pergunta": P("Se a melhor reta tiver R² perto de zero, quer dizer que hora e visitas não têm relação?", "If the best line has an R² near zero, does it mean hour and visits are unrelated?"),
                         "opcoes": [P("Sim, R² ≈ 0 é a prova de que não há relação nenhuma", "Yes, R² ≈ 0 is the proof that there's no relationship at all"), P("Não necessariamente: pode haver relação curva", "Not necessarily: there may be a curved relationship")], "certa": 1,
                         "explica": P("R² mede relação **reta**. Uma subida seguida de descida dá R² ≈ 0 e, ainda assim, a hora explica quase tudo.", "R² measures a **straight** relationship. A rise followed by a fall gives R² ≈ 0 and still the hour explains almost everything.")},
            "bancada": {"tipo": "reta", "pts": COMEDOURO, "xr": [0, 13], "yr": [0, 18], "eixoX": P("horas depois do amanhecer", "hours after dawn"), "eixoY": P("visitas por hora", "visits per hour"),
                        "a": {"min": 0, "max": 20, "passo": 0.1, "valor": 4}, "b": {"min": -1.5, "max": 1.5, "passo": 0.01, "valor": 1},
                        "meta": [{"stat": "sqrRel", "op": "<=", "valor": 1.1}], "solucao": SOL_COM},
            "esperarMeta": True,
            "resposta": {"tipo": "escolha", "pergunta": P(f"A melhor reta é quase plana (R² = {virg(R2_K, 2)}). O que os resíduos mostram?", f"The best line is almost flat (R² = {R2_K:.2f}). What do the residuals show?"), "opcoes": [
                op("Nada: espalhados ao acaso, então a hora não importa, e a contagem de visitas é a mesma do amanhecer ao fim da tarde ||+, and the number of visits is the same from dawn to the end of the day", "Nothing: scattered at random, so the hour doesn't matter, e a contagem de visitas é a mesma do amanhecer ao fim da tarde ||+, and the number of visits is the same from dawn to the end of the day", False, "Olhe de novo: nas pontas todos os pontos estão abaixo da reta, e no meio todos acima.", "Look again: at the ends every point is below the line, and in the middle every point is above."),
                op("Um padrão: abaixo da reta nas pontas, acima no meio. A relação é curva (pico no meio da manhã)", "A pattern: below the line at the ends, above in the middle. The relationship is curved (a mid-morning peak)", True, "Isso: R² ≈ 0 só diz que uma **reta** não serve. Os resíduos revelam a curva.", "Right: R² ≈ 0 only says a **line** doesn't fit. The residuals reveal the curve."),
                op("Que os dados estão errados", "That the data are wrong", False, "Os dados estão bem; o modelo reto é que não combina com eles.", "The data are fine; it's the straight model that doesn't match them.")]},
            "pistas": [P("Comece com a inclinação perto de zero e ajuste a altura com o intercepto.", "Start with the slope near zero and set the height with the intercept."),
                       P("Depois, olhe para que lado ficam os traços ocre em cada parte do gráfico.", "Then see which way the ochre segments go in each part of the chart."),
                       P(f"Exemplo resolvido: intercepto ≈ {virg(SOL_COM['a'], 1)} e inclinação ≈ {virg(SOL_COM['b'], 2)}; resíduos −4,4 e −4,8 nas pontas, +3,0 no meio: curva em forma de morro.", f"Worked example: intercept ≈ {SOL_COM['a']} and slope ≈ {SOL_COM['b']}; residuals −4.4 and −4.8 at the ends, +3.0 in the middle: a hill-shaped curve.")],
            "regra": P("Antes de confiar numa reta, olhe os resíduos: padrão neles = modelo errado. R² ≈ 0 não prova falta de relação.", "Before trusting a line, look at the residuals: a pattern in them = wrong model. R² ≈ 0 doesn't prove there's no relationship."),
        },
        {
            "quem": "finch",
            "pergunta": [P("Finch ajustou um modelo com dois preditores: **massa (g) = 5 + 0,3·asa (mm) + 0,8·idade (anos)**. Qual a massa prevista para uma ave com **asa de 60 mm** e **3 anos**?", "Finch fitted a model with two predictors: **mass (g) = 5 + 0.3·wing (mm) + 0.8·age (years)**. What's the predicted mass for a bird with a **60 mm wing** that is **3 years** old?")],
            "resposta": {"tipo": "numero", "valor": 25.4, "tol": 0.05, "casas": 1, "unidade": P("g", "g"),
                         "erros": [{"valor": 23, "fb": P("Faltou a parte da idade: + 0,8 × 3.", "The age part is missing: + 0.8 × 3.")},
                                   {"valor": 20.4, "fb": P("Faltou o intercepto (5).", "The intercept (5) is missing.")}]},
            "pistas": [P("Substitua asa = 60 e idade = 3.", "Substitute wing = 60 and age = 3."), P("0,3 × 60 = 18 e 0,8 × 3 = 2,4.", "0.3 × 60 = 18 and 0.8 × 3 = 2.4."),
                       P("Exemplo resolvido: 5 + 18 + 2,4 = **25,4 g**.", "Worked example: 5 + 18 + 2.4 = **25.4 g**.")],
            "regra": P("Regressão múltipla prevê somando a contribuição de cada preditor: ŷ = a + b₁x₁ + b₂x₂.", "Multiple regression predicts by adding each predictor's contribution: ŷ = a + b₁x₁ + b₂x₂."),
        },
        {
            "quem": "atlas",
            "pergunta": [P("Só com a asa, a inclinação era **0,5 g/mm**. Com a idade no modelo, caiu para **0,3**. Atlas pergunta: “então qual número eu uso, e o que ele quer dizer?”", "With wing alone, the slope was **0.5 g/mm**. With age in the model, it fell to **0.3**. Atlas asks: “so which number do I use, and what does it mean?”")],
            "previsao": {"pergunta": P("Por que o coeficiente da asa mudou quando a idade entrou?", "Why did the wing coefficient change when age came in?"),
                         "opcoes": [P("Erro de conta", "A calculation error"), P("Porque idade está ligada à asa e à massa", "Because age is linked to both wing and mass")], "certa": 1,
                         "explica": P("Aves mais velhas têm asa maior e pesam mais. Sem a idade, a asa “levava o crédito” da idade.", "Older birds have bigger wings and weigh more. Without age, the wing “took the credit” for age.")},
            "resposta": {"tipo": "escolha", "opcoes": [
                op("0,3: entre aves da mesma idade, cada mm de asa vem com 0,3 g a mais, em média", "0.3: among birds of the same age, each mm of wing comes with 0.3 g more, on average", True, "Isso: é a associação ajustada pela idade. Ainda é associação; não prova que esticar a asa engorda a ave.", "Right: it's the association adjusted for age. It's still an association; it doesn't prove stretching the wing fattens the bird."),
                op("0,3: cada mm de asa **causa** 0,3 g a mais", "0.3: each mm of wing **causes** 0.3 g more", False, "Ajustar por uma variável não transforma associação em causa: podem faltar outras no modelo.", "Adjusting for one variable doesn't turn association into causation: others may be missing from the model."),
                op("0,5, porque é o maior", "0.5, because it's bigger", False, "O 0,5 mistura o efeito da asa com o da idade.", "The 0.5 mixes the wing's effect with age's.")]},
            "pistas": [P("Leia o 0,3 com a frase “mantendo a idade fixa”.", "Read the 0.3 with the phrase “holding age fixed”."), P("Ajustado ≠ causal.", "Adjusted ≠ causal."),
                       P("Exemplo resolvido: “Entre aves da mesma idade, +1 mm de asa ↔ +0,3 g em média.” O 0,5 incluía a idade escondida.", "Worked example: “Among birds of the same age, +1 mm wing ↔ +0.3 g on average.” The 0.5 included hidden age.")],
            "regra": P("Coeficiente na regressão múltipla = associação mantendo os outros preditores fixos. Continua sendo associação.", "A coefficient in multiple regression = association holding the other predictors fixed. It's still association."),
        },
    ],
    "transferencia": {
        "quem": "tilia",
        "pergunta": [P("Tília modelou se um ninho tem filhotes (sim/não) com uma **regressão logística**: log-chance = −2 + 0,1·temperatura. Num dia de **30 °C**, a log-chance é 1. Qual a **probabilidade** de ter filhotes? Use p = 1 ÷ (1 + e^(−log-chance)), com e ≈ 2,718.",
                       "Tília modelled whether a nest has chicks (yes/no) with a **logistic regression**: log-odds = −2 + 0.1·temperature. On a **30 °C** day, the log-odds is 1. What's the **probability** of chicks? Use p = 1 ÷ (1 + e^(−log-odds)), with e ≈ 2.718.")],
        "resposta": {"tipo": "numero", "valor": round(P_LOG, 2), "tol": 0.01, "casas": 2,
                     "erros": [{"valor": 1, "fb": P("1 é a log-chance, não a probabilidade. Passe pela fórmula.", "1 is the log-odds, not the probability. Put it through the formula.")},
                               {"valor": 0.27, "fb": P("0,27 seria com log-chance −1. Aqui e^(−1) ≈ 0,368, então p = 1 ÷ 1,368.", "0.27 would be for log-odds −1. Here e^(−1) ≈ 0.368, so p = 1 ÷ 1.368.")}]},
        "pistas": [P("e^(−1) = 1 ÷ 2,718 ≈ 0,368.", "e^(−1) = 1 ÷ 2.718 ≈ 0.368."), P("1 + 0,368 = 1,368.", "1 + 0.368 = 1.368."),
                   P("Exemplo resolvido: p = 1 ÷ 1,368 ≈ **0,73**: uns 73% de chance de ter filhotes a 30 °C.", "Worked example: p = 1 ÷ 1.368 ≈ **0.73**: about a 73% chance of chicks at 30 °C.")],
        "regra": P("Logística: log-chance = a + b·x; probabilidade = 1 ÷ (1 + e^(−log-chance)). Log-chance 0 ↔ 50%.", "Logistic: log-odds = a + b·x; probability = 1 ÷ (1 + e^(−log-odds)). Log-odds 0 ↔ 50%."),
    },
    "revisao": [{"quem": "finch", "pergunta": P("Para a massa de UMA ave nova (não a média), que intervalo usar?", "For the mass of ONE new bird (not the mean), which interval should you use?"),
                 "resposta": {"tipo": "escolha", "opcoes": [
                     op("Intervalo de predição, mais largo", "Prediction interval, wider", True, "Isso: um caso individual varia mais que a média.", "Right: an individual case varies more than the mean."),
                     op("Intervalo de confiança da média, mais estreito", "Confidence interval for the mean, narrower", False, "Esse é para a média de todas as aves com aquelas medidas, não para uma ave.", "That one is for the mean of all birds with those measurements, not one bird.")]}},
                {"quem": "atlas", "pergunta": P("Um modelo tem comprimento da asa em mm e também em cm. Que problema aparece?", "A model has wing length in mm and also in cm. What problem shows up?"),
                 "resposta": {"tipo": "escolha", "opcoes": [
                     op("Multicolinearidade: o modelo não separa um do outro", "Multicollinearity: the model can't separate one from the other", True, "Isso: são a mesma informação; os coeficientes ficam instáveis.", "Right: they're the same information; the coefficients become unstable."),
                     op("Nenhum: mais variáveis é sempre melhor para o modelo", "None: having more variables is always better for the model", False, "Preditores redundantes atrapalham a leitura dos coeficientes.", "Redundant predictors get in the way of reading the coefficients.")]}}],
    "diario": P("Olhe os resíduos: padrão = modelo errado; R² ≈ 0 não prova falta de relação. Regressão múltipla: cada coeficiente é a associação mantendo os outros fixos (não é causa). Multicolinearidade = preditores redundantes. Caso novo → intervalo de predição. Sim/não → logística: p = 1/(1 + e^(−log-chance)).",
                "Look at the residuals: a pattern = wrong model; R² ≈ 0 doesn't prove no relationship. Multiple regression: each coefficient is the association holding the others fixed (not causation). Multicollinearity = redundant predictors. A new case → prediction interval. Yes/no → logistic: p = 1/(1 + e^(−log-odds))."),
}


# ===================================================================================================
# MUNDO 14 · EXPERIMENT DESIGN
# ===================================================================================================
P_DESEQ = 1 - (math.comb(12, 6) ** 2 + 2 * math.comb(12, 5) * math.comb(12, 7)) / math.comb(24, 12)  # ≈ 0,22

conselho = {
    "id": "a-decisao-do-conselho", "mundo": "14", "quem": "atlas",
    "titulo": P("A decisão do conselho", "The council's decision"),
    "seo": {"slug": "desenho-de-experimentos",
            "titulo": P("Desenho de experimentos: randomização, controle, blocos e pseudorreplicação (aula grátis)", "Experimental design: randomization, control, blocking and pseudoreplication (free lesson)"),
            "descricao": P("Planeje um experimento em 24 parcelas: sorteie o tratamento, compare sorteio simples e em blocos, descubra qual é a unidade experimental e evite a pseudorreplicação.",
                           "Plan an experiment on 24 plots: randomly assign the treatment, compare simple and blocked randomization, find the experimental unit and avoid pseudoreplication.")},
    "abertura": P("O conselho quer testar um novo manejo do capim em **24 parcelas**: 12 no bosque e 12 no campo. Um conselheiro já sugeriu: “põe o manejo nas parcelas mais bonitas, que é onde vai dar certo”. Atlas chama você para desenhar o experimento antes que alguém estrague a resposta.",
                  "The council wants to test a new grass management practice on **24 plots**: 12 in the woods and 12 in the field. One councillor has already suggested: “put the treatment on the nicest plots, that's where it'll work”. Atlas calls you in to design the experiment before someone ruins the answer."),
    "licao": {
        "ideia": [P("Um experimento compara **tratamento** e **controle** em unidades que recebem um ou outro **por sorteio**. A **randomização** espalha ao acaso tudo o que não medimos, e é isso que permite falar em causa.",
                    "An experiment compares **treatment** and **control** on units that get one or the other **by random draw**. **Randomization** spreads everything we didn't measure at random, and that's what lets us talk about cause."),
                  P("Se as unidades diferem muito num fator conhecido (habitat), sorteie **dentro de cada bloco**: metade de cada habitat recebe o tratamento. E conte certo: a **unidade experimental** é o que recebeu o sorteio (a parcela). Medir a mesma parcela 5 vezes não cria 5 parcelas: isso é **pseudorreplicação**.",
                    "If units differ a lot on a known factor (habitat), randomize **within each block**: half of each habitat gets the treatment. And count right: the **experimental unit** is what got randomized (the plot). Measuring the same plot 5 times doesn't create 5 plots: that's **pseudoreplication**.")],
        "termos": [
            termo("Randomização", "Randomization", "Decidir por sorteio quem recebe o tratamento, para que diferenças escondidas se espalhem ao acaso.", "Deciding by random draw who gets the treatment, so hidden differences spread at random.",
                  "Ensaios de vacina sorteiam quem toma a vacina.", "Vaccine trials randomly assign who gets the vaccine.", "Sortear 12 das 24 parcelas para o manejo.", "Randomly picking 12 of the 24 plots for the treatment."),
            termo("Bloco", "Block", "Grupo de unidades parecidas; o sorteio é feito dentro de cada um.", "A group of similar units; the random draw is done within each one.",
                  "Sortear tratamento dentro de cada escola.", "Randomizing treatment within each school.", "Bosque e campo como blocos.", "Woods and field as blocks."),
            termo("Unidade experimental", "Experimental unit", "A menor unidade que recebe o tratamento de forma independente. É ela que conta como n.", "The smallest unit that independently receives the treatment. It's what counts as n.",
                  "Turmas sorteadas: a turma é a unidade, não o aluno.", "Randomized classes: the class is the unit, not the student.", "A parcela, não cada medição.", "The plot, not each measurement."),
            termo("Pseudorreplicação", "Pseudoreplication", "Tratar medições repetidas da mesma unidade como se fossem unidades independentes.", "Treating repeated measurements of the same unit as if they were independent units.",
                  "Pesar a mesma pessoa 10 vezes e dizer n = 10.", "Weighing the same person 10 times and saying n = 10.", "5 medições × 24 parcelas ≠ 120 parcelas.", "5 measurements × 24 plots ≠ 120 plots."),
        ],
        "exemplo": {
            "contexto": P("Uma escola testa um método de leitura em 8 turmas (4 de manhã, 4 à tarde), com 30 alunos cada.", "A school tests a reading method in 8 classes (4 morning, 4 afternoon), with 30 students each."),
            "passos": [P("Unidade experimental: a **turma** (o método é aplicado à turma inteira), então n = 8, não 240.", "Experimental unit: the **class** (the method is applied to the whole class), so n = 8, not 240."),
                       P("Bloco: turno. Sorteie 2 turmas da manhã e 2 da tarde para o método novo.", "Block: shift. Randomly pick 2 morning and 2 afternoon classes for the new method."),
                       P("Controle: as outras 4 seguem o método antigo, avaliadas pela mesma prova.", "Control: the other 4 keep the old method, assessed by the same test."),
                       P("Análise decidida antes de ver os resultados: comparar as médias das turmas, dentro de cada turno.", "Analysis decided before seeing results: compare class means, within each shift.")],
            "conclusao": P("Sorteio + controle + blocos + unidade certa = comparação justa e conclusão causal.", "Random draw + control + blocks + right unit = a fair comparison and a causal conclusion."),
        },
        "confira": {
            "pergunta": P("Por que não deixar o conselheiro escolher as parcelas do manejo?", "Why not let the councillor choose the treatment plots?"),
            "opcoes": [op("Porque ele pode escolher parcelas que já iam melhor, e o efeito do manejo se mistura com isso", "Because he might pick plots that would do better anyway, and the treatment's effect gets mixed with that", True, "Isso: escolha a dedo cria confundimento; o sorteio evita.", "Right: hand-picking creates confounding; the random draw prevents it."),
                       op("Não tem problema, desde que ele seja honesto, conheça bem a reserva e explique por escrito os motivos de cada escolha ||+, knows the reserve well and explains in writing the reasons for each choice", "No problem, as long as he's honest, conheça bem a reserva e explique por escrito os motivos de cada escolha ||+, knows the reserve well and explains in writing the reasons for each choice", False, "Mesmo sem má-fé, o olho escolhe parcelas diferentes das outras.", "Even without bad faith, the eye picks plots that differ from the rest.")],
        },
    },
    "etapas": [
        {
            "quem": "atlas",
            "pergunta": [P("Metade das 24 parcelas recebe o manejo (T); a outra metade é controle (C). Faça **10 sorteios simples** (12 quaisquer das 24) e **1 sorteio em blocos** (6 no bosque e 6 no campo). Repare quantas vezes o sorteio simples deixa um habitat com tratamento demais.",
                           "Half of the 24 plots get the treatment (T); the other half are control (C). Run **10 simple draws** (any 12 of 24) and **1 blocked draw** (6 in the woods and 6 in the field). Notice how often the simple draw leaves one habitat with too much treatment.")],
            "previsao": {"pergunta": P("Em sorteios simples, com que frequência um habitat fica com 8 ou mais tratadas (ou 4 ou menos)?", "In simple draws, how often does one habitat end up with 8 or more treated plots (or 4 or fewer)?"),
                         "opcoes": [P("Quase nunca", "Almost never"), P("Em uns 2 de cada 10 sorteios", "In about 2 of every 10 draws"), P("Na metade das vezes", "Half the time")], "certa": 1,
                         "explica": P(f"A conta exata dá uns {round(P_DESEQ * 100)}%: o acaso às vezes desequilibra. O bloco elimina esse risco num fator que já sabemos que importa.", f"The exact calculation gives about {round(P_DESEQ * 100)}%: chance sometimes unbalances. The block removes that risk for a factor we already know matters.")},
            "bancada": {"tipo": "alocar", "habitats": [{"id": "bosque", "texto": P("Bosque", "Woods"), "n": 12}, {"id": "campo", "texto": P("Campo", "Field"), "n": 12}],
                        "tratamento": P("novo manejo", "new management"), "controle": P("manejo de sempre", "usual management"), "semente": 141, "meta": {"simples": 10, "blocos": 1}},
            "esperarMeta": True,
            "resposta": {"tipo": "escolha", "pergunta": P("O que o sorteio em blocos garante que o simples não garante?", "What does the blocked draw guarantee that the simple one doesn't?"), "opcoes": [
                op("Que o manejo vai funcionar", "That the treatment will work", False, "Nenhum desenho garante o resultado; garante uma comparação justa.", "No design guarantees the result; it guarantees a fair comparison."),
                op("Que bosque e campo tenham sempre 6 tratadas e 6 controles, então o habitat não se mistura com o manejo", "That woods and field always have 6 treated and 6 controls, so habitat doesn't get mixed up with the treatment", True, "Isso: o bloco equilibra o fator conhecido, e o sorteio dentro dele cuida do resto.", "Right: the block balances the known factor, and the draw within it takes care of the rest."),
                op("Que não precisa de grupo controle", "That no control group is needed", False, "O controle continua indispensável: são 12 C.", "The control is still essential: there are 12 C.")]},
            "pistas": [P("Clique 10 vezes em “Sorteio simples” e leia o painel de desequilíbrio.", "Click “Simple draw” 10 times and read the imbalance panel."),
                       P("Depois, um “Sorteio em blocos”: conte os T em cada habitat.", "Then one “Blocked draw”: count the T's in each habitat."),
                       P("Exemplo resolvido: uns 2 dos 10 sorteios simples saem com 8 × 4 ou pior; em blocos, sempre 6 × 6.", "Worked example: about 2 of the 10 simple draws come out 8 × 4 or worse; blocked, always 6 × 6.")],
            "regra": P("Fator que importa e é conhecido → bloco. Dentro do bloco → sorteio. Sempre com grupo controle.", "A known factor that matters → block. Within the block → random draw. Always with a control group."),
        },
        {
            "quem": "bruma",
            "pergunta": [P("O plano de Bruma: medir a altura do capim em **5 pontos de cada uma das 24 parcelas** (120 medições). Para a análise do manejo, qual é o **n** (número de unidades experimentais)?",
                           "Bruma's plan: measure grass height at **5 points in each of the 24 plots** (120 measurements). For analysing the treatment, what is **n** (the number of experimental units)?")],
            "resposta": {"tipo": "numero", "valor": 24, "tol": 0, "casas": 0, "unidade": P("parcelas", "plots"),
                         "erros": [{"valor": 120, "fb": P("120 são medições, não parcelas. Os 5 pontos da mesma parcela receberam o mesmo sorteio: contar 120 é pseudorreplicação.", "120 are measurements, not plots. The 5 points in the same plot got the same draw: counting 120 is pseudoreplication.")},
                                   {"valor": 12, "fb": P("12 é cada grupo. O total de unidades sorteadas é 24.", "12 is each group. The total number of randomized units is 24.")},
                                   {"valor": 5, "fb": P("5 são os pontos por parcela, não as unidades.", "5 are the points per plot, not the units.")}]},
            "pistas": [P("O que recebeu o sorteio: a parcela ou o ponto?", "What got the random draw: the plot or the point?"),
                       P("Os 5 pontos de uma parcela compartilham solo, sol e tratamento.", "The 5 points in a plot share soil, sun and treatment."),
                       P("Exemplo resolvido: n = **24** parcelas. Os 5 pontos viram uma média por parcela (ou entram num modelo que sabe que são da mesma parcela).", "Worked example: n = **24** plots. The 5 points become one mean per plot (or go into a model that knows they're from the same plot).")],
            "regra": P("n = unidades que receberam o tratamento de forma independente. Medições repetidas da mesma unidade não aumentam n.", "n = units that independently received the treatment. Repeated measurements of the same unit don't increase n."),
        },
        {
            "quem": "atlas",
            "pergunta": [P("Antes da coleta, Atlas pede o **plano de análise por escrito**. Por que decidir a análise antes de ver os dados?", "Before data collection, Atlas asks for the **analysis plan in writing**. Why decide the analysis before seeing the data?")],
            "resposta": {"tipo": "escolha", "opcoes": [
                op("Para não escolher, depois, o teste ou o recorte que dá o resultado mais bonito", "So as not to pick, afterwards, the test or subset that gives the nicest result", True, "Isso: com muitas análises possíveis, alguma dá p < 0,05 por acaso. O plano prévio protege a conclusão.", "Right: with many possible analyses, one will give p < 0.05 by chance. A prior plan protects the conclusion."),
                op("Só por burocracia", "Just bureaucracy", False, "É proteção contra alarmes falsos: escolher a análise vendo os dados infla o erro tipo I.", "It's protection against false alarms: choosing the analysis while looking at the data inflates type I error."),
                op("Porque depois da coleta já não dá mais para calcular nem comparar os grupos com o mesmo teste", "Because after the collection the groups can no longer be calculated or compared with that same test", False, "Dá para calcular; o problema é a liberdade de escolher o que convém.", "It can be calculated; the problem is the freedom to pick what suits you.")]},
            "pistas": [P("Lembre do Mundo 11: 20 testes a 5% dão, em média, 1 falso positivo.", "Remember World 11: 20 tests at 5% give, on average, 1 false positive."),
                       P("Escolher depois = testar várias vezes em silêncio.", "Choosing afterwards = testing many times in silence."),
                       P("Exemplo resolvido: o plano diz “altura média por parcela, manejo × controle, dentro de cada habitat, α = 0,05”. Assim ninguém troca de teste quando o primeiro não agrada.", "Worked example: the plan says “mean height per plot, treatment × control, within each habitat, α = 0.05”. That way nobody switches tests when the first one disappoints.")],
            "regra": P("Desfecho, unidade e análise decididos antes da coleta (pré-registro).", "Outcome, unit and analysis decided before data collection (pre-registration)."),
        },
    ],
    "transferencia": {
        "quem": "tilia",
        "pergunta": [P("Tília quer testar **dois fatores** ao mesmo tempo: manejo (novo × antigo) e adubo (com × sem), em todas as combinações. Com as 24 parcelas divididas igualmente, quantas parcelas ficam em **cada combinação**?",
                       "Tília wants to test **two factors** at once: management (new × old) and fertiliser (with × without), in every combination. With the 24 plots split evenly, how many plots go in **each combination**?")],
        "resposta": {"tipo": "numero", "valor": 6, "tol": 0, "casas": 0, "unidade": P("parcelas", "plots"),
                     "erros": [{"valor": 12, "fb": P("12 seria com um fator só (2 grupos). Dois fatores com 2 níveis dão 2 × 2 = 4 combinações.", "12 would be with one factor (2 groups). Two factors with 2 levels give 2 × 2 = 4 combinations.")},
                               {"valor": 4, "fb": P("4 é o número de combinações. A pergunta é quantas parcelas em cada.", "4 is the number of combinations. The question is how many plots in each.")}]},
        "pistas": [P("Combinações: novo+adubo, novo sem, antigo+adubo, antigo sem.", "Combinations: new+fertiliser, new without, old+fertiliser, old without."), P("24 ÷ 4.", "24 ÷ 4."),
                   P("Exemplo resolvido: 2 × 2 = 4 combinações; 24 ÷ 4 = **6** parcelas em cada. O desenho fatorial ainda mostra se um fator muda o efeito do outro (interação).", "Worked example: 2 × 2 = 4 combinations; 24 ÷ 4 = **6** plots in each. The factorial design also shows whether one factor changes the other's effect (interaction).")],
        "regra": P("Fatorial: todas as combinações de níveis; testa os dois fatores e a interação no mesmo experimento.", "Factorial: every combination of levels; tests both factors and the interaction in the same experiment."),
    },
    "revisao": [{"quem": "atlas", "pergunta": P("Um estudo sorteou 4 lagoas para receber peixes e mediu 50 girinos em cada uma. Qual é a unidade experimental?", "A study randomly assigned 4 ponds to get fish and measured 50 tadpoles in each. What is the experimental unit?"),
                 "resposta": {"tipo": "escolha", "opcoes": [
                     op("A lagoa", "The pond", True, "Isso: o tratamento foi sorteado por lagoa.", "Right: the treatment was randomized by pond."),
                     op("O girino", "The tadpole", False, "Os girinos da mesma lagoa compartilham o tratamento: contar 200 é pseudorreplicação.", "Tadpoles in the same pond share the treatment: counting 200 is pseudoreplication.")]}},
                {"quem": "atlas", "pergunta": P("30 parcelas, 3 medições em cada. Quantas unidades experimentais?", "30 plots, 3 measurements in each. How many experimental units?"),
                 "resposta": {"tipo": "numero", "valor": 30, "tol": 0, "casas": 0}}],
    "diario": P("Experimento: tratamento × controle, por sorteio (randomização → causa). Fator conhecido que importa → bloco, sorteio dentro dele. n = unidades sorteadas; medições repetidas não contam (pseudorreplicação). Análise decidida antes. Fatorial: todas as combinações.",
                "Experiment: treatment × control, by random draw (randomization → cause). A known factor that matters → block, randomize within it. n = randomized units; repeated measurements don't count (pseudoreplication). Analysis decided beforehand. Factorial: every combination."),
}

# --------------------------------------------------------------------------------------------------
N_PODER = next(n for n in range(4, 200) if poder_z(0.8, n) >= 0.8)  # 25

confundidos = {
    "id": "a-chuva-que-confunde", "mundo": "14", "quem": "tilia",
    "titulo": P("A chuva que confunde", "The rain that confounds"),
    "seo": {"slug": "causalidade-e-confundimento",
            "titulo": P("Correlação não é causalidade: confundimento, estudos observacionais e tamanho de amostra (aula grátis)", "Correlation isn't causation: confounding, observational studies and sample size (free lesson)"),
            "descricao": P("Descubra como uma variável escondida cria uma associação enganosa, quando dá para falar em causa e como planejar o número de unidades de um experimento com uma simulação de poder.",
                           "Discover how a hidden variable creates a misleading association, when you can talk about cause and how to plan the number of units in an experiment with a power simulation.")},
    "abertura": P("A associação dos ninhos artificiais comemora: onde há caixas-ninho, há **mais filhotes**. Tília lembra um detalhe: as caixas foram instaladas primeiro nas áreas **mais úmidas**, onde já havia mais insetos. Será que as caixas funcionam, ou foi a chuva?",
                  "The nest-box association is celebrating: where there are nest boxes, there are **more chicks**. Tília remembers a detail: the boxes were installed first in the **wettest** areas, where there were already more insects. Do the boxes work, or was it the rain?"),
    "licao": {
        "ideia": [P("Num **estudo observacional**, apenas olhamos quem já tinha ou não tinha algo. Uma **variável de confundimento** influencia ao mesmo tempo a “exposição” e o desfecho, e cria uma associação mesmo sem causa.",
                    "In an **observational study**, we only look at who already had something or not. A **confounding variable** influences both the “exposure” and the outcome, and creates an association even without a cause."),
                  P("Ajustar pelo confundidor ajuda, mas só pelos que você mediu. O caminho mais forte para causa é o **experimento randomizado**: o sorteio equilibra até o que ninguém imaginou. E antes de rodar, calcule **quantas unidades** são necessárias para ter boa chance de ver o efeito (poder).",
                    "Adjusting for the confounder helps, but only for those you measured. The strongest path to cause is the **randomized experiment**: the random draw balances even what nobody imagined. And before running it, work out **how many units** are needed for a good chance of seeing the effect (power).")],
        "termos": [
            termo("Estudo observacional", "Observational study", "Os grupos já existiam; o pesquisador só observa e compara.", "The groups already existed; the researcher only observes and compares.",
                  "Comparar quem toma café com quem não toma.", "Comparing coffee drinkers with non-drinkers.", "Áreas que já tinham caixas-ninho.", "Areas that already had nest boxes."),
            termo("Confundimento", "Confounding", "Quando uma terceira variável ligada à exposição e ao desfecho mistura os efeitos.", "When a third variable linked to both the exposure and the outcome mixes up the effects.",
                  "Sorvete e afogamentos sobem juntos no verão.", "Ice cream and drownings rise together in summer.", "Umidade → caixas e → insetos/filhotes.", "Humidity → boxes and → insects/chicks."),
            termo("Causalidade", "Causation", "Mudar X muda Y. Exige descartar acaso, viés e confundimento; o experimento randomizado é a prova mais direta.", "Changing X changes Y. It requires ruling out chance, bias and confounding; the randomized experiment is the most direct proof.",
                  "Ensaio clínico de um remédio.", "A drug's clinical trial.", "Sortear quais áreas recebem caixas.", "Randomly choosing which areas get boxes."),
            termo("Tamanho de amostra planejado", "Planned sample size", "Quantas unidades usar para ter poder suficiente (ex.: 80%) para o efeito que importa.", "How many units to use for enough power (e.g. 80%) for the effect that matters.",
                  "Pesquisas definem n antes de ir a campo.", "Surveys set n before going into the field.", f"{N_PODER} áreas por grupo para efeito de 0,8 desvio padrão.", f"{N_PODER} areas per group for an effect of 0.8 standard deviations."),
        ],
        "exemplo": {
            "contexto": P("Cidades com mais livrarias têm mais casos de gripe registrados.", "Cities with more bookshops have more recorded flu cases."),
            "passos": [P("Associação real nos dados.", "A real association in the data."),
                       P("Confundidor: **tamanho da população**. Cidade grande tem mais livrarias e mais gente para pegar gripe.", "Confounder: **population size**. A big city has more bookshops and more people to catch flu."),
                       P("Ajustando (casos por mil habitantes), a associação some.", "Adjusting (cases per thousand people), the association disappears."),
                       P("Fechar livrarias não reduziria a gripe: não era causa.", "Closing bookshops wouldn't reduce flu: it wasn't a cause.")],
            "conclusao": P("Antes de dizer “X causa Y”, pergunte: o que mais pode mover X e Y juntos?", "Before saying “X causes Y”, ask: what else could move X and Y together?"),
        },
        "confira": {
            "pergunta": P("Qual desenho permite a conclusão causal mais forte sobre as caixas-ninho?", "Which design allows the strongest causal conclusion about the nest boxes?"),
            "opcoes": [op("Comparar áreas que já têm caixas com áreas sem", "Comparing areas that already have boxes with areas without", False, "Isso é observacional: a umidade continua misturada.", "That's observational: humidity stays mixed in."),
                       op("Sortear quais áreas recebem caixas e comparar", "Randomly choosing which areas get boxes and comparing", True, "Isso: o sorteio equilibra umidade e o resto.", "Right: the random draw balances humidity and everything else.")],
        },
    },
    "etapas": [
        {
            "quem": "tilia",
            "pergunta": [P("Dados de 40 áreas: com caixas, **média de 6,1 filhotes**; sem caixas, **4,2**. Mas as áreas com caixas são, em média, bem mais úmidas, e umidade traz insetos. O que dá para concluir?",
                           "Data from 40 areas: with boxes, **an average of 6.1 chicks**; without boxes, **4.2**. But areas with boxes are, on average, much wetter, and humidity brings insects. What can you conclude?")],
            "previsao": {"pergunta": P("A diferença de 1,9 filhote é o efeito das caixas?", "Is the 1.9-chick difference the effect of the boxes?"),
                         "opcoes": [P("Sim, é o efeito: as médias são bem diferentes", "Yes, it's the effect: the means are very different"), P("Não dá para saber: a umidade está misturada", "Can't tell: humidity is mixed in")], "certa": 1,
                         "explica": P("Parte (ou toda) a diferença pode vir da umidade. O desenho observacional não separa as duas coisas.", "Part (or all) of the difference may come from humidity. The observational design doesn't separate the two.")},
            "resposta": {"tipo": "escolha", "opcoes": [
                op("As caixas causam 1,9 filhote a mais", "The boxes cause 1.9 more chicks", False, "A umidade influencia onde as caixas foram postas e quantos filhotes há: é confundidora.", "Humidity influences where boxes were placed and how many chicks there are: it's a confounder."),
                op("Há associação, mas a umidade pode explicar parte ou toda ela; não dá para afirmar causa", "There's an association, but humidity may explain some or all of it; you can't claim cause", True, "Isso: associação sim, causa não comprovada.", "Right: association yes, cause not proven."),
                op("As caixas não fazem diferença nenhuma", "The boxes make no difference at all", False, "Também não dá para afirmar isso: o efeito pode existir, só está misturado.", "You can't claim that either: the effect may exist, it's just mixed in.")]},
            "pistas": [P("Pergunte: a umidade mexe nas caixas? E nos filhotes?", "Ask: does humidity affect the boxes? And the chicks?"), P("Se mexe nos dois, é confundidora.", "If it affects both, it's a confounder."),
                       P("Exemplo resolvido: umidade → mais caixas (instaladas ali primeiro) e umidade → mais insetos → mais filhotes. A diferença de 1,9 mistura as duas coisas.", "Worked example: humidity → more boxes (installed there first) and humidity → more insects → more chicks. The 1.9 difference mixes both.")],
            "regra": P("Confundidor: ligado à exposição e ao desfecho. Em estudo observacional, associação ≠ causa.", "Confounder: linked to the exposure and the outcome. In an observational study, association ≠ cause."),
        },
        {
            "quem": "atlas",
            "pergunta": [P("Atlas aprova um experimento: sortear áreas para receber caixas. O efeito que importa é de **0,8 desvio padrão**. Ajuste o **número de áreas por grupo** até o poder chegar a **80%** e simule 100 estudos para conferir.",
                           "Atlas approves an experiment: randomly choose areas to get boxes. The effect that matters is **0.8 standard deviations**. Adjust the **number of areas per group** until power reaches **80%** and simulate 100 studies to check.")],
            "previsao": {"pergunta": P("Com um efeito grande (0,8), o n necessário será…", "With a large effect (0.8), the n needed will be…"),
                         "opcoes": [P("maior que no Mundo 11 (64 com efeito 0,5)", "larger than in World 11 (64 with effect 0.5)"), P("bem menor que 64", "much smaller than 64")], "certa": 1,
                         "explica": P(f"Efeito maior é mais fácil de ver: uns {N_PODER} por grupo bastam.", f"A bigger effect is easier to see: about {N_PODER} per group is enough.")},
            "bancada": {"tipo": "poder", "efeito": {"min": 0.8, "max": 0.8, "passo": 0.1, "valor": 0.8}, "n": {"min": 4, "max": 60, "passo": 1, "valor": 8}, "semente": 142,
                        "meta": [{"stat": "poder", "op": ">=", "valor": 0.8}, {"stat": "estudos", "op": ">=", "valor": 100}], "solucao": {"n": N_PODER}},
            "resposta": {"tipo": "meta"},
            "pistas": [P("Suba n aos poucos e olhe “Poder”.", "Raise n step by step and watch “Power”."), P("Quando passar de 0,8, rode “+ 100 estudos”.", "Once it passes 0.8, run “+ 100 studies”."),
                       P(f"Exemplo resolvido: **n = {N_PODER}** áreas por grupo dá poder ≈ {virg(poder_z(0.8, N_PODER), 2)}.", f"Worked example: **n = {N_PODER}** areas per group gives power ≈ {poder_z(0.8, N_PODER):.2f}.")],
            "concluir": P(f"Plano: {N_PODER} áreas com caixa e {N_PODER} sem, por sorteio. Com menos, o estudo arrisca dizer “não funciona” só por falta de dados.", f"Plan: {N_PODER} areas with boxes and {N_PODER} without, by random draw. With fewer, the study risks saying “it doesn't work” just from lack of data."),
            "regra": P("Planeje n antes: efeito relevante, α e poder (80%) definem quantas unidades.", "Plan n beforehand: the relevant effect, α and power (80%) set how many units."),
        },
        {
            "quem": "finch",
            "pergunta": [P("Finch lê três manchetes. Qual delas **pode** usar a palavra “causa”?", "Finch reads three headlines. Which one **may** use the word “cause”?")],
            "resposta": {"tipo": "escolha", "opcoes": [
                op("“Quem mora perto da mata vive mais”: comparação de bairros", "“People who live near the forest live longer”: a comparison of neighbourhoods", False, "Observacional: renda, idade e muito mais diferem entre bairros.", "Observational: income, age and much more differ between neighbourhoods."),
                op("“Caixas-ninho aumentam filhotes”: 50 áreas sorteadas para receber ou não caixas", "“Nest boxes increase chicks”: 50 areas randomly assigned to get boxes or not", True, "Isso: sorteio + controle permitem falar em causa (com a incerteza do intervalo).", "Right: random draw + control allow talking about cause (with the interval's uncertainty)."),
                op("“Aves que comem mais sementes têm asas maiores”: medição de 200 aves de cinco espécies", "“Birds that eat more seeds have bigger wings”: measurements of 200 birds from five species", False, "Associação observada; pode haver idade, espécie ou outro fator por trás.", "An observed association; age, species or another factor may be behind it.")]},
            "pistas": [P("Procure qual estudo sorteou quem recebe o quê.", "Look for which study randomly assigned who gets what."), P("Só o sorteio equilibra o que não foi medido.", "Only the random draw balances what wasn't measured."),
                       P("Exemplo resolvido: só a manchete das caixas vem de experimento randomizado. As outras deveriam dizer “está associado a”.", "Worked example: only the nest-box headline comes from a randomized experiment. The others should say “is associated with”.")],
            "regra": P("“Causa” exige experimento randomizado (ou argumentos muito fortes). Observacional → “associado a”.", "“Cause” needs a randomized experiment (or very strong arguments). Observational → “associated with”."),
        },
    ],
    "transferencia": {
        "quem": "bruma",
        "pergunta": [P("Bruma separa as áreas por umidade. **Nas úmidas**: com caixa, 7,0 filhotes; sem caixa, 6,8. **Nas secas**: com caixa, 3,6; sem caixa, 3,4. Dentro de cada tipo de área, qual a diferença média com caixa − sem caixa?",
                       "Bruma splits the areas by humidity. **In wet ones**: with a box, 7.0 chicks; without, 6.8. **In dry ones**: with a box, 3.6; without, 3.4. Within each type of area, what's the average difference with box − without?")],
        "resposta": {"tipo": "numero", "valor": 0.2, "tol": 0.01, "casas": 1, "unidade": P("filhote", "chick"),
                     "erros": [{"valor": 1.9, "fb": P("1,9 era a diferença geral, misturada com a umidade. Compare dentro de cada tipo de área.", "1.9 was the overall difference, mixed with humidity. Compare within each type of area.")}]},
        "pistas": [P("Úmidas: 7,0 − 6,8.", "Wet: 7.0 − 6.8."), P("Secas: 3,6 − 3,4.", "Dry: 3.6 − 3.4."),
                   P("Exemplo resolvido: **0,2** nas duas. Quase toda a diferença de 1,9 era da umidade; o efeito ajustado das caixas é pequeno.", "Worked example: **0.2** in both. Almost all of the 1.9 difference came from humidity; the boxes' adjusted effect is small.")],
        "regra": P("Comparar dentro de grupos do confundidor (estratificar) separa o efeito dele, mas só dos confundidores medidos.", "Comparing within groups of the confounder (stratifying) separates its effect, but only for measured confounders."),
    },
    "revisao": [{"quem": "tilia", "pergunta": P("Vendas de guarda-chuva e acidentes de trânsito sobem juntos. Qual a explicação mais provável?", "Umbrella sales and traffic accidents rise together. What's the most likely explanation?"),
                 "resposta": {"tipo": "escolha", "opcoes": [
                     op("Chuva: confundidora das duas", "Rain: a confounder of both", True, "Isso: a chuva move as duas.", "Right: rain moves both."),
                     op("Guarda-chuvas causam acidentes", "Umbrellas cause accidents", False, "Associação não é causa; procure o que move as duas.", "Association isn't cause; look for what moves both.")]}},
                {"quem": "atlas", "pergunta": P("Um estudo com poder de 30% não achou efeito. O que dizer?", "A study with 30% power found no effect. What should you say?"),
                 "resposta": {"tipo": "escolha", "opcoes": [
                     op("Inconclusivo: tinha pouca chance de ver o efeito mesmo se ele existisse", "Inconclusive: it had little chance of seeing the effect even if it existed", True, "Isso: ausência de evidência não é evidência de ausência.", "Right: absence of evidence isn't evidence of absence."),
                     op("Prova que não há efeito: se houvesse, o estudo teria encontrado, grande ou pequeno", "Proof there's no effect: if there were one, the study would have found it, large or small", False, "Com 30% de poder, 70% dos estudos perderiam um efeito real.", "With 30% power, 70% of studies would miss a real effect.")]}}],
    "diario": P("Observacional: associação, com risco de confundimento (algo que move exposição e desfecho). Estratificar/ajustar ajuda só pelo que foi medido. Causa → experimento randomizado com controle. Planeje n pelo poder (efeito relevante, α, 80%).",
                "Observational: association, with a risk of confounding (something that moves exposure and outcome). Stratifying/adjusting only helps for what was measured. Cause → randomized experiment with control. Plan n by power (relevant effect, α, 80%)."),
}


# ===================================================================================================
# MUNDO 15 · BAYES
# ===================================================================================================
PREV, SENS, FP = 0.02, 0.9, 0.05
P_POS = PREV * SENS + (1 - PREV) * FP          # 0,067
P_D_POS = PREV * SENS / P_POS                    # ≈ 0,27
P_D_POS2 = P_D_POS * SENS / (P_D_POS * SENS + (1 - P_D_POS) * FP)  # ≈ 0,87
P_LAGOA = 0.3 * SENS / (0.3 * SENS + 0.7 * FP)   # ≈ 0,885

fungo = {
    "id": "o-teste-do-fungo", "mundo": "15", "quem": "finch",
    "titulo": P("O teste do fungo", "The fungus test"),
    "seo": {"slug": "teorema-de-bayes",
            "titulo": P("Teorema de Bayes com árvore de probabilidades: falso positivo e taxa de base (aula grátis)", "Bayes' theorem with a probability tree: false positives and base rates (free lesson)"),
            "descricao": P("Entenda por que um teste 90% sensível pode dar positivo e ainda assim a chance de doença ser baixa: árvore de probabilidades, taxa de base, P(A|B) × P(B|A) e atualização com um segundo teste.",
                           "Understand why a 90%-sensitive test can come back positive and the chance of disease still be low: probability trees, base rates, P(A|B) × P(B|A) and updating with a second test.")},
    "abertura": P("Um fungo ameaça as rãs do riacho. Ele é raro (**2% das rãs**), e o laboratório tem um teste que acerta **90% das infectadas** mas dá **falso positivo em 5% das sadias**. A primeira rã testada deu positivo. O conselho quer saber: ela está doente?",
                  "A fungus threatens the stream's frogs. It's rare (**2% of frogs**), and the lab has a test that catches **90% of infected frogs** but gives a **false positive in 5% of healthy ones**. The first frog tested came back positive. The council wants to know: is she sick?"),
    "licao": {
        "ideia": [P("**Bayes** responde à pergunta ao contrário: sabemos P(positivo | doente), mas queremos **P(doente | positivo)**. A conta: entre todos os positivos, que fração vem de doentes de verdade?",
                    "**Bayes** answers the question the other way round: we know P(positive | sick), but we want **P(sick | positive)**. The calculation: among all positives, what share comes from truly sick frogs?"),
                  P("P(doente | +) = P(doente) × P(+ | doente) ÷ P(+). Quando a doença é rara, os falsos positivos das muitas sadias superam os verdadeiros positivos das poucas doentes. Por isso a **taxa de base** (a **priori**) pesa tanto. Um segundo teste usa o resultado do primeiro como nova priori.",
                    "P(sick | +) = P(sick) × P(+ | sick) ÷ P(+). When the disease is rare, false positives from the many healthy frogs outnumber true positives from the few sick ones. That's why the **base rate** (the **prior**) matters so much. A second test uses the first result as the new prior.")],
        "termos": [
            termo("Probabilidade condicional", "Conditional probability", "Chance de A sabendo que B aconteceu: P(A | B). Em geral, P(A | B) ≠ P(B | A).", "The chance of A given that B happened: P(A | B). In general, P(A | B) ≠ P(B | A).",
                  "P(molhado | choveu) é alta; P(choveu | molhado) depende do irrigador.", "P(wet | rained) is high; P(rained | wet) depends on the sprinkler.", "P(+ | doente) = 0,9, mas P(doente | +) ≈ 0,27.", "P(+ | sick) = 0.9, but P(sick | +) ≈ 0.27."),
            termo("Taxa de base (priori)", "Base rate (prior)", "A chance antes de ver a evidência nova.", "The chance before seeing the new evidence.",
                  "Quantas pessoas têm a doença na população.", "How many people have the disease in the population.", "2% das rãs infectadas.", "2% of frogs infected."),
            termo("Verossimilhança", "Likelihood", "A chance da evidência em cada hipótese: P(+ | doente) e P(+ | sadia).", "The chance of the evidence under each hypothesis: P(+ | sick) and P(+ | healthy).",
                  "Quão comum é tosse com e sem gripe.", "How common a cough is with and without flu.", "0,9 nas doentes, 0,05 nas sadias.", "0.9 in sick frogs, 0.05 in healthy ones."),
            termo("Posteriori", "Posterior", "A chance atualizada depois da evidência: priori combinada com a verossimilhança.", "The updated chance after the evidence: prior combined with the likelihood.",
                  "Depois do exame, a chance que o médico recalcula.", "After the test, the chance the doctor recalculates.", "27% depois de um positivo.", "27% after one positive."),
        ],
        "exemplo": {
            "contexto": P("Numa cidade, 1% das pessoas tem uma doença. O exame detecta 99% dos doentes e dá falso positivo em 2% dos sadios. Pense em 10.000 pessoas.", "In a town, 1% of people have a disease. The test detects 99% of the sick and gives a false positive in 2% of the healthy. Think of 10,000 people."),
            "passos": [P("Doentes: 100 → **99 positivos**. Sadios: 9.900 → **198 positivos** falsos.", "Sick: 100 → **99 positives**. Healthy: 9,900 → **198 false positives**."),
                       P("Total de positivos: 99 + 198 = 297.", "Total positives: 99 + 198 = 297."),
                       P("P(doente | +) = 99 ÷ 297 ≈ **0,33**.", "P(sick | +) = 99 ÷ 297 ≈ **0.33**."),
                       P("Mesmo com um exame ótimo, 2 em cada 3 positivos são falsos, porque a doença é rara.", "Even with a great test, 2 in every 3 positives are false, because the disease is rare.")],
            "conclusao": P("Contar em frequências (de 10.000) deixa Bayes intuitivo: positivos verdadeiros ÷ todos os positivos.", "Counting in frequencies (out of 10,000) makes Bayes intuitive: true positives ÷ all positives."),
        },
        "confira": {
            "pergunta": P("“O teste acerta 90% das doentes.” Isso é…", "“The test catches 90% of sick frogs.” That's…"),
            "opcoes": [op("P(+ | doente)", "P(+ | sick)", True, "Isso: é a sensibilidade. A pergunta do conselho é a outra direção.", "Right: it's the sensitivity. The council's question is the other direction."),
                       op("P(doente | +)", "P(sick | +)", False, "Esse é o que queremos descobrir, e é bem diferente.", "That's what we want to find out, and it's quite different.")],
        },
    },
    "etapas": [
        {
            "quem": "finch",
            "pergunta": [P("Monte a árvore: primeiro, rã infectada (2%) ou sadia (98%); depois, o resultado do teste. **Marque os dois caminhos que terminam em positivo**.", "Build the tree: first, infected frog (2%) or healthy (98%); then the test result. **Mark the two paths that end in a positive**.")],
            "bancada": {"tipo": "arvore", "raiz": P("rã testada", "frog tested"), "evento": P("dar positivo", "testing positive"), "meta": {"folhas": ["0-0", "1-0"]},
                        "ramos": [{"texto": P("infectada", "infected"), "p": PREV, "filhos": [{"texto": P("positivo", "positive"), "p": SENS}, {"texto": P("negativo", "negative"), "p": round(1 - SENS, 2)}]},
                                  {"texto": P("sadia", "healthy"), "p": 1 - PREV, "filhos": [{"texto": P("positivo", "positive"), "p": FP}, {"texto": P("negativo", "negative"), "p": 1 - FP}]}]},
            "esperarMeta": True,
            "resposta": {"tipo": "numero", "valor": round(P_POS, 3), "tol": 0.001, "casas": 3,
                         "pergunta": P("Qual a probabilidade de uma rã qualquer **dar positivo**?", "What's the probability that any frog **tests positive**?"),
                         "erros": [{"valor": 0.018, "fb": P("0,018 são só os positivos verdadeiros. Some os falsos positivos das sadias (0,98 × 0,05).", "0.018 is only the true positives. Add the false positives from healthy frogs (0.98 × 0.05).")},
                                   {"valor": 0.95, "fb": P("Some os dois caminhos que terminam em positivo, multiplicando os galhos.", "Add the two paths ending in positive, multiplying along the branches.")}]},
            "pistas": [P("Caminho 1: 0,02 × 0,9.", "Path 1: 0.02 × 0.9."), P("Caminho 2: 0,98 × 0,05.", "Path 2: 0.98 × 0.05."),
                       P("Exemplo resolvido: 0,018 + 0,049 = **0,067**. Uns 6,7% das rãs dão positivo.", "Worked example: 0.018 + 0.049 = **0.067**. About 6.7% of frogs test positive.")],
            "regra": P("Probabilidade total: some todos os caminhos que levam à evidência.", "Total probability: add up every path that leads to the evidence."),
        },
        {
            "quem": "finch",
            "pergunta": [P("Agora a pergunta do conselho: a rã deu positivo. Qual a probabilidade de ela estar **infectada**?", "Now the council's question: the frog tested positive. What's the probability she's **infected**?")],
            "previsao": {"pergunta": P("O teste acerta 90% das infectadas. A chance de a rã positiva estar infectada é…", "The test catches 90% of infected frogs. The chance the positive frog is infected is…"),
                         "opcoes": [P("uns 90%", "about 90%"), P("bem menos que 50%", "well under 50%"), P("uns 50%", "about 50%")], "certa": 1,
                         "explica": P("Dos 6,7% de positivos, só 1,8% são infectadas de verdade: cerca de 27%. A raridade do fungo manda.", "Of the 6.7% positives, only 1.8% are truly infected: about 27%. The fungus's rarity rules.")},
            "resposta": {"tipo": "numero", "valor": round(P_D_POS, 2), "tol": 0.005, "casas": 2,
                         "erros": [{"valor": 0.9, "fb": P("0,9 é P(+ | infectada). Você quer P(infectada | +): positivos verdadeiros ÷ todos os positivos.", "0.9 is P(+ | infected). You want P(infected | +): true positives ÷ all positives.")},
                                   {"valor": 0.018, "fb": P("0,018 é P(infectada E positivo). Divida por P(+) = 0,067.", "0.018 is P(infected AND positive). Divide by P(+) = 0.067.")}]},
            "pistas": [P("Positivos verdadeiros = 0,018.", "True positives = 0.018."), P("Todos os positivos = 0,067.", "All positives = 0.067."),
                       P("Exemplo resolvido: 0,018 ÷ 0,067 ≈ **0,27**. Em 1.000 rãs: 18 positivos verdadeiros e 49 falsos.", "Worked example: 0.018 ÷ 0.067 ≈ **0.27**. In 1,000 frogs: 18 true positives and 49 false ones.")],
            "concluir": P("Com doença rara, a maioria dos positivos é falsa. O conselho não deve isolar a lagoa só com um teste.", "With a rare disease, most positives are false. The council shouldn't quarantine the pond on one test alone."),
            "regra": P("P(doente | +) = P(doente)·P(+ | doente) ÷ P(+). Não confunda com P(+ | doente).", "P(sick | +) = P(sick)·P(+ | sick) ÷ P(+). Don't confuse it with P(+ | sick)."),
        },
        {
            "quem": "atlas",
            "pergunta": [P("Atlas manda repetir o teste na mesma rã, e dá **positivo de novo**. A priori agora é a posteriori do primeiro teste (≈ 0,27). O que acontece com a chance de infecção?", "Atlas orders the test repeated on the same frog, and it's **positive again**. The prior now is the first test's posterior (≈ 0.27). What happens to the chance of infection?")],
            "resposta": {"tipo": "escolha", "opcoes": [
                op("Fica em 27%: o teste é o mesmo, então a segunda resposta não traz nada de novo", "Stays at 27%: it's the same test, so the second answer brings nothing new to us", False, "A evidência nova atualiza a crença: a priori mudou de 2% para 27%.", "New evidence updates the belief: the prior changed from 2% to 27%."),
                op(f"Sobe para uns {round(P_D_POS2 * 100)}%: a posteriori do primeiro vira a priori do segundo", f"Rises to about {round(P_D_POS2 * 100)}%: the first posterior becomes the second's prior", True, "Isso: 0,27 × 0,9 ÷ (0,27 × 0,9 + 0,73 × 0,05) ≈ 0,87 (supondo erros independentes entre testes).", "Right: 0.27 × 0.9 ÷ (0.27 × 0.9 + 0.73 × 0.05) ≈ 0.87 (assuming independent errors between tests)."),
                op("Vira 100%", "Becomes 100%", False, "Dois positivos aumentam muito a chance, mas falsos positivos duplos ainda são possíveis.", "Two positives raise the chance a lot, but double false positives are still possible.")]},
            "pistas": [P("Use 0,27 no lugar de 0,02.", "Use 0.27 in place of 0.02."), P("Positivos verdadeiros: 0,27 × 0,9; falsos: 0,73 × 0,05.", "True positives: 0.27 × 0.9; false: 0.73 × 0.05."),
                       P("Exemplo resolvido: 0,243 ÷ (0,243 + 0,0365) ≈ **0,87**.", "Worked example: 0.243 ÷ (0.243 + 0.0365) ≈ **0.87**.")],
            "regra": P("Bayes em sequência: a posteriori de hoje é a priori de amanhã.", "Bayes in sequence: today's posterior is tomorrow's prior."),
        },
    ],
    "transferencia": {
        "quem": "tilia",
        "pergunta": [P("Numa lagoa onde o fungo já se espalhou, **30%** das rãs estão infectadas. Com o mesmo teste (90% de acerto nas infectadas, 5% de falso positivo), qual a chance de uma rã **positiva** estar infectada?", "In a pond where the fungus has already spread, **30%** of frogs are infected. With the same test (90% hits in infected frogs, 5% false positives), what's the chance a **positive** frog is infected?")],
        "resposta": {"tipo": "numero", "valor": round(P_LAGOA, 2), "tol": 0.005, "casas": 2,
                     "erros": [{"valor": round(P_D_POS, 2), "fb": P("0,27 era com 2% de infecção. Aqui a priori é 0,3.", "0.27 was with 2% infection. Here the prior is 0.3.")}, {"valor": 0.9, "fb": P("0,9 é P(+ | infectada) de novo.", "0.9 is P(+ | infected) again.")}]},
        "pistas": [P("Positivos verdadeiros: 0,3 × 0,9 = 0,27.", "True positives: 0.3 × 0.9 = 0.27."), P("Falsos: 0,7 × 0,05 = 0,035.", "False: 0.7 × 0.05 = 0.035."),
                   P("Exemplo resolvido: 0,27 ÷ 0,305 ≈ **0,89**. O mesmo teste vale muito mais onde a doença é comum.", "Worked example: 0.27 ÷ 0.305 ≈ **0.89**. The same test is worth much more where the disease is common.")],
        "regra": P("O mesmo teste dá posterioris diferentes conforme a taxa de base.", "The same test gives different posteriors depending on the base rate."),
    },
    "revisao": [{"quem": "finch", "pergunta": P("P(choveu | chão molhado) é igual a P(chão molhado | choveu)?", "Is P(rained | wet ground) equal to P(wet ground | rained)?"),
                 "resposta": {"tipo": "escolha", "opcoes": [
                     op("Não: as condicionais invertidas costumam ser bem diferentes", "No: reversed conditionals are usually quite different", True, "Isso: o chão molha por outras razões também.", "Right: the ground gets wet for other reasons too."),
                     op("Sim, é a mesma coisa: só muda a ordem em que as palavras são ditas", "Yes, it's the same thing: only the order of the words changes", False, "É o erro clássico que Bayes corrige.", "It's the classic error Bayes corrects.")]}},
                {"quem": "finch", "pergunta": P("Priori 0,1; P(+ | doente) = 0,8; P(+ | sadio) = 0,1. Qual P(doente | +)?", "Prior 0.1; P(+ | sick) = 0.8; P(+ | healthy) = 0.1. What's P(sick | +)?"),
                 "resposta": {"tipo": "numero", "valor": round(0.08 / 0.17, 2), "tol": 0.005, "casas": 2}}],
    "diario": P("Bayes: P(H | E) = P(H)·P(E | H) ÷ P(E), com P(E) = soma dos caminhos. Pense em frequências (de 1.000). Taxa de base baixa → muitos falsos positivos. P(A | B) ≠ P(B | A). A posteriori vira a priori da próxima evidência.",
                "Bayes: P(H | E) = P(H)·P(E | H) ÷ P(E), with P(E) = sum of paths. Think in frequencies (out of 1,000). Low base rate → many false positives. P(A | B) ≠ P(B | A). The posterior becomes the prior for the next evidence."),
}

# --------------------------------------------------------------------------------------------------
PRIORIS = [{"id": "uniforme", "texto": P("sem opinião", "no opinion"), "a": 1, "b": 1},
           {"id": "otimista", "texto": P("otimista (~90%)", "optimistic (~90%)"), "a": 18, "b": 2},
           {"id": "cetica", "texto": P("cética (~30%)", "sceptical (~30%)"), "a": 3, "b": 7}]
LOTES = [{"s": 7, "f": 3, "texto": P("1ª semana: **7** ovos eclodiram, **3** não", "Week 1: **7** eggs hatched, **3** didn't")},
         {"s": 14, "f": 6, "texto": P("2ª semana: **14** eclodiram, **6** não", "Week 2: **14** hatched, **6** didn't")},
         {"s": 21, "f": 9, "texto": P("3ª semana: **21** eclodiram, **9** não", "Week 3: **21** hatched, **9** didn't")}]
S_TOT, F_TOT = sum(l["s"] for l in LOTES), sum(l["f"] for l in LOTES)  # 42 e 18
MEDIA_UNIF = (1 + S_TOT) / (2 + S_TOT + F_TOT)

eclodir = {
    "id": "a-chance-de-eclodir", "mundo": "15", "quem": "tilia",
    "titulo": P("A chance de eclodir", "The chance of hatching"),
    "seo": {"slug": "estatistica-bayesiana-priori-e-posteriori",
            "titulo": P("Estatística bayesiana: priori, posteriori e intervalo de credibilidade com a Beta (aula grátis)", "Bayesian statistics: prior, posterior and credible interval with the Beta (free lesson)"),
            "descricao": P("Atualize uma estimativa de proporção juntando dados aos poucos, compare prioris otimista, cética e neutra, veja quando a priori pesa e quando os dados dominam, e leia um intervalo de credibilidade.",
                           "Update a proportion estimate by adding data bit by bit, compare optimistic, sceptical and neutral priors, see when the prior matters and when the data dominate, and read a credible interval.")},
    "abertura": P("Tília acompanha os ovos de um ninhal reconstruído. Três conselheiros chegam com palpites diferentes sobre a taxa de eclosão: um não tem opinião, outro aposta em uns 90%, outro desconfia de uns 30%. Em vez de discutir, Tília propõe: “vamos juntar os dados semana a semana e ver como cada palpite muda”.",
                  "Tília follows the eggs in a rebuilt heronry. Three councillors arrive with different guesses about the hatch rate: one has no opinion, another bets on about 90%, another suspects about 30%. Instead of arguing, Tília suggests: “let's add the data week by week and see how each guess changes”."),
    "licao": {
        "ideia": [P("Na estatística **bayesiana**, o parâmetro (a taxa de eclosão) tem uma distribuição de **plausibilidade**. A **priori** é o que se pensava antes; os dados entram pela **verossimilhança**; o resultado é a **posteriori**.",
                    "In **Bayesian** statistics, the parameter (the hatch rate) has a **plausibility** distribution. The **prior** is what was believed before; the data come in through the **likelihood**; the result is the **posterior**."),
                  P("Para proporções, uma priori **Beta(a; b)** funciona como “a sucessos e b fracassos imaginários”. Com s sucessos e f fracassos, a posteriori é **Beta(a + s; b + f)**, com média (a + s) ÷ (a + b + s + f). Com poucos dados, a priori pesa; com muitos, os dados dominam. O **intervalo de credibilidade** de 95% diz onde a taxa está com 95% de probabilidade, **dado o modelo e a priori**.",
                    "For proportions, a **Beta(a; b)** prior works like “a imaginary successes and b imaginary failures”. With s successes and f failures, the posterior is **Beta(a + s; b + f)**, with mean (a + s) ÷ (a + b + s + f). With little data, the prior matters; with a lot, the data dominate. The 95% **credible interval** says where the rate lies with 95% probability, **given the model and the prior**.")],
        "termos": [
            termo("Priori", "Prior", "A distribuição de plausibilidade do parâmetro antes dos dados.", "The parameter's plausibility distribution before the data.",
                  "O palpite do médico antes do exame.", "The doctor's hunch before the test.", "Beta(18; 2): “acho que uns 90% eclodem”.", "Beta(18; 2): “I think about 90% hatch”."),
            termo("Posteriori", "Posterior", "A distribuição atualizada: priori combinada com os dados.", "The updated distribution: prior combined with the data.",
                  "A previsão do tempo revista com o radar.", "The forecast revised with the radar.", "Beta(1 + 42; 1 + 18) depois de 60 ovos.", "Beta(1 + 42; 1 + 18) after 60 eggs."),
            termo("Intervalo de credibilidade", "Credible interval", "Faixa que contém o parâmetro com a probabilidade dita, segundo a posteriori.", "A range containing the parameter with the stated probability, according to the posterior.",
                  "“95% de chance de a taxa estar entre…”", "“95% chance the rate is between…”", "Faixa verde da bancada.", "The bench's green band."),
            termo("Sensibilidade à priori", "Prior sensitivity", "Conferir se a conclusão muda muito com prioris diferentes e razoáveis.", "Checking whether the conclusion changes much with different reasonable priors.",
                  "Pedir a opinião de três médicos.", "Asking three doctors' opinions.", "Neutra, otimista e cética depois de 60 ovos.", "Neutral, optimistic and sceptical after 60 eggs."),
        ],
        "exemplo": {
            "contexto": P("Priori Beta(2; 2) para a taxa de germinação (palpite morno, centro 0,5). Das 10 sementes, 8 germinaram.", "Beta(2; 2) prior for the germination rate (a lukewarm guess, centred on 0.5). Of 10 seeds, 8 germinated."),
            "passos": [P("Posteriori: Beta(2 + 8; 2 + 2) = **Beta(10; 4)**.", "Posterior: Beta(2 + 8; 2 + 2) = **Beta(10; 4)**."),
                       P("Média: 10 ÷ 14 ≈ **0,71** (os dados sozinhos diziam 0,8; a priori puxou um pouco para 0,5).", "Mean: 10 ÷ 14 ≈ **0.71** (the data alone said 0.8; the prior pulled a little towards 0.5)."),
                       P("Com 100 sementes e 80 germinadas, a posteriori seria Beta(82; 22), média ≈ 0,79: a priori quase some.", "With 100 seeds and 80 germinated, the posterior would be Beta(82; 22), mean ≈ 0.79: the prior almost disappears.")],
            "conclusao": P("Priori = dados imaginários; quanto mais dados reais, menos ela pesa.", "Prior = imaginary data; the more real data, the less it weighs."),
        },
        "confira": {
            "pergunta": P("Com pouquíssimos dados, a posteriori fica…", "With very little data, the posterior is…"),
            "opcoes": [op("perto da priori", "close to the prior", True, "Isso: poucos dados mudam pouco a crença.", "Right: little data changes the belief little."),
                       op("igual aos dados, ignorando a priori", "equal to the data, ignoring the prior", False, "Isso só acontece com muitos dados (ou com priori neutra).", "That only happens with lots of data (or a neutral prior).")],
        },
    },
    "etapas": [
        {
            "quem": "tilia",
            "pergunta": [P("Comece com a priori **sem opinião** (Beta(1; 1), todas as taxas igualmente plausíveis). Junte os **três lotes** de dados e leia a **média da posteriori**.", "Start with the **no opinion** prior (Beta(1; 1), every rate equally plausible). Add the **three batches** of data and read the **posterior mean**.")],
            "previsao": {"pergunta": P("Com a priori neutra e 42 de 60 ovos eclodidos, a posteriori vai ficar em volta de…", "With the neutral prior and 42 of 60 eggs hatched, the posterior will sit around…"),
                         "opcoes": [P("0,5", "0.5"), P("0,7", "0.7"), P("0,9", "0.9")], "certa": 1,
                         "explica": P("A priori neutra vale só 2 ovos imaginários; os 60 reais mandam: 43 ÷ 62 ≈ 0,69.", "The neutral prior is worth only 2 imaginary eggs; the 60 real ones rule: 43 ÷ 62 ≈ 0.69.")},
            "bancada": {"tipo": "bayes", "prioris": PRIORIS, "lotes": LOTES, "eixoX": P("taxa de eclosão", "hatch rate"), "meta": {"prioris": ["uniforme"]}},
            "esperarMeta": True,
            "resposta": {"tipo": "numero", "valor": round(MEDIA_UNIF, 2), "tol": 0.005, "casas": 2,
                         "pergunta": P("Qual a média da posteriori com a priori sem opinião e todos os dados?", "What is the posterior mean with the no-opinion prior and all the data?"),
                         "erros": [{"valor": 0.7, "fb": P("0,70 são os dados sozinhos (42 ÷ 60). A priori Beta(1; 1) soma 1 sucesso e 1 fracasso imaginários.", "0.70 is the data alone (42 ÷ 60). The Beta(1; 1) prior adds 1 imaginary success and 1 imaginary failure.")}]},
            "pistas": [P("Clique três vezes em “Juntar o próximo lote de dados”.", "Click “Add the next batch of data” three times."), P("Posteriori: Beta(1 + 42; 1 + 18).", "Posterior: Beta(1 + 42; 1 + 18)."),
                       P(f"Exemplo resolvido: média = 43 ÷ 62 ≈ **{virg(MEDIA_UNIF, 2)}**.", f"Worked example: mean = 43 ÷ 62 ≈ **{MEDIA_UNIF:.2f}**.")],
            "regra": P("Beta(a; b) + s sucessos e f fracassos → Beta(a + s; b + f); média = (a + s) ÷ (a + b + s + f).", "Beta(a; b) + s successes and f failures → Beta(a + s; b + f); mean = (a + s) ÷ (a + b + s + f)."),
        },
        {
            "quem": "atlas",
            "pergunta": [P("Agora troque para a priori **otimista** e depois para a **cética**, com todos os dados. Atlas quer saber se a opinião inicial de cada conselheiro ainda faz muita diferença. Experimente também **tirar os dados** e juntar só o primeiro lote.",
                           "Now switch to the **optimistic** prior and then the **sceptical** one, with all the data. Atlas wants to know whether each councillor's starting opinion still makes a big difference. Also try **removing the data** and adding only the first batch.")],
            "bancada": {"tipo": "bayes", "prioris": PRIORIS, "lotes": LOTES, "eixoX": P("taxa de eclosão", "hatch rate"), "meta": {"prioris": ["otimista", "cetica"]}},
            "esperarMeta": True,
            "resposta": {"tipo": "escolha", "pergunta": P("O que você conta para o conselho?", "What do you tell the council?"), "opcoes": [
                op("Com 10 ovos as prioris ainda pesam; com 60, as posterioris se aproximam muito (de ~0,64 a ~0,75), embora as prioris fossem de 0,3 a 0,9", "With 10 eggs the priors still matter; with 60, the posteriors get much closer (from ~0.64 to ~0.75), although the priors ran from 0.3 to 0.9", True, "Isso: os dados vão vencendo as opiniões. Relatar as três é uma análise de sensibilidade honesta.", "Right: the data gradually win over the opinions. Reporting all three is an honest sensitivity analysis."),
                op("A priori decide tudo: cada um fica com sua opinião", "The prior decides everything: everyone keeps their opinion", False, "Compare as médias com todos os dados: a distância entre elas caiu muito.", "Compare the means with all the data: the gap between them shrank a lot."),
                op("A priori não importa nunca", "The prior never matters", False, "Com só o primeiro lote, a otimista e a cética dão posterioris bem diferentes.", "With only the first batch, the optimistic and sceptical priors give quite different posteriors.")]},
            "pistas": [P("Com todos os dados, clique em “otimista” e depois em “cética”; leia a média da posteriori.", "With all the data, click “optimistic” and then “sceptical”; read the posterior mean."),
                       P("Depois tire os dados, junte só um lote e compare de novo.", "Then remove the data, add only one batch and compare again."),
                       P("Exemplo resolvido: com 60 ovos, otimista → 60 ÷ 80 = 0,75; cética → 45 ÷ 70 ≈ 0,64; neutra ≈ 0,69. Com só 10 ovos: otimista 25 ÷ 30 ≈ 0,83 e cética 10 ÷ 20 = 0,50.", "Worked example: with 60 eggs, optimistic → 60 ÷ 80 = 0.75; sceptical → 45 ÷ 70 ≈ 0.64; neutral ≈ 0.69. With only 10 eggs: optimistic 25 ÷ 30 ≈ 0.83 and sceptical 10 ÷ 20 = 0.50.")],
            "regra": P("Teste a sensibilidade: relate a posteriori com prioris diferentes e razoáveis. Mais dados → menos dependência da priori.", "Test sensitivity: report the posterior with different reasonable priors. More data → less dependence on the prior."),
        },
        {
            "quem": "tilia",
            "pergunta": [P("Em outro ninhal, Tília usou a priori **Beta(2; 2)** e viu **8 de 10** ovos eclodirem. Qual a **média da posteriori**?", "In another heronry, Tília used a **Beta(2; 2)** prior and saw **8 of 10** eggs hatch. What's the **posterior mean**?")],
            "resposta": {"tipo": "numero", "valor": round(10 / 14, 2), "tol": 0.005, "casas": 2,
                         "erros": [{"valor": 0.8, "fb": P("0,8 são os dados sozinhos. Some a priori: Beta(2 + 8; 2 + 2).", "0.8 is the data alone. Add the prior: Beta(2 + 8; 2 + 2).")}, {"valor": 0.5, "fb": P("0,5 é o centro da priori; os dados puxam para cima.", "0.5 is the prior's centre; the data pull it up.")}]},
            "pistas": [P("Posteriori: Beta(2 + 8; 2 + 2) = Beta(10; 4).", "Posterior: Beta(2 + 8; 2 + 2) = Beta(10; 4)."), P("Média = a ÷ (a + b).", "Mean = a ÷ (a + b)."),
                       P("Exemplo resolvido: 10 ÷ 14 ≈ **0,71**.", "Worked example: 10 ÷ 14 ≈ **0.71**.")],
            "regra": P("Média da posteriori fica entre o centro da priori e a proporção dos dados.", "The posterior mean lies between the prior's centre and the data's proportion."),
        },
    ],
    "transferencia": {
        "quem": "atlas",
        "pergunta": [P("O relatório diz: “taxa de eclosão: intervalo de credibilidade de 95% de 0,57 a 0,80 (priori neutra)”. Qual leitura é correta?", "The report says: “hatch rate: 95% credible interval from 0.57 to 0.80 (neutral prior)”. Which reading is correct?")],
        "resposta": {"tipo": "escolha", "opcoes": [
            op("Dado o modelo, a priori e os dados, há 95% de probabilidade de a taxa estar entre 0,57 e 0,80", "Given the model, the prior and the data, there's a 95% probability the rate is between 0.57 and 0.80", True, "Isso: no bayesiano, a probabilidade é sobre o parâmetro, condicionada às escolhas feitas.", "Right: in the Bayesian view, the probability is about the parameter, conditional on the choices made."),
            op("95% dos ovos eclodem entre 0,57 e 0,80", "95% of eggs hatch between 0.57 and 0.80", False, "O intervalo é para a taxa, não para ovos individuais.", "The interval is for the rate, not individual eggs."),
            op("Se repetirmos o estudo, 95% das taxas observadas cairão aí, qualquer que seja a priori escolhida para começar ||+, whatever prior you chose to start from", "If we repeat the study, 95% of observed rates will fall there, qualquer que seja a priori escolhida para começar ||+, whatever prior you chose to start from", False, "Essa é outra ideia (cobertura de longo prazo, frequentista) e nem ela diz isso exatamente.", "That's a different idea (long-run, frequentist coverage), and not even it says exactly that.")]},
        "pistas": [P("Credibilidade fala da posteriori.", "Credibility talks about the posterior."), P("Ela depende da priori escolhida.", "It depends on the chosen prior."),
                   P("Exemplo resolvido: “95% de probabilidade de a taxa estar entre 0,57 e 0,80, com a priori neutra” é a leitura direta, e a priori precisa vir junto.", "Worked example: “95% probability the rate is between 0.57 and 0.80, with the neutral prior” is the direct reading, and the prior must come with it.")],
        "regra": P("Intervalo de credibilidade: probabilidade sobre o parâmetro, sempre informando a priori.", "Credible interval: a probability about the parameter, always stating the prior."),
    },
    "revisao": [{"quem": "tilia", "pergunta": P("Duas prioris bem diferentes levam a posterioris quase iguais. O que isso indica?", "Two very different priors lead to almost equal posteriors. What does that indicate?"),
                 "resposta": {"tipo": "escolha", "opcoes": [
                     op("Que há dados suficientes: a conclusão é robusta à priori", "That there's enough data: the conclusion is robust to the prior", True, "Isso.", "Right."),
                     op("Que a conta está errada, porque prioris diferentes não podem concordar", "That the calculation is wrong, because different priors can't agree", False, "É o esperado quando os dados são muitos.", "It's what you expect when there's lots of data.")]}},
                {"quem": "tilia", "pergunta": P("Priori Beta(1; 1), 3 sucessos e 1 fracasso. Qual a média da posteriori?", "Beta(1; 1) prior, 3 successes and 1 failure. What's the posterior mean?"),
                 "resposta": {"tipo": "numero", "valor": round(4 / 6, 2), "tol": 0.005, "casas": 2}}],
    "diario": P("Bayesiano: priori × verossimilhança → posteriori. Proporção: Beta(a; b) + (s, f) → Beta(a + s; b + f), média (a + s)/(a + b + s + f). Poucos dados → priori pesa; muitos → dados dominam. Relate a priori e teste a sensibilidade. Credibilidade 95% = probabilidade sobre o parâmetro.",
                "Bayesian: prior × likelihood → posterior. Proportion: Beta(a; b) + (s, f) → Beta(a + s; b + f), mean (a + s)/(a + b + s + f). Little data → prior matters; lots → data dominate. State the prior and test sensitivity. 95% credibility = a probability about the parameter."),
}


# ===================================================================================================
# MUNDO 16 · EVIDENCE
# ===================================================================================================
ESTUDOS = [
    {"id": "a", "nome": P("Estudo A (riacho norte)", "Study A (north stream)"), "est": 1.2, "ep": 0.5, "nota": P("parcelas sorteadas, 40 parcelas", "randomized plots, 40 plots")},
    {"id": "b", "nome": P("Estudo B (várzea)", "Study B (floodplain)"), "est": 0.8, "ep": 0.4, "nota": P("parcelas sorteadas, 60 parcelas", "randomized plots, 60 plots")},
    {"id": "c", "nome": P("Estudo C (fazenda vizinha)", "Study C (neighbouring farm)"), "est": 3.5, "ep": 0.6, "nota": P("sem grupo controle; o dono escolheu os trechos mais bonitos", "no control group; the owner picked the nicest stretches")},
    {"id": "d", "nome": P("Estudo D (riacho sul)", "Study D (south stream)"), "est": 1.0, "ep": 0.7, "nota": P("parcelas sorteadas, 20 parcelas", "randomized plots, 20 plots")},
    {"id": "e", "nome": P("Estudo E (nascente)", "Study E (spring)"), "est": 0.4, "ep": 0.9, "nota": P("parcelas sorteadas, 12 parcelas", "randomized plots, 12 plots")},
]


def combinar(es):
    w = [1 / e["ep"] ** 2 for e in es]
    est = sum(e["est"] * wi for e, wi in zip(es, w)) / sum(w)
    return est, math.sqrt(1 / sum(w))


EST_TODOS, _ = combinar(ESTUDOS)
EST_BONS, EP_BONS = combinar([e for e in ESTUDOS if e["id"] != "c"])
P_MULT = 1 - 0.95 ** 20

sintese = {
    "id": "cinco-estudos", "mundo": "16", "quem": "atlas",
    "titulo": P("Cinco estudos", "Five studies"),
    "seo": {"slug": "meta-analise-e-sintese-de-evidencias",
            "titulo": P("Meta-análise e síntese de evidências: gráfico de floresta, peso dos estudos e viés de publicação (aula grátis)", "Meta-analysis and evidence synthesis: forest plots, study weights and publication bias (free lesson)"),
            "descricao": P("Junte vários estudos num gráfico de floresta, entenda por que estudos mais precisos pesam mais, retire um estudo com problema de desenho, e conheça viés de publicação e comparações múltiplas.",
                           "Combine several studies in a forest plot, understand why more precise studies weigh more, remove a study with a design flaw, and learn about publication bias and multiple comparisons.")},
    "abertura": P("O conselho precisa decidir se vale replantar a mata ciliar ao longo dos riachos. Há **cinco estudos** sobre quantas espécies de peixe a mais aparecem com a mata replantada, e eles não concordam. Atlas não quer escolher o estudo de que mais gosta: quer juntar a evidência com critério.",
                  "The council needs to decide whether to replant the riparian forest along the streams. There are **five studies** on how many more fish species show up with replanted forest, and they disagree. Atlas doesn't want to pick the study he likes best: he wants to combine the evidence with judgement."),
    "licao": {
        "ideia": [P("Uma **meta-análise** combina estudos sobre a mesma pergunta. O **gráfico de floresta** mostra cada estimativa com seu intervalo; a combinação dá **mais peso aos estudos mais precisos** (peso = 1 ÷ EP²) e termina num losango com a estimativa geral.",
                    "A **meta-analysis** combines studies on the same question. The **forest plot** shows each estimate with its interval; the combination gives **more weight to more precise studies** (weight = 1 ÷ SE²) and ends in a diamond with the overall estimate."),
                  P("Combinar não conserta estudo ruim: um estudo sem controle entra puxando tudo. Também cuidado com o que **não aparece**: estudos pequenos com resultado nulo muitas vezes não são publicados (**viés de publicação**). E quem testa muitas coisas acha “efeitos” por acaso (**comparações múltiplas**).",
                    "Combining doesn't fix a bad study: a study without a control drags everything. Also watch out for what **doesn't show up**: small studies with null results often go unpublished (**publication bias**). And whoever tests many things finds “effects” by chance (**multiple comparisons**).")],
        "termos": [
            termo("Meta-análise", "Meta-analysis", "Combinação estatística de vários estudos sobre a mesma pergunta.", "A statistical combination of several studies on the same question.",
                  "Juntar todos os ensaios de um remédio.", "Pooling all of a drug's trials.", "Os estudos de mata ciliar juntos.", "The riparian forest studies together."),
            termo("Gráfico de floresta", "Forest plot", "Uma linha por estudo (quadrado = estimativa, traço = IC) e um losango com a combinação.", "One line per study (square = estimate, line = CI) and a diamond with the combination.",
                  "Aparece em revisões de saúde.", "It appears in health reviews.", "O gráfico da bancada.", "The bench's chart."),
            termo("Peso por variância inversa", "Inverse-variance weight", "Cada estudo pesa 1 ÷ EP²: os mais precisos contam mais.", "Each study weighs 1 ÷ SE²: the more precise count more.",
                  "Uma pesquisa com 5.000 pessoas vale mais que uma com 50.", "A 5,000-person poll counts more than a 50-person one.", "B (EP 0,4) pesa 5 vezes mais que E (EP 0,9).", "B (SE 0.4) weighs 5 times more than E (SE 0.9)."),
            termo("Viés de publicação", "Publication bias", "Resultados “sem efeito” ficam na gaveta; a literatura publicada exagera o efeito.", "“No effect” results stay in the drawer; the published literature exaggerates the effect.",
                  "Só as dietas que funcionaram viram notícia.", "Only the diets that worked make the news.", "Estudos pequenos e nulos que ninguém publicou.", "Small, null studies nobody published."),
        ],
        "exemplo": {
            "contexto": P("Dois estudos: um estima +2 (EP 1), outro +5 (EP 2).", "Two studies: one estimates +2 (SE 1), the other +5 (SE 2)."),
            "passos": [P("Pesos: 1 ÷ 1² = **1** e 1 ÷ 2² = **0,25**.", "Weights: 1 ÷ 1² = **1** and 1 ÷ 2² = **0.25**."),
                       P("Média ponderada: (2 × 1 + 5 × 0,25) ÷ 1,25 = 3,25 ÷ 1,25 = **2,6**.", "Weighted mean: (2 × 1 + 5 × 0.25) ÷ 1.25 = 3.25 ÷ 1.25 = **2.6**."),
                       P("EP combinado: √(1 ÷ 1,25) ≈ **0,89**, menor que o de cada estudo.", "Combined SE: √(1 ÷ 1.25) ≈ **0.89**, smaller than each study's.")],
            "conclusao": P("O combinado fica mais perto do estudo mais preciso e é mais preciso que qualquer um sozinho.", "The combination sits closer to the more precise study and is more precise than either alone."),
        },
        "confira": {
            "pergunta": P("Por que o estudo com EP 0,4 pesa mais que o com EP 0,9?", "Why does the study with SE 0.4 weigh more than the one with SE 0.9?"),
            "opcoes": [op("Porque estima com mais precisão (intervalo mais curto)", "Because it estimates more precisely (a shorter interval)", True, "Isso: peso = 1 ÷ EP².", "Right: weight = 1 ÷ SE²."),
                       op("Porque o efeito dele é maior, e efeito maior sempre pesa mais", "Because its effect is bigger, and bigger effects always weigh more", False, "O peso não depende do tamanho do efeito, só da precisão.", "The weight doesn't depend on the effect size, only on precision.")],
        },
    },
    "etapas": [
        {
            "quem": "atlas",
            "pergunta": [P("Leia a tabela dos cinco estudos e o gráfico de floresta. Um deles tem um **problema de desenho** que o torna inadequado para a síntese. **Tire-o da análise** e veja o que acontece com o losango.",
                           "Read the five studies' table and the forest plot. One of them has a **design flaw** that makes it unfit for the synthesis. **Remove it from the analysis** and see what happens to the diamond.")],
            "previsao": {"pergunta": P("Ao tirar o estudo problemático, a estimativa combinada vai…", "When you remove the flawed study, the combined estimate will…"),
                         "opcoes": [P("subir", "go up"), P("cair", "go down"), P("ficar igual", "stay the same")], "certa": 1,
                         "explica": P(f"O estudo C estimava 3,5 espécies, muito acima dos outros, e puxava o losango para cima: cai de {virg(EST_TODOS, 2)} para {virg(EST_BONS, 2)}.", f"Study C estimated 3.5 species, far above the others, and pulled the diamond up: it drops from {EST_TODOS:.2f} to {EST_BONS:.2f}.")},
            "bancada": {"tipo": "estudos", "estudos": ESTUDOS, "xr": [-2, 6], "eixoX": P("espécies de peixe a mais com a mata replantada", "extra fish species with replanted forest"), "meta": {"fora": ["c"]}},
            "esperarMeta": True,
            "resposta": {"tipo": "escolha", "pergunta": P("Por que o estudo C saiu?", "Why did study C come out?"), "opcoes": [
                op("Porque o resultado dele era muito diferente dos outros", "Because its result was very different from the others", False, "Discordar não é motivo para tirar um estudo (isso seria escolher o resultado). O motivo é o desenho.", "Disagreeing is no reason to remove a study (that would be picking the result). The reason is the design."),
                op("Porque não tinha controle e os trechos foram escolhidos a dedo: o efeito está misturado com a escolha", "Because it had no control and the stretches were hand-picked: the effect is mixed up with the choice", True, "Isso: o critério de inclusão é a qualidade do desenho, decidido antes de olhar os resultados.", "Right: the inclusion criterion is design quality, decided before looking at the results."),
                op("Porque era o mais preciso", "Because it was the most precise", False, "Precisão não é defeito; o problema é o viés de seleção.", "Precision isn't a flaw; the problem is selection bias.")]},
            "pistas": [P("Leia a coluna “Notas” da tabela.", "Read the “Notes” column of the table."), P("Qual estudo não sorteou nada e não tinha controle?", "Which study randomized nothing and had no control?"),
                       P(f"Exemplo resolvido: tire o C. O losango vai para ≈ {virg(EST_BONS, 2)} espécies (IC 95% de {virg(EST_BONS - 1.96 * EP_BONS, 2)} a {virg(EST_BONS + 1.96 * EP_BONS, 2)}).", f"Worked example: remove C. The diamond moves to ≈ {EST_BONS:.2f} species (95% CI from {EST_BONS - 1.96 * EP_BONS:.2f} to {EST_BONS + 1.96 * EP_BONS:.2f}).")],
            "regra": P("Critério de inclusão = qualidade do desenho, definido antes. Nunca tirar estudo só porque discorda.", "Inclusion criterion = design quality, set beforehand. Never remove a study just because it disagrees."),
        },
        {
            "quem": "bruma",
            "pergunta": [P("Bruma confere a conta à mão com dois estudos: um estima **+2** espécies (EP **1**), outro **+5** (EP **2**). Qual a estimativa combinada por variância inversa?", "Bruma checks the calculation by hand with two studies: one estimates **+2** species (SE **1**), the other **+5** (SE **2**). What's the inverse-variance combined estimate?")],
            "resposta": {"tipo": "numero", "valor": 2.6, "tol": 0.01, "casas": 1, "unidade": P("espécies", "species"),
                         "erros": [{"valor": 3.5, "fb": P("3,5 é a média simples. Os pesos são 1 ÷ EP²: 1 e 0,25.", "3.5 is the simple mean. The weights are 1 ÷ SE²: 1 and 0.25.")},
                                   {"valor": 3, "fb": P("Peso 1 ÷ EP (sem o quadrado) dá 3. Use 1 ÷ EP².", "Weight 1 ÷ SE (without squaring) gives 3. Use 1 ÷ SE².")}]},
            "pistas": [P("Pesos: 1 ÷ 1² = 1 e 1 ÷ 2² = 0,25.", "Weights: 1 ÷ 1² = 1 and 1 ÷ 2² = 0.25."), P("(2 × 1 + 5 × 0,25) ÷ (1 + 0,25).", "(2 × 1 + 5 × 0.25) ÷ (1 + 0.25)."),
                       P("Exemplo resolvido: 3,25 ÷ 1,25 = **2,6**.", "Worked example: 3.25 ÷ 1.25 = **2.6**.")],
            "regra": P("Combinado = Σ(est × peso) ÷ Σpeso, com peso = 1 ÷ EP².", "Combined = Σ(est × weight) ÷ Σweight, with weight = 1 ÷ SE²."),
        },
        {
            "quem": "finch",
            "pergunta": [P("Finch nota: todos os estudos pequenos publicados mostram efeito positivo. Nenhum estudo pequeno com efeito zero ou negativo aparece. O que isso sugere?", "Finch notices: every small published study shows a positive effect. No small study with a zero or negative effect shows up. What does that suggest?")],
            "resposta": {"tipo": "escolha", "opcoes": [
                op("Que o efeito é tão claro que nenhum estudo falha, nem os pequenos: dá para confiar no combinado sem ressalvas", "That the effect is so clear that no study fails, not even the small ones: the combination can be fully trusted", False, "Estudos pequenos são imprecisos: deviam espalhar para os dois lados. A falta de um lado é suspeita.", "Small studies are imprecise: they should scatter both ways. A missing side is suspicious."),
                op("Possível viés de publicação: estudos pequenos “sem efeito” podem estar na gaveta, e o combinado pode estar exagerado", "Possible publication bias: small “no effect” studies may be in the drawer, and the combination may be exaggerated", True, "Isso: procure registros de estudos e relatórios não publicados antes de concluir.", "Right: look for study registries and unpublished reports before concluding."),
                op("Que estudos pequenos são melhores", "That small studies are better", False, "Estudos pequenos são os menos precisos e os mais sujeitos a ficar na gaveta.", "Small studies are the least precise and the most likely to stay in the drawer.")]},
            "pistas": [P("Estudos pequenos variam muito, para cima e para baixo.", "Small studies vary a lot, up and down."), P("Se só aparecem os de cima, onde estão os outros?", "If only the upper ones show up, where are the others?"),
                       P("Exemplo resolvido: a ausência de estudos pequenos nulos é o sinal clássico de viés de publicação; o efeito verdadeiro pode ser menor que o combinado.", "Worked example: the absence of small null studies is the classic sign of publication bias; the true effect may be smaller than the combination.")],
            "regra": P("Desconfie do que falta: viés de publicação exagera efeitos. Estudos registrados antes ajudam.", "Be suspicious of what's missing: publication bias exaggerates effects. Pre-registered studies help."),
        },
    ],
    "transferencia": {
        "quem": "atlas",
        "pergunta": [P("Um consultor testou **20 espécies** de peixe, uma por uma, a α = 0,05, e anunciou: “a mata ciliar aumenta o lambari (p = 0,04)!”. Se a mata não afetasse nenhuma espécie, qual a probabilidade de **pelo menos um** dos 20 testes dar p < 0,05 por acaso?",
                       "A consultant tested **20 fish species**, one by one, at α = 0.05, and announced: “riparian forest increases the lambari (p = 0.04)!”. If the forest affected no species at all, what's the probability that **at least one** of the 20 tests gives p < 0.05 by chance?")],
        "resposta": {"tipo": "numero", "valor": round(P_MULT, 2), "tol": 0.01, "casas": 2,
                     "erros": [{"valor": 1, "fb": P("20 × 0,05 = 1 é o número esperado de falsos positivos, não a probabilidade. Use 1 − 0,95²⁰.", "20 × 0.05 = 1 is the expected number of false positives, not the probability. Use 1 − 0.95²⁰.")},
                               {"valor": 0.05, "fb": P("0,05 é para um teste só. Com 20, as chances se acumulam.", "0.05 is for a single test. With 20, the chances pile up.")}]},
        "pistas": [P("Chance de nenhum teste dar falso positivo: 0,95²⁰.", "Chance no test gives a false positive: 0.95²⁰."), P("0,95²⁰ ≈ 0,358.", "0.95²⁰ ≈ 0.358."),
                   P(f"Exemplo resolvido: 1 − 0,358 ≈ **{virg(P_MULT, 2)}**. O “achado” do lambari pode ser só o acaso de testar muito; Bonferroni pediria p < 0,0025.", f"Worked example: 1 − 0.358 ≈ **{P_MULT:.2f}**. The lambari “finding” may be just the luck of testing a lot; Bonferroni would require p < 0.0025.")],
        "regra": P("Muitos testes → algum “significativo” por acaso. Corrija (Bonferroni: α ÷ k) e relate quantos testes foram feitos.", "Many tests → something “significant” by chance. Correct (Bonferroni: α ÷ k) and report how many tests were run."),
    },
    "revisao": [{"quem": "atlas", "pergunta": P("Numa meta-análise, um estudo discorda dos outros, mas foi bem desenhado. O que fazer?", "In a meta-analysis, one study disagrees with the others but was well designed. What should you do?"),
                 "resposta": {"tipo": "escolha", "opcoes": [
                     op("Manter e investigar por que discorda", "Keep it and investigate why it disagrees", True, "Isso: discordância é informação (outro lugar, outra população).", "Right: disagreement is information (another place, another population)."),
                     op("Tirar para o resultado ficar mais limpo", "Remove it so the result looks cleaner", False, "Isso é escolher o resultado.", "That's picking the result.")]}},
                {"quem": "atlas", "pergunta": P("Com 10 testes e Bonferroni, qual o novo α para cada teste (α geral 0,05)?", "With 10 tests and Bonferroni, what's the new α for each test (overall α 0.05)?"),
                 "resposta": {"tipo": "numero", "valor": 0.005, "tol": 0.0001, "casas": 3}}],
    "diario": P("Meta-análise: peso = 1/EP², combinado = Σ(est·peso)/Σpeso; o losango é mais preciso que cada estudo. Inclusão por qualidade do desenho, decidida antes. Viés de publicação: desconfie do que falta. Muitos testes → falsos positivos: 1 − 0,95ᵏ; corrija com α/k.",
                "Meta-analysis: weight = 1/SE², combined = Σ(est·weight)/Σweight; the diamond is more precise than each study. Inclusion by design quality, decided beforehand. Publication bias: be suspicious of what's missing. Many tests → false positives: 1 − 0.95ᵏ; correct with α/k."),
}

# --------------------------------------------------------------------------------------------------
EST_C, LO_C, HI_C = 0.4, 0.04, 0.76
EP_C = (HI_C - LO_C) / (2 * 1.96)
PIOR_CASO = (60 * 12 + 20 * 8) / 80

relatorio = {
    "id": "o-relatorio-do-mirante", "mundo": "16", "quem": "finch",
    "titulo": P("O relatório do Mirante", "The Lookout report"),
    "seo": {"slug": "dados-faltantes-e-comunicacao-da-incerteza",
            "titulo": P("Dados faltantes, relevância prática e como comunicar a incerteza num relatório (aula grátis)", "Missing data, practical relevance and how to communicate uncertainty in a report (free lesson)"),
            "descricao": P("Descubra quando dados faltantes enviesam a conclusão, faça uma análise de pior caso, separe resultado significativo de resultado relevante e escreva uma conclusão proporcional à evidência.",
                           "Find out when missing data bias the conclusion, run a worst-case analysis, separate a significant result from a relevant one and write a conclusion proportional to the evidence.")},
    "abertura": P("Último mundo. Finch vai entregar ao conselho o relatório do novo manejo. O estudo achou efeito “significativo”, mas faltam medidas de alguns ninhos e o efeito parece pequeno. O relatório precisa dizer **o que se sabe, o quanto se sabe e o que ainda falta**.",
                  "The last world. Finch will hand the council the report on the new management. The study found a “significant” effect, but some nests are missing measurements and the effect looks small. The report needs to say **what is known, how well it's known and what's still missing**."),
    "licao": {
        "ideia": [P("**Dados faltantes** não são neutros. Se faltam ao acaso, só perdemos precisão. Se faltam **por um motivo ligado ao valor** (os ninhos mais altos, mais difíceis de alcançar, são os que ficaram sem medida), analisar só os completos dá **viés**. Uma **análise de sensibilidade** (pior e melhor caso) mostra o quanto a conclusão depende disso.",
                    "**Missing data** aren't neutral. If they're missing at random, we only lose precision. If they're missing **for a reason linked to the value** (the highest nests, hardest to reach, are the ones left unmeasured), analysing only the complete cases gives **bias**. A **sensitivity analysis** (worst and best case) shows how much the conclusion depends on it."),
                  P("Na comunicação, mostre **efeito + intervalo + relevância**: um resultado pode ser significativo e ainda pequeno demais para importar. Escreva a conclusão **proporcional à evidência**, com métodos, limitações e próximos passos. Recomendar nova coleta ou nenhuma mudança também é uma conclusão válida.",
                    "In communication, show **effect + interval + relevance**: a result can be significant and still too small to matter. Write the conclusion **proportional to the evidence**, with methods, limitations and next steps. Recommending more data collection or no change is also a valid conclusion.")],
        "termos": [
            termo("Dados faltantes ao acaso", "Missing at random", "A falta não tem relação com o valor que faltou; perde-se precisão, sem viés.", "The missingness isn't related to the missing value; you lose precision, without bias.",
                  "Questionários perdidos numa enchente.", "Questionnaires lost in a flood.", "Fichas molhadas pela chuva, quaisquer ninhos.", "Records soaked by rain, any nests."),
            termo("Falta informativa", "Informative missingness", "A falta depende do próprio valor; analisar só os completos enviesa.", "The missingness depends on the value itself; analysing only complete cases biases.",
                  "Quem está mais doente desiste do estudo.", "The sickest people drop out of the study.", "Ninhos altos (diferentes) sem medida.", "High nests (different) left unmeasured."),
            termo("Análise de sensibilidade", "Sensitivity analysis", "Refazer a conta sob suposições diferentes para ver se a conclusão se mantém.", "Redoing the calculation under different assumptions to see if the conclusion holds.",
                  "“E se todos os que sumiram tivessem piorado?”", "“What if everyone who dropped out got worse?”", "Pior caso para os 20 ninhos sem medida.", "Worst case for the 20 unmeasured nests."),
            termo("Relevância prática", "Practical relevance", "Se o tamanho do efeito importa para a decisão, comparado a um limiar definido antes.", "Whether the effect size matters for the decision, compared with a threshold set beforehand.",
                  "Um remédio que baixa a pressão 0,5 mmHg.", "A drug that lowers blood pressure by 0.5 mmHg.", "Efeito de 0,4 quando o relevante era 1.", "A 0.4 effect when 1 was the relevant threshold."),
        ],
        "exemplo": {
            "contexto": P("Uma pesquisa de satisfação teve 40% de resposta. Os insatisfeitos tendem a não responder.", "A satisfaction survey got a 40% response rate. Dissatisfied people tend not to respond."),
            "passos": [P("Os respondentes dão nota média 8.", "Respondents give an average score of 8."),
                       P("Como a falta depende da satisfação, 8 provavelmente **superestima** a média de todos.", "Since missingness depends on satisfaction, 8 probably **overestimates** everyone's mean."),
                       P("Sensibilidade: se os 60% que faltam dessem 5, a média geral seria 0,4 × 8 + 0,6 × 5 = **6,2**.", "Sensitivity: if the missing 60% scored 5, the overall mean would be 0.4 × 8 + 0.6 × 5 = **6.2**."),
                       P("Relato honesto: “entre 6,2 e 8, conforme a suposição sobre quem não respondeu”.", "Honest report: “between 6.2 and 8, depending on the assumption about non-respondents”.")],
            "conclusao": P("Quando a falta é informativa, mostre a faixa de conclusões possíveis em vez de um número só.", "When missingness is informative, show the range of possible conclusions instead of a single number."),
        },
        "confira": {
            "pergunta": P("Os ninhos sem medida são justamente os mais altos. Analisar só os medidos…", "The unmeasured nests are precisely the highest ones. Analysing only the measured ones…"),
            "opcoes": [op("só perde precisão, porque o que falta é sempre aleatório", "only loses precision, because what is missing is always random", False, "Seria assim se a falta fosse ao acaso. Aqui ela depende de onde o ninho está.", "That would be true if missingness were random. Here it depends on where the nest is."),
                       op("pode enviesar, porque os que faltam são diferentes", "may bias, because the missing ones are different", True, "Isso: falta informativa → viés.", "Right: informative missingness → bias.")],
        },
    },
    "etapas": [
        {
            "quem": "bruma",
            "pergunta": [P("De **80 ninhos**, **60** foram medidos (diâmetro médio **12 cm**). Os **20** que faltam são os mais altos, onde ninguém conseguiu subir; ninhos altos costumam ser menores, **no máximo 8 cm**. No pior caso, qual seria a média dos 80?",
                           "Of **80 nests**, **60** were measured (mean diameter **12 cm**). The **20** missing are the highest ones, where nobody could climb; high nests tend to be smaller, **at most 8 cm**. In the worst case, what would the mean of all 80 be?")],
            "previsao": {"pergunta": P("Analisar só os 60 medidos tende a…", "Analysing only the 60 measured ones tends to…"),
                         "opcoes": [P("acertar a média de todos os ninhos", "get the mean of all the nests right"), P("superestimar a média de todos", "overestimate everyone's mean"), P("subestimar a média de todos", "underestimate everyone's mean")], "certa": 1,
                         "explica": P("Os que faltam são menores; sem eles, a média fica alta demais.", "The missing ones are smaller; without them, the mean is too high.")},
            "resposta": {"tipo": "numero", "valor": PIOR_CASO, "tol": 0.01, "casas": 1, "unidade": P("cm", "cm"),
                         "erros": [{"valor": 10, "fb": P("10 é a média simples de 12 e 8, mas os grupos têm tamanhos diferentes (60 e 20). Pondere.", "10 is the simple mean of 12 and 8, but the groups have different sizes (60 and 20). Weight them.")},
                                   {"valor": 12, "fb": P("12 ignora os 20 ninhos que faltam: é exatamente o viés.", "12 ignores the 20 missing nests: that's exactly the bias.")}]},
            "pistas": [P("Soma dos 60: 60 × 12 = 720.", "Sum of the 60: 60 × 12 = 720."), P("Soma dos 20 no pior caso: 20 × 8 = 160.", "Sum of the 20 in the worst case: 20 × 8 = 160."),
                       P("Exemplo resolvido: (720 + 160) ÷ 80 = **11 cm**. A média verdadeira deve estar entre 11 e 12 cm, não “12 cm” cravados.", "Worked example: (720 + 160) ÷ 80 = **11 cm**. The true mean should be between 11 and 12 cm, not exactly “12 cm”.")],
            "regra": P("Falta informativa → sensibilidade: refaça a conta no pior e no melhor caso e relate a faixa.", "Informative missingness → sensitivity: redo the calculation in the worst and best case and report the range."),
        },
        {
            "quem": "atlas",
            "pergunta": [P("O estudo do manejo: diferença média de **0,4** unidade, **p = 0,03**, IC 95% **[0,04; 0,76]**. Antes do estudo, o conselho definiu que só vale a pena mudar com efeito de **pelo menos 1** unidade (linha ocre tracejada). O que o gráfico mostra?",
                           "The management study: mean difference of **0.4** units, **p = 0.03**, 95% CI **[0.04; 0.76]**. Before the study, the council decided change is only worth it with an effect of **at least 1** unit (dashed ochre line). What does the chart show?")],
            "bancada": {"tipo": "estudos", "estudos": [{"id": "m", "nome": P("Estudo do manejo", "Management study"), "est": EST_C, "ep": round(EP_C, 4), "nota": P("parcelas sorteadas; p = 0,03", "randomized plots; p = 0.03")}],
                        "xr": [-0.5, 1.5], "relevancia": 1, "eixoX": P("diferença média (unidades)", "mean difference (units)")},
            "resposta": {"tipo": "escolha", "opcoes": [
                op("Efeito comprovado e importante: o intervalo não inclui o zero, então é preciso mudar o manejo já", "A proven, important effect: the interval doesn't include zero, so the management must be changed right now", False, "Significativo, sim; mas o intervalo inteiro fica abaixo de 1, o limiar que importa.", "Significant, yes; but the whole interval lies below 1, the threshold that matters."),
                op("Provavelmente há efeito, mas pequeno: todo o intervalo fica abaixo do mínimo relevante", "There's probably an effect, but a small one: the whole interval lies below the minimum relevant value", True, "Isso: significativo não é relevante. Recomendar não mudar (ou buscar um manejo melhor) é uma conclusão defensável.", "Right: significant isn't relevant. Recommending no change (or looking for a better practice) is a defensible conclusion."),
                op("Não há efeito nenhum", "There's no effect at all", False, "O intervalo não inclui 0: há sinal de efeito, só que pequeno.", "The interval excludes 0: there's a sign of an effect, just a small one.")]},
            "pistas": [P("Onde está o intervalo em relação ao 0? E em relação ao 1?", "Where is the interval relative to 0? And relative to 1?"), P("Acima de 0 → significativo; abaixo de 1 → pequeno demais.", "Above 0 → significant; below 1 → too small."),
                       P("Exemplo resolvido: [0,04; 0,76] exclui 0 (p = 0,03) e fica todo abaixo de 1. Conclusão: efeito provavelmente real, mas sem relevância prática para mudar.", "Worked example: [0.04; 0.76] excludes 0 (p = 0.03) and lies entirely below 1. Conclusion: a probably real effect, but without practical relevance for a change.")],
            "regra": P("Compare o intervalo com 0 (há efeito?) e com o limiar relevante (importa?). Significativo ≠ relevante.", "Compare the interval with 0 (is there an effect?) and with the relevant threshold (does it matter?). Significant ≠ relevant."),
        },
        {
            "quem": "finch",
            "pergunta": [P("Hora de escrever a conclusão do relatório. Qual versão é **proporcional à evidência**?", "Time to write the report's conclusion. Which version is **proportional to the evidence**?")],
            "resposta": {"tipo": "escolha", "opcoes": [
                op("“O manejo funciona (p = 0,03). Recomendamos adotar em toda a reserva.”", "“The management works (p = 0.03). We recommend adopting it across the reserve.”", False, "Esconde o tamanho do efeito, o intervalo, o limiar e as limitações.", "It hides the effect size, the interval, the threshold and the limitations."),
                op("“Estudo randomizado em 24 parcelas: efeito de 0,4 (IC 95%: 0,04 a 0,76), abaixo do mínimo relevante de 1. Faltam medidas de 20 ninhos altos (pior caso analisado). Recomendamos não mudar agora e testar uma versão mais intensa do manejo.”", "“Randomized study on 24 plots: effect of 0.4 (95% CI: 0.04 to 0.76), below the minimum relevant value of 1. 20 high nests are missing measurements (worst case analysed). We recommend no change for now and testing a more intensive version of the practice.”", True, "Isso: método, efeito com incerteza, relevância, limitações e próximo passo. Pode ser auditado.", "Right: method, effect with uncertainty, relevance, limitations and next step. It can be audited."),
                op("“Os resultados foram inconclusivos e nada se pode dizer.”", "“The results were inconclusive and nothing can be said.”", False, "Dá para dizer bastante: há sinal de efeito, ele é pequeno e sabemos o que fazer a seguir.", "Quite a lot can be said: there's a sign of an effect, it's small and we know what to do next.")]},
            "pistas": [P("Uma boa conclusão tem: método, efeito + intervalo, relevância, limitações, próximo passo.", "A good conclusion has: method, effect + interval, relevance, limitations, next step."), P("Desconfie de frases que só citam o p.", "Be wary of sentences that only cite p."),
                       P("Exemplo resolvido: a segunda versão diz o que foi feito, quanto se sabe, o que falta e o que fazer. É isso que o conselho consegue auditar.", "Worked example: the second version says what was done, how much is known, what's missing and what to do. That's what the council can audit.")],
            "regra": P("Conclusão proporcional: método + efeito com intervalo + relevância + limitações + próximos passos.", "A proportional conclusion: method + effect with interval + relevance + limitations + next steps."),
        },
    ],
    "transferencia": {
        "quem": "tilia",
        "pergunta": [P("Um aplicativo de trilhas diz: “usuários que ativaram o modo silencioso viram **20% mais aves**”. O modo foi ativado por quem quis, e 70% dos usuários nunca responderam ao questionário. Qual a principal crítica?",
                       "A trail app says: “users who turned on silent mode saw **20% more birds**”. The mode was turned on by whoever wanted, and 70% of users never answered the questionnaire. What's the main criticism?")],
        "resposta": {"tipo": "escolha", "opcoes": [
            op("Nenhuma: 20% é muito", "None: 20% is a lot", False, "O número pode ser grande e ainda assim enviesado.", "The number can be large and still biased."),
            op("Escolha própria (confundimento) e falta informativa: quem ativa e quem responde pode ser quem já gosta mais de aves", "Self-selection (confounding) and informative missingness: those who turn it on and those who answer may be the keener birders", True, "Isso: dois problemas de desenho; o número não mede o efeito do modo.", "Right: two design problems; the number doesn't measure the mode's effect."),
            op("Faltou o valor-p", "The p-value is missing", False, "Um p não conserta desenho ruim.", "A p-value doesn't fix a bad design.")]},
        "pistas": [P("Quem decidiu quem usa o modo silencioso?", "Who decided who uses silent mode?"), P("Quem respondeu ao questionário?", "Who answered the questionnaire?"),
                   P("Exemplo resolvido: observadores dedicados ativam o modo e respondem mais. Os 20% misturam o modo com o perfil do usuário.", "Worked example: dedicated birders turn the mode on and answer more. The 20% mixes the mode with the user's profile.")],
        "regra": P("Antes de confiar num número: quem escolheu o tratamento? Quem ficou de fora dos dados?", "Before trusting a number: who chose the treatment? Who was left out of the data?"),
    },
    "revisao": [{"quem": "finch", "pergunta": P("IC 95% de um efeito: [0,1; 0,3]. Limiar relevante: 2. Qual leitura?", "95% CI for an effect: [0.1; 0.3]. Relevant threshold: 2. Which reading?"),
                 "resposta": {"tipo": "escolha", "opcoes": [
                     op("Efeito provável, mas pequeno demais para importar", "A probable effect, but too small to matter", True, "Isso: exclui 0 e fica longe de 2.", "Right: it excludes 0 and is far from 2."),
                     op("Efeito grande e importante, já que p ficou abaixo de 0,05", "A large and important effect, since p was below 0.05", False, "O intervalo inteiro está muito abaixo do limiar.", "The whole interval is well below the threshold.")]}},
                {"quem": "finch", "pergunta": P("50 medidos com média 20; 50 faltando, no pior caso 10. Média geral no pior caso?", "50 measured with mean 20; 50 missing, worst case 10. Overall mean in the worst case?"),
                 "resposta": {"tipo": "numero", "valor": 15, "tol": 0.01, "casas": 0}}],
    "diario": P("Dados faltantes: ao acaso → perde precisão; informativos → viés; faça pior/melhor caso. Compare o IC com 0 (há efeito?) e com o limiar (importa?). Relatório: método, efeito + intervalo, relevância, limitações, próximos passos. “Não mudar” ou “coletar mais” também são recomendações.",
                "Missing data: at random → lose precision; informative → bias; do worst/best case. Compare the CI with 0 (is there an effect?) and with the threshold (does it matter?). Report: method, effect + interval, relevance, limitations, next steps. “No change” or “collect more” are also recommendations."),
}

MUNDOS_ATO4 = [
    {"numero": "13", "nome": "Regression", "tema": P("Retas, resíduos e modelos", "Lines, residuals and models"),
     "resumo": P("Ajustar e interpretar retas de regressão, diagnosticar resíduos, ler coeficientes ajustados e evitar extrapolar.", "Fit and interpret regression lines, diagnose residuals, read adjusted coefficients and avoid extrapolating."),
     "missoes": ["o-canto-e-o-frio", "a-curva-do-comedouro"]},
    {"numero": "14", "nome": "Experiment Design", "tema": P("Sorteio, blocos e causa", "Randomization, blocks and cause"),
     "resumo": P("Planejar experimentos com sorteio, controle e blocos, contar a unidade certa e separar associação de causa.", "Plan experiments with randomization, control and blocks, count the right unit and separate association from cause."),
     "missoes": ["a-decisao-do-conselho", "a-chuva-que-confunde"]},
    {"numero": "15", "nome": "Bayes", "tema": P("Priori, dados e posteriori", "Prior, data and posterior"),
     "resumo": P("Usar o teorema de Bayes, atualizar estimativas com dados novos e testar a sensibilidade à priori.", "Use Bayes' theorem, update estimates with new data and test sensitivity to the prior."),
     "missoes": ["o-teste-do-fungo", "a-chance-de-eclodir"]},
    {"numero": "16", "nome": "Evidence", "tema": P("Síntese, lacunas e relatório", "Synthesis, gaps and the report"),
     "resumo": P("Combinar estudos, lidar com dados faltantes e múltiplos testes e comunicar uma decisão proporcional à evidência.", "Combine studies, handle missing data and multiple tests and communicate a decision proportional to the evidence."),
     "missoes": ["cinco-estudos", "o-relatorio-do-mirante"]},
]
MISSOES_ATO4 = [reta_canto, curva, conselho, confundidos, fungo, eclodir, sintese, relatorio]
