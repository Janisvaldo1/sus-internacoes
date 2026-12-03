from pathlib import Path
import pandas as pd
from dbfread import DBF
from pyreaddbc import dbc2dbf

destination = Path("dados")

# Convertemos cada mes de .DBC para .DBF (formato antigo do SUS)
for mes in range(1, 13):
    entrada = destination / f"RDMG25{mes:02d}.dbc"
    saida = entrada.with_suffix(".dbf")

# Pula a conversão se o .dbf já existe, para não repetir um trabalho demorado.
    if saida.exists():
        print(f"{saida} já existe, pulando")
    else:
        print(f"Transformando {saida}...")
        dbc2dbf(entrada, saida)
        print(f"{saida} pronto!")


# Pegamos cada mes e retornamos como uma tabelado pandas. O iso-8859-1 é o latin-1 que o SUS usa, e sem ele os acentos saem quebrados.
def ler_mes(mes):
    caminho = destination / f"RDMG25{mes:02d}.dbf"
    return pd.DataFrame(iter(DBF(caminho, encoding="iso-8859-1")))


# Indentificação de internações em Aiuruoca em cada mes. Coluna "MUNIC_MOV" com 310120 é o código do municipío Aiuruoca, "MUNIC_RES" é de onde paciente mora para descobrir de onde vêm os pacientes do hospital de Aiuruoca e com isso, definir a região do projeto
partes = []
for mes in range(1, 13):
    df = ler_mes(mes)   
    inter_aiu = df[df["MUNIC_MOV"] == "310120"]
    partes.append(inter_aiu["MUNIC_RES"])
    print(f"Mês {mes:02d}: {len(inter_aiu)} internações no hospital de Aiuruoca")

# junta os 12 meses para contar de onde vêm os pacientes no ano inteiro
todas = pd.concat(partes)
contagem = todas.value_counts()
print(contagem.head(25))        
print(f"\nTotal no hospital de Aiuruoca em 2025: {len(todas)}")

# A região ou cidades com 5 ou mais internações no hospital no ano, o corte é uma escolha minha, para deixar de fora cidades com movimento ocasional.
MINIMO = 5
regiao = contagem[contagem >= MINIMO].index
print(f"Cidades na região (mínimo {MINIMO}): {len(regiao)}")
print(f"Internações dessas cidades no hospital: {contagem[regiao].sum()}")



# =========================================================
# Pega os moradores da região em qualquer hospital de Minas, para ter o retrato completo da região e não só do hospital de Aiuruoca
partes_mart = []
for mes in range(1, 13):
    df = ler_mes(mes)
    moradores = df[df["MUNIC_RES"].isin(regiao)]
    partes_mart.append(moradores)          # a linha inteira, todas as colunas
    print(f"Mês {mes:02d}: {len(moradores)} internações de moradores da região")

mart = pd.concat(partes_mart, ignore_index=True)

# Agrupa o CID pela primeira letra (J = respiratória, I = circulatória ...), reduzindo centenas de códigos a poucas categorias.
mart["CID_LETRA"] = mart["DIAG_PRINC"].str[0]


# salva em parquet porque é feito para dados em tabela, ocupa menos espaço que o CSV e mantém o tipo de cada coluna.
arquivo_mart = destination / "mart_internacoes_regiao_2025.parquet"
mart.to_parquet(arquivo_mart, index=False)

# Confere o resultado da carga, mostrando onde o mart foi salvo, o tamanho dele e quantas internações são do hospital de Aiuruoca.
no_hospital = mart[mart["MUNIC_MOV"] == "310120"]
print(f"\nData mart salvo em {arquivo_mart}")
print(f"Linhas: {len(mart)} | Colunas: {mart.shape[1]}")
print(f"Destas linhas, no hospital de Aiuruoca são: {len(no_hospital)}")