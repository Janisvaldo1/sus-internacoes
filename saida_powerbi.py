import pandas as pd
from pathlib import Path

mart = pd.read_parquet("dados/mart_internacoes_regiao_2025.parquet")

mart_normais = mart[mart["IDENT"] == "1"]
print(len(mart), len(mart_normais))
# 2. escolher as colunas
colunas_powerbi = ["DIAS_PERM", "DIAG_PRINC", "IDADE", "MUNIC_RES", "MUNIC_MOV", "VAL_TOT", "CID_LETRA"]
tabela_powerbi = mart_normais[colunas_powerbi]

# 3. renomear
tabela_powerbi = tabela_powerbi.rename(columns={
    "DIAS_PERM": "dias_permanencia",
    "DIAG_PRINC": "diagnostico_principal",
    "IDADE": "idade",
    "MUNIC_RES": "municipio_residencia",
    "MUNIC_MOV": "municipio_atendimento",
    "VAL_TOT": "valor_total",
    "CID_LETRA": "grupo_cid",
})

# 4. gravar
Path("powerbi").mkdir(exist_ok=True)
tabela_powerbi.to_parquet("powerbi/internacoes_regional_mg_2025", index=False)
print(tabela_powerbi.shape)
conferencia = pd.read_parquet("powerbi/internacoes_regional_mg_2025")
print(conferencia.head())