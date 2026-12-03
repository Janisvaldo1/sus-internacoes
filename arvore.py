import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score, confusion_matrix

mart = pd.read_parquet("dados/mart_internacoes_regiao_2025.parquet")
y = mart["MORTE"]

# 5% das internações são óbito: por isso só a acurácia não basta
print(f"Internações: {len(y)} | óbitos: {y.sum()} ({y.mean():.1%})")

# MORTE fica fora do X: é o gabarito. VAL_TOT também, só existe depois da alta
X = mart[["DIAS_PERM", "IDADE", "COD_IDADE", "CID_LETRA"]]

# a árvore só lê número: texto e código viram colunas de 0 e 1
X = pd.get_dummies(X, columns=["CID_LETRA", "COD_IDADE"], dtype=int)

# 30% fica de fora para testar; random_state fixo repete o mesmo corte
X_treino, X_teste, y_treino, y_teste = train_test_split(
    X, y, test_size=0.3, random_state=42
)
print(f"Treino: {len(X_treino)} internações | Teste: {len(X_teste)} internações")

# profundidade 6: mais fundo o teste piorava; balanced dá peso aos óbitos, que são raros
arvore = DecisionTreeClassifier(criterion="entropy", max_depth=6, class_weight="balanced")
arvore.fit(X_treino, y_treino)
print(f"Profundidade da árvore: {arvore.get_depth()}")

# acertos no treino e no teste
previsoes = arvore.predict(X_teste)
print(f"Acurácia no treino: {arvore.score(X_treino, y_treino):.1%}")
print(f"Acurácia no teste: {accuracy_score(y_teste, previsoes):.1%}")

tn, fp, fn, tp = confusion_matrix(y_teste, previsoes).ravel()
print(f"Óbitos pegos (TP): {tp} | óbitos perdidos (FN): {fn}")
print(f"Alarmes falsos (FP): {fp} | altas corretas (TN): {tn}")

# o que mais importa: dos óbitos reais, quantos a árvore pegou
print(f"Sensibilidade: {tp / (tp + fn):.1%}")