"""Previsão de entrega: quando a fila termina e quais demandas têm mais chance de atrasar.

    python -m projetos.previsao.previsao
"""
import numpy as np
import pandas as pd
from sklearn.compose import make_column_transformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from comum.base import RAIZ, publicar

JANELA = 12      # semanas de histórico usadas em cada simulação
FILA = 40        # demandas em aberto no teste com o passado
CORTE = "2026-07-01"
NUMERICAS = ["pontos", "dependencia_externa", "escopo_claro", "em_paralelo"]


def simular(vazao, fila, vezes=5000, semente=1):
    """Sorteia semanas do passado até esvaziar a fila. Devolve quantas semanas cada simulação levou."""
    rng = np.random.default_rng(semente)
    if not sum(vazao):
        raise ValueError("Sem entregas no período: não há como prever.")
    limite = fila * len(vazao)
    feito, semanas = np.zeros(vezes), np.zeros(vezes, int)
    for _ in range(limite):
        ativo = feito < fila
        if not ativo.any():
            break
        semanas[ativo] += 1
        feito[ativo] += rng.choice(vazao, ativo.sum())
    return semanas


def voltar_no_tempo(vazao):
    """Repete a previsão em cada semana do passado e compara com o que aconteceu."""
    r = []
    for i in range(JANELA, len(vazao)):
        futuro = np.cumsum(vazao[i:])
        if futuro[-1] < FILA:
            break
        real = int(np.argmax(futuro >= FILA)) + 1
        s = simular(vazao[i - JANELA:i], FILA, semente=i)
        r.append({"real": real, "p50": int(np.percentile(s, 50, method="higher")), "p85": int(np.percentile(s, 85, method="higher")),
                  "media": int(np.ceil(FILA / np.mean(vazao[i - JANELA:i])))})
    return pd.DataFrame(r)


def risco(d):
    """Treina com o passado e testa nos meses seguintes, como aconteceria no uso real."""
    treino, teste = d[d.entrega < CORTE], d[d.entrega >= CORTE]
    colunas = NUMERICAS + ["time"]
    m = make_pipeline(make_column_transformer((StandardScaler(), NUMERICAS), (OneHotEncoder(), ["time"])),
                      LogisticRegression(max_iter=1000)).fit(treino[colunas], treino.atrasou)
    p = m.predict_proba(teste[colunas])[:, 1]
    corte = np.quantile(p, .75)
    alto = teste.atrasou[p >= corte]
    esc, um, reg = m[0].named_transformers_["standardscaler"], m[0].named_transformers_["onehotencoder"], m[1]
    pesos = {c: float(b / s) for c, b, s in zip(NUMERICAS, reg.coef_[0], esc.scale_)}
    base = float(reg.intercept_[0] - sum(pesos[c] * u for c, u in zip(NUMERICAS, esc.mean_)))
    times = {str(t): float(b) for t, b in zip(um.categories_[0], reg.coef_[0][len(NUMERICAS):])}
    return {"treino": len(treino), "teste": len(teste), "auc": round(float(roc_auc_score(teste.atrasou, p)), 3),
            "auc_pontos": round(float(roc_auc_score(teste.atrasou, teste.pontos)), 3),
            "atraso_geral": round(float(teste.atrasou.mean()), 4), "atraso_alto": round(float(alto.mean()), 4),
            "alto_n": len(alto), "alto_atrasos": int(alto.sum()), "atrasos": int(teste.atrasou.sum()),
            "corte_alto": round(float(corte), 4), "base": base, "pesos": pesos, "times": times}


if __name__ == "__main__":
    d = pd.read_csv(RAIZ / "projetos/previsao/dados/historico.csv")
    semana = pd.to_datetime(d.entrega).dt.to_period("W-SUN").dt.start_time
    todas = pd.date_range(semana.min(), semana.max(), freq="W-MON")
    vazao = semana.value_counts().reindex(todas, fill_value=0)
    t = voltar_no_tempo(vazao.to_numpy())
    teste = {"rodadas": len(t), "p50": int((t.real <= t.p50).sum()), "p85": int((t.real <= t.p85).sum()),
             "media": int((t.real <= t.media).sum())}
    r = risco(d)
    publicar("previsao", {"semanas": [x.strftime("%Y-%m-%d") for x in todas], "vazao": vazao.tolist(), "teste": teste, "risco": r})
    print(teste, r, sep="\n")
