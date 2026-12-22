"""Gera o histórico fictício de demandas, de janeiro de 2025 a novembro de 2026.

A chance de atraso depende de tamanho, dependência externa, escopo e trabalho em paralelo, mais sorteio.
"""
import numpy as np
import pandas as pd

from comum.base import RAIZ

rng = np.random.default_rng(2027)
TIMES = {"Dados": 0.0, "Integrações": 0.45, "Aplicações": -0.2}
linhas = []
semanas = pd.date_range("2025-01-06", "2026-11-23", freq="W-MON")
ritmo = 0.0
for s in semanas:
    ritmo = 0.45 * ritmo + rng.normal(0, 0.22)
    # Semanas de fim e começo de ano entregam menos.
    calmo = 0.45 if s.isocalendar().week in (52, 1) else 1
    for _ in range(rng.poisson(7.2 * np.exp(ritmo) * calmo)):
        time = rng.choice(list(TIMES), p=[.4, .3, .3])
        pontos = int(rng.choice([1, 2, 3, 5, 8, 13], p=[.12, .2, .28, .22, .13, .05]))
        externa, escopo = int(rng.random() < .3), int(rng.random() < .62)
        paralelo = int(np.clip(rng.poisson(5), 1, 12))
        z = -2.35 + .17 * pontos + 1.15 * externa - .95 * escopo + .19 * paralelo + TIMES[time]
        linhas.append([(s + pd.Timedelta(days=int(rng.integers(0, 5)))).date(), time, pontos, externa, escopo, paralelo,
                       int(rng.random() < 1 / (1 + np.exp(-z)))])
d = pd.DataFrame(linhas, columns=["entrega", "time", "pontos", "dependencia_externa", "escopo_claro", "em_paralelo", "atrasou"])
d = d.sort_values("entrega", kind="stable").reset_index(drop=True)
d.insert(0, "demanda_id", [f"D{i:04d}" for i in range(1, len(d) + 1)])
d.to_csv(RAIZ / "projetos/previsao/dados/historico.csv", index=False, lineterminator="\n")
print(len(d), "demandas, atraso", f"{d.atrasou.mean():.1%}")
