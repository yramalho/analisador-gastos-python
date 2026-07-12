"""
Analisador de Gastos
--------------------
Script único que gera uma base fictícia de gastos, trata problemas comuns
de qualidade de dados (nulos, texto sujo, formato de data inconsistente),
faz algumas análises com pandas e no final gera um gráfico.

Como rodar:
    python analisador.py
"""

import pandas as pd
import matplotlib.pyplot as plt

# ============================================================
# ETAPA 1 - DADOS
# ============================================================
# Base fictícia de gastos. Coloquei de propósito algumas "sujeiras"
# pra depois poder mostrar o processo de limpeza:
#   - um valor nulo (linha de "material")
#   - categorias com espaço/maiúscula misturada ("Aluguel ", "FORNECEDOR")
#   - uma data em formato diferente das outras (dd/mm/aaaa no meio de aaaa-mm-dd)
#   - uma linha duplicada

dados = [
    {"data": "2024-01-05", "categoria": "aluguel", "valor": 2500.00, "status": "pago"},
    {"data": "2024-01-08", "categoria": "fornecedor", "valor": 1340.50, "status": "pago"},
    {"data": "2024-01-10", "categoria": "material", "valor": 320.00, "status": "pendente"},
    {"data": "2024-01-12", "categoria": "energia", "valor": 410.75, "status": "pago"},
    {"data": "2024-01-15", "categoria": "internet", "valor": 199.90, "status": "pago"},
    {"data": "2024-01-18", "categoria": "Aluguel ", "valor": 2500.00, "status": "pago"},   # categoria suja
    {"data": "2024-01-20", "categoria": "material", "valor": None, "status": "pendente"},   # valor nulo
    {"data": "2024-01-22", "categoria": "fornecedor", "valor": 980.00, "status": "pendente"},
    {"data": "2024-01-25", "categoria": "salario", "valor": 4500.00, "status": "pago"},
    {"data": "2024-01-28", "categoria": "manutencao", "valor": 275.30, "status": "pago"},
    {"data": "2024-02-02", "categoria": "aluguel", "valor": 2500.00, "status": "pago"},
    {"data": "2024-02-05", "categoria": "FORNECEDOR", "valor": 1120.00, "status": "pago"},   # categoria suja
    {"data": "2024-02-07", "categoria": "material", "valor": 540.20, "status": "pendente"},
    {"data": "2024-02-09", "categoria": "energia", "valor": 398.60, "status": "pago"},
    {"data": "2024-02-11", "categoria": "internet", "valor": 199.90, "status": "pago"},
    {"data": "2024-02-14", "categoria": "manutencao", "valor": 610.00, "status": "pendente"},
    {"data": "2024-02-16", "categoria": "salario", "valor": 4680.00, "status": "pago"},
    {"data": "2024-02-19", "categoria": "fornecedor", "valor": 875.40, "status": "pago"},
    {"data": "2024-02-21", "categoria": "material", "valor": 460.00, "status": "pago"},
    {"data": "2024-02-23", "categoria": "aluguel", "valor": 2500.00, "status": "pago"},
    {"data": "03/03/2024", "categoria": "energia", "valor": 405.10, "status": "pago"},        # data em formato diferente
    {"data": "2024-03-05", "categoria": "fornecedor", "valor": 1560.00, "status": "pendente"},
    {"data": "2024-03-08", "categoria": "internet", "valor": 199.90, "status": "pago"},
    {"data": "2024-03-10", "categoria": "material", "valor": 310.50, "status": "pago"},
    {"data": "2024-03-12", "categoria": "manutencao", "valor": 190.00, "status": "pago"},
    {"data": "2024-03-14", "categoria": "salario", "valor": 4750.00, "status": "pago"},
    {"data": "2024-03-16", "categoria": "aluguel", "valor": 2500.00, "status": "pago"},
    {"data": "2024-03-18", "categoria": "fornecedor", "valor": 990.00, "status": "pendente"},
    {"data": "2024-03-20", "categoria": "material", "valor": 275.00, "status": "pago"},
    {"data": "2024-03-22", "categoria": "energia", "valor": 420.30, "status": "pago"},
    {"data": "2024-03-24", "categoria": "internet", "valor": 199.90, "status": "pago"},
    {"data": "2024-03-26", "categoria": "manutencao", "valor": 350.00, "status": "pendente"},
    {"data": "2024-03-26", "categoria": "manutencao", "valor": 350.00, "status": "pendente"},  # duplicada de propósito
]

df = pd.DataFrame(dados)

# ============================================================
# ETAPA 2 - EXPLORACAO INICIAL
# ============================================================
print("=" * 60)
print("ETAPA 2 - EXPLORAÇÃO INICIAL (dados ainda sujos)")
print("=" * 60)

print("\n--- Estrutura geral (dtypes) ---")
print(df.dtypes)

print("\n--- Valores nulos por coluna ---")
print(df.isnull().sum())

print("\n--- Valores únicos em 'categoria' (mostra as inconsistências) ---")
print(df["categoria"].unique())

# ============================================================
# ETAPA 3 - LIMPEZA
# ============================================================
# 1) Categoria: tira espaço nas pontas e deixa tudo minúsculo, pra
#    "Aluguel " e "FORNECEDOR" virarem "aluguel" e "fornecedor".
df["categoria"] = df["categoria"].str.strip().str.lower()

# 2) Data: a maioria está em aaaa-mm-dd, mas tem uma em dd/mm/aaaa.
#    Uso dayfirst como fallback: primeiro tento o formato padrão, e pra quem
#    não converteu eu tento de novo com dayfirst=True.
df["data"] = pd.to_datetime(df["data"], format="%Y-%m-%d", errors="coerce")
faltando = df["data"].isnull()
if faltando.any():
    # reconstroi a partir dos dados originais só pras linhas que falharam
    originais = pd.DataFrame(dados)["data"]
    df.loc[faltando, "data"] = pd.to_datetime(originais[faltando], dayfirst=True, errors="coerce")

# 3) Valor nulo: decidi PREENCHER com a mediana da própria categoria,
#    em vez de remover a linha. Justificativa: são só 30-40 registros,
#    remover perde uma linha inteira de informação (status, data, categoria);
#    preencher com a mediana da categoria é uma estimativa razoável e mantém
#    a base mais completa pra análise por categoria/mês.
df["valor"] = df.groupby("categoria")["valor"].transform(lambda x: x.fillna(x.median()))

# 4) Duplicadas: remove linhas 100% iguais.
qtd_antes = len(df)
df = df.drop_duplicates()
qtd_depois = len(df)

print("\n" + "=" * 60)
print("ETAPA 3 - LIMPEZA CONCLUÍDA")
print("=" * 60)
print(f"Linhas duplicadas removidas: {qtd_antes - qtd_depois}")
print(f"Valores nulos restantes em 'valor': {df['valor'].isnull().sum()}")
print(f"Categorias após padronização: {sorted(df['categoria'].unique())}")

# ============================================================
# ETAPA 4 - ANALISE
# ============================================================
total_por_categoria = df.groupby("categoria")["valor"].sum().sort_values(ascending=False)

df["mes"] = df["data"].dt.to_period("M")
total_por_mes = df.groupby("mes")["valor"].sum()

top3 = df.nlargest(3, "valor")[["data", "categoria", "valor", "status"]]

contagem_status = df["status"].value_counts()

# ============================================================
# ETAPA 5 - RELATORIO NO TERMINAL
# ============================================================
print("\n" + "=" * 60)
print("RELATÓRIO DE GASTOS")
print("=" * 60)

print("\n>> Total gasto por categoria (maior para menor)")
for categoria, valor in total_por_categoria.items():
    print(f"   {categoria:<12} R$ {valor:>10,.2f}")

print("\n>> Total gasto por mês")
for mes, valor in total_por_mes.items():
    print(f"   {str(mes):<12} R$ {valor:>10,.2f}")

print("\n>> Top 3 maiores gastos")
for _, linha in top3.iterrows():
    data_fmt = linha["data"].strftime("%d/%m/%Y")
    print(f"   {data_fmt}  |  {linha['categoria']:<12} |  R$ {linha['valor']:>10,.2f}  |  {linha['status']}")

print("\n>> Registros por status")
for status, qtd in contagem_status.items():
    print(f"   {status:<10} {qtd} registros")

print("\n" + "=" * 60)
print(f"Total geral no período: R$ {df['valor'].sum():,.2f}")
print("=" * 60)

# ============================================================
# ETAPA 6 - GRAFICO
# ============================================================
# Escolhi o gráfico por categoria porque é o que responde melhor
# "pra onde está indo o dinheiro", que é a pergunta mais direta
# que dá pra fazer com esses dados.
plt.figure(figsize=(9, 5))
total_por_categoria.plot(kind="bar", color="#4C72B0")
plt.title("Total de gastos por categoria")
plt.xlabel("Categoria")
plt.ylabel("Valor (R$)")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("grafico.png")
print("\nGráfico salvo como 'grafico.png'")
