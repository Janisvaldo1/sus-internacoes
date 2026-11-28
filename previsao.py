import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score, confusion_matrix

# ---------- Abrir o mart e conferir a MORTE ----------
mart = pd.read_parquet("dados/mart_internacoes_regiao_2025.parquet")
obitos = mart["MORTE"]
obitos.info()
print(obitos.head())
print(obitos.value_counts())

# ---------- Preparar X e y ----------
X = mart[["DIAS_PERM", "IDADE", "COD_IDADE", "CID_LETRA"]]
X = pd.get_dummies(X, columns=["CID_LETRA", "COD_IDADE"], dtype=int)  # texto/código -> 0 e 1

# ---------- Etapa 1: separar treino e teste ----------
X_treino, X_teste, y_treino, y_teste = train_test_split(
    X, mart["MORTE"], test_size=0.3, random_state=42
)
print("Treino e teste:", X_treino.shape, X_teste.shape)

# ---------- Etapa 2: treinar a árvore ----------
arvore = DecisionTreeClassifier(criterion="entropy", max_depth=6, class_weight="balanced")
arvore.fit(X_treino, y_treino)
print("Profundidade:", arvore.get_depth())

# ---------- Etapa 3: acertos no treino e no teste ----------
print("Acurácia treino:", arvore.score(X_treino, y_treino))
previsoes = arvore.predict(X_teste)
print("Acurácia teste:", accuracy_score(y_teste, previsoes))

# ---------- Etapa 4: matriz de confusão e sensibilidade ----------
print(confusion_matrix(y_teste, previsoes))
tn, fp, fn, tp = confusion_matrix(y_teste, previsoes).ravel()
print("Sensibilidade:", tp / (tp + fn))