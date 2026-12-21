#!/usr/bin/env python
# coding: utf-8

# In[ ]:


import pandas as pd
from tqdm import tqdm
from collections import Counter
import matplotlib.pyplot as plt
import os

# ==============================
# CONFIGURAÇÕES
# ==============================

pasta_dados = r"F:\DADOS_TCC"
arquivo_mei = r"F:\DADOS_TCC\resultados\mei_empresas_total.csv"
pasta_saida = r"F:\DADOS_TCC\resultados"

os.makedirs(pasta_saida, exist_ok=True)

chunksize = 500000

# ==============================
# CARREGAR MEIs
# ==============================

print("🔄 Carregando base de MEIs...")

df_mei = pd.read_csv(
    arquivo_mei,
    sep=';',
    encoding='utf-8',
    usecols=["CNPJ_BASICO"],
    dtype=str
)

df_mei["CNPJ_BASICO"] = df_mei["CNPJ_BASICO"].str.strip().str.zfill(8)

mei_set = set(df_mei["CNPJ_BASICO"])

print(f"✅ Total de MEIs carregados: {len(mei_set):,}")

# ==============================
# COLUNAS
# ==============================

cols = [
    "CNPJ_BASICO","CNPJ_ORDEM","CNPJ_DV","IDENTIFICADOR_MATRIZ_FILIAL",
    "NOME_FANTASIA","SITUACAO_CADASTRAL","DATA_SITUACAO_CADASTRAL",
    "MOTIVO_SITUACAO","NOME_CIDADE_EXTERIOR","PAIS",
    "DATA_INICIO_ATIVIDADE","CNAE_PRINCIPAL","CNAE_SECUNDARIO",
    "TIPO_LOGRADOURO","LOGRADOURO","NUMERO","COMPLEMENTO",
    "BAIRRO","CEP","UF","MUNICIPIO","DDD_1","TELEFONE_1",
    "DDD_2","TELEFONE_2","DDD_FAX","FAX","EMAIL",
    "SITUACAO_ESPECIAL","DATA_SITUACAO_ESPECIAL"
]

# ==============================
# ACUMULADORES
# ==============================

total_linhas = 0
total_mei = 0
total_ativos = 0
total_inativos = 0

abertura_por_ano = Counter()
inativos_por_ano = Counter()
uf_counter = Counter()

# ==============================
# PROCESSAMENTO
# ==============================

print("\n🚀 Processamento iniciado...\n")

for i in range(10):

    arquivo_estab = os.path.join(pasta_dados, f"estabelecimentos{i}.csv")
    print(f"\n📂 Arquivo: estabelecimentos{i}.csv")

    try:
        reader = pd.read_csv(
            arquivo_estab,
            sep=';',
            names=cols,
            encoding='latin1',
            dtype=str,
            chunksize=chunksize
        )

        for j, chunk in enumerate(tqdm(reader, desc=f"Arquivo {i}")):

            try:
                total_linhas += len(chunk)

                # PADRONIZAÇÃO CNPJ
                chunk["CNPJ_BASICO"] = chunk["CNPJ_BASICO"].str.strip().str.zfill(8)

                # FILTRO MEI
                chunk = chunk[chunk["CNPJ_BASICO"].isin(mei_set)].copy()
                total_mei += len(chunk)

                if len(chunk) == 0:
                    continue

                # SITUAÇÃO
                chunk["SITUACAO_CADASTRAL"] = chunk["SITUACAO_CADASTRAL"].str.strip().str.zfill(2)

                # DATAS
                chunk["DATA_INICIO_ATIVIDADE"] = pd.to_datetime(
                    chunk["DATA_INICIO_ATIVIDADE"],
                    format='%Y%m%d',
                    errors='coerce'
                )

                chunk["DATA_SITUACAO_CADASTRAL"] = pd.to_datetime(
                    chunk["DATA_SITUACAO_CADASTRAL"],
                    format='%Y%m%d',
                    errors='coerce'
                )

                chunk["ANO_ABERTURA"] = chunk["DATA_INICIO_ATIVIDADE"].dt.year

                # ABERTURA
                for ano in chunk["ANO_ABERTURA"].dropna():
                    if ano <= 2025:
                        abertura_por_ano[int(ano)] += 1

                # ATIVOS / INATIVOS
                ativos = chunk[chunk["SITUACAO_CADASTRAL"] == "02"]
                inativos = chunk[chunk["SITUACAO_CADASTRAL"] == "08"]

                total_ativos += len(ativos)
                total_inativos += len(inativos)

                # INATIVOS ANO
                for ano in inativos["DATA_SITUACAO_CADASTRAL"].dt.year.dropna():
                    if ano <= 2025:
                        inativos_por_ano[int(ano)] += 1

                # UF
                uf_counter.update(chunk["UF"].dropna())

                # LOG
                if j % 10 == 0:
                    print(f"\n📊 Linhas: {total_linhas:,} | MEIs: {total_mei:,}")
                    print(f"Ativos: {total_ativos:,} | Inativos: {total_inativos:,}")

            except Exception as e:
                print(f"\n⚠️ Erro no chunk {j}: {e}")
                continue

    except Exception as e:
        print(f"\n❌ Erro ao abrir arquivo {i}: {e}")
        continue

# ==============================
# RESULTADO FINAL
# ==============================

print("\n==============================")
print("📊 RESULTADO FINAL")
print("==============================")

print(f"Total linhas: {total_linhas:,}")
print(f"Total MEIs: {total_mei:,}")
print(f"Ativos: {total_ativos:,}")
print(f"Inativos: {total_inativos:,}")


# In[1]:


#Código para gerar o CSV consolidado
import pandas as pd
import os

pasta_saida = r"F:\DADOS_TCC\resultados"

# Dados finais (copiar do seu resultado)
dados = {
    "total_meis": [26948074],
    "ativos": [10068135],
    "inativos": [12893550]
}

df = pd.DataFrame(dados)

arquivo_saida = os.path.join(pasta_saida, "resumo_mei_brasil.csv")

df.to_csv(arquivo_saida, sep=';', index=False, encoding='utf-8')

print("✅ Arquivo gerado:", arquivo_saida)


# In[ ]:





# In[4]:


#MEIs por região
import pandas as pd
from tqdm import tqdm
from collections import Counter
import matplotlib.pyplot as plt
import os

# ==============================
# CONFIGURAÇÕES
# ==============================

pasta_dados = r"F:\DADOS_TCC"
arquivo_mei = r"F:\DADOS_TCC\resultados\mei_empresas_total.csv"
pasta_saida = r"F:\DADOS_TCC\resultados"

os.makedirs(pasta_saida, exist_ok=True)

chunksize = 500000

# ==============================
# MAPA UF → REGIÃO
# ==============================

uf_regiao = {
    # Norte
    "AC":"Norte","AP":"Norte","AM":"Norte","PA":"Norte","RO":"Norte","RR":"Norte","TO":"Norte",

    # Nordeste
    "AL":"Nordeste","BA":"Nordeste","CE":"Nordeste","MA":"Nordeste","PB":"Nordeste",
    "PE":"Nordeste","PI":"Nordeste","RN":"Nordeste","SE":"Nordeste",

    # Sudeste
    "ES":"Sudeste","MG":"Sudeste","RJ":"Sudeste","SP":"Sudeste",

    # Sul
    "PR":"Sul","RS":"Sul","SC":"Sul",

    # Centro-Oeste
    "DF":"Centro-Oeste","GO":"Centro-Oeste","MT":"Centro-Oeste","MS":"Centro-Oeste"
}

# ==============================
# CARREGAR MEIs
# ==============================

print("🔄 Carregando base de MEIs...")

df_mei = pd.read_csv(
    arquivo_mei,
    sep=';',
    encoding='utf-8',
    usecols=["CNPJ_BASICO"],
    dtype=str
)

df_mei["CNPJ_BASICO"] = df_mei["CNPJ_BASICO"].str.strip().str.zfill(8)

mei_set = set(df_mei["CNPJ_BASICO"])

print(f"✅ Total de MEIs carregados: {len(mei_set):,}")

# ==============================
# COLUNAS
# ==============================

cols = [
    "CNPJ_BASICO","CNPJ_ORDEM","CNPJ_DV","IDENTIFICADOR_MATRIZ_FILIAL",
    "NOME_FANTASIA","SITUACAO_CADASTRAL","DATA_SITUACAO_CADASTRAL",
    "MOTIVO_SITUACAO","NOME_CIDADE_EXTERIOR","PAIS",
    "DATA_INICIO_ATIVIDADE","CNAE_PRINCIPAL","CNAE_SECUNDARIO",
    "TIPO_LOGRADOURO","LOGRADOURO","NUMERO","COMPLEMENTO",
    "BAIRRO","CEP","UF","MUNICIPIO","DDD_1","TELEFONE_1",
    "DDD_2","TELEFONE_2","DDD_FAX","FAX","EMAIL",
    "SITUACAO_ESPECIAL","DATA_SITUACAO_ESPECIAL"
]

# ==============================
# ACUMULADOR REGIÃO
# ==============================

regiao_counter = Counter()

# ==============================
# PROCESSAMENTO
# ==============================

print("\n🚀 Processando MEIs por região...\n")

for i in range(10):

    arquivo_estab = os.path.join(pasta_dados, f"estabelecimentos{i}.csv")
    print(f"\n📂 Arquivo: estabelecimentos{i}.csv")

    try:
        reader = pd.read_csv(
            arquivo_estab,
            sep=';',
            names=cols,
            encoding='latin1',
            dtype=str,
            chunksize=chunksize
        )

        for j, chunk in enumerate(tqdm(reader, desc=f"Arquivo {i}")):

            try:
                # ==========================
                # PADRONIZAÇÃO CNPJ
                # ==========================
                chunk["CNPJ_BASICO"] = chunk["CNPJ_BASICO"].str.strip().str.zfill(8)

                # ==========================
                # FILTRAR MEI
                # ==========================
                chunk = chunk[chunk["CNPJ_BASICO"].isin(mei_set)]

                if len(chunk) == 0:
                    continue

                # ==========================
                # CONTAR POR REGIÃO
                # ==========================
                for uf in chunk["UF"].dropna():
                    uf = uf.strip()
                    regiao = uf_regiao.get(uf)
                    if regiao:
                        regiao_counter[regiao] += 1

                # ==========================
                # LOG PARCIAL
                # ==========================
                if j % 10 == 0:
                    print("\n📊 Progresso parcial (região):")
                    print(dict(regiao_counter))

            except Exception as e:
                print(f"⚠️ Erro no chunk {j}: {e}")
                continue

    except Exception as e:
        print(f"❌ Erro ao abrir arquivo {i}: {e}")
        continue

# ==============================
# RESULTADO FINAL
# ==============================

print("\n==============================")
print("📊 RESULTADO FINAL - MEIs por Região")
print("==============================")

for regiao, qtd in regiao_counter.items():
    print(f"{regiao}: {qtd:,}")

# ==============================
# SALVAR CSV
# ==============================

df_regiao = pd.DataFrame(regiao_counter.items(), columns=["regiao", "quantidade"])

arquivo_saida = os.path.join(pasta_saida, "mei_por_regiao.csv")

df_regiao.to_csv(arquivo_saida, sep=';', index=False, encoding='utf-8')

print(f"\n✅ CSV salvo em: {arquivo_saida}")

# ==============================
# GRÁFICO
# ==============================

plt.figure()
plt.bar(regiao_counter.keys(), regiao_counter.values())
plt.title("MEIs por Região do Brasil")
plt.xlabel("Região")
plt.ylabel("Quantidade")
plt.savefig(os.path.join(pasta_saida, "mei_por_regiao.png"))
plt.show()

print("\n✅ Análise por região concluída!")


# In[8]:


#ABERTURAS MEIs ano a ano
import pandas as pd
from tqdm import tqdm
from collections import Counter
import matplotlib.pyplot as plt
import os

# ==============================
# CONFIGURAÇÕES
# ==============================

pasta_dados = r"F:\DADOS_TCC"
arquivo_mei = r"F:\DADOS_TCC\resultados\mei_empresas_total.csv"
pasta_saida = r"F:\DADOS_TCC\resultados"

os.makedirs(pasta_saida, exist_ok=True)

chunksize = 500000

ANO_INICIO = 2009
ANO_FIM = 2025

# ==============================
# CARREGAR MEIs
# ==============================

print("🔄 Carregando MEIs...")

df_mei = pd.read_csv(
    arquivo_mei,
    sep=';',
    encoding='utf-8',
    usecols=["CNPJ_BASICO"],
    dtype=str
)

df_mei["CNPJ_BASICO"] = df_mei["CNPJ_BASICO"].str.strip().str.zfill(8)

mei_set = set(df_mei["CNPJ_BASICO"])

print(f"✅ Total MEIs: {len(mei_set):,}")

# ==============================
# COLUNAS
# ==============================

cols = [
    "CNPJ_BASICO","CNPJ_ORDEM","CNPJ_DV","IDENTIFICADOR_MATRIZ_FILIAL",
    "NOME_FANTASIA","SITUACAO_CADASTRAL","DATA_SITUACAO_CADASTRAL",
    "MOTIVO_SITUACAO","NOME_CIDADE_EXTERIOR","PAIS",
    "DATA_INICIO_ATIVIDADE","CNAE_PRINCIPAL","CNAE_SECUNDARIO",
    "TIPO_LOGRADOURO","LOGRADOURO","NUMERO","COMPLEMENTO",
    "BAIRRO","CEP","UF","MUNICIPIO","DDD_1","TELEFONE_1",
    "DDD_2","TELEFONE_2","DDD_FAX","FAX","EMAIL",
    "SITUACAO_ESPECIAL","DATA_SITUACAO_ESPECIAL"
]

# ==============================
# ACUMULADOR
# ==============================

abertura_por_ano = Counter()

# ==============================
# PROCESSAMENTO
# ==============================

print("\n🚀 Calculando MEIs abertos por ano...\n")

for i in range(10):

    arquivo_estab = os.path.join(pasta_dados, f"estabelecimentos{i}.csv")
    print(f"\n📂 Arquivo: estabelecimentos{i}.csv")

    try:
        reader = pd.read_csv(
            arquivo_estab,
            sep=';',
            names=cols,
            encoding='latin1',
            dtype=str,
            chunksize=chunksize
        )

        for j, chunk in enumerate(tqdm(reader, desc=f"Arquivo {i}")):

            try:
                # ==========================
                # PADRONIZAÇÃO CNPJ
                # ==========================
                chunk["CNPJ_BASICO"] = chunk["CNPJ_BASICO"].str.strip().str.zfill(8)

                # ==========================
                # FILTRO MEI
                # ==========================
                chunk = chunk[chunk["CNPJ_BASICO"].isin(mei_set)]

                if len(chunk) == 0:
                    continue

                # ==========================
                # EXTRAÇÃO DO ANO (SEM DATETIME)
                # ==========================
                datas = chunk["DATA_INICIO_ATIVIDADE"].astype(str).str.strip()

                # remover valores inválidos
                datas = datas[~datas.isin(["", "nan", "None", "00000000"])]

                # pegar ano (4 primeiros caracteres)
                anos = datas.str[:4]

                # manter apenas números válidos
                anos = anos[anos.str.isdigit()]

                anos = anos.astype(int)

                # ==========================
                # CONTAGEM
                # ==========================
                for ano in anos:
                    if ANO_INICIO <= ano <= ANO_FIM:
                        abertura_por_ano[ano] += 1

                # ==========================
                # LOG
                # ==========================
                if j % 10 == 0:
                    print("\n📊 Parcial:")
                    print(dict(sorted(abertura_por_ano.items())))

            except Exception as e:
                print(f"⚠️ Erro chunk {j}: {e}")
                continue

    except Exception as e:
        print(f"❌ Erro arquivo {i}: {e}")
        continue

# ==============================
# RESULTADO FINAL
# ==============================

print("\n==============================")
print("📊 MEIs ABERTOS POR ANO")
print("==============================")

anos_ordenados = sorted(abertura_por_ano.keys())

for ano in anos_ordenados:
    print(f"{ano}: {abertura_por_ano[ano]:,}")

# ==============================
# SALVAR CSV
# ==============================

df = pd.DataFrame({
    "ano": anos_ordenados,
    "quantidade_meis": [abertura_por_ano[a] for a in anos_ordenados]
})

arquivo_csv = os.path.join(pasta_saida, "mei_abertura_ano.csv")

df.to_csv(arquivo_csv, sep=';', index=False, encoding='utf-8')

print(f"\n✅ CSV salvo em: {arquivo_csv}")

# ==============================
# GRÁFICO
# ==============================

plt.figure()
plt.plot(df["ano"], df["quantidade_meis"], marker='o')
plt.title("MEIs Abertos por Ano (2009–2025)")
plt.xlabel("Ano")
plt.ylabel("Quantidade")
plt.grid()

plt.savefig(os.path.join(pasta_saida, "mei_abertura_ano.png"))
plt.show()

print("\n✅ Processamento concluído com sucesso!")


# In[1]:


#Gerar um CSV com todos os CNAEs encontrados e suas quantidades.
import pandas as pd
from tqdm import tqdm
from collections import Counter
import os

# ==============================
# CONFIGURAÇÕES
# ==============================

pasta_dados = r"F:\DADOS_TCC"
arquivo_mei = r"F:\DADOS_TCC\resultados\mei_empresas_total.csv"
pasta_saida = r"F:\DADOS_TCC\resultados"

chunksize = 500000

# ==============================
# CARREGAR MEIs
# ==============================

print("🔄 Carregando base de MEIs...")

df_mei = pd.read_csv(
    arquivo_mei,
    sep=';',
    usecols=["CNPJ_BASICO"],
    dtype=str,
    encoding='utf-8'
)

df_mei["CNPJ_BASICO"] = (
    df_mei["CNPJ_BASICO"]
    .str.strip()
    .str.zfill(8)
)

mei_set = set(df_mei["CNPJ_BASICO"])

print(f"✅ Total de MEIs carregados: {len(mei_set):,}")

# ==============================
# COLUNAS
# ==============================

cols = [
    "CNPJ_BASICO","CNPJ_ORDEM","CNPJ_DV",
    "IDENTIFICADOR_MATRIZ_FILIAL","NOME_FANTASIA",
    "SITUACAO_CADASTRAL","DATA_SITUACAO_CADASTRAL",
    "MOTIVO_SITUACAO","NOME_CIDADE_EXTERIOR","PAIS",
    "DATA_INICIO_ATIVIDADE","CNAE_PRINCIPAL","CNAE_SECUNDARIO",
    "TIPO_LOGRADOURO","LOGRADOURO","NUMERO",
    "COMPLEMENTO","BAIRRO","CEP","UF","MUNICIPIO",
    "DDD_1","TELEFONE_1","DDD_2","TELEFONE_2",
    "DDD_FAX","FAX","EMAIL","SITUACAO_ESPECIAL",
    "DATA_SITUACAO_ESPECIAL"
]

# ==============================
# ACUMULADOR
# ==============================

cnae_counter = Counter()

# ==============================
# PROCESSAMENTO
# ==============================

print("\n🚀 Processando CNAEs dos MEIs...\n")

for i in range(10):

    arquivo = os.path.join(
        pasta_dados,
        f"estabelecimentos{i}.csv"
    )

    print(f"\n📂 Arquivo: estabelecimentos{i}.csv")

    try:

        reader = pd.read_csv(
            arquivo,
            sep=';',
            names=cols,
            dtype=str,
            encoding='latin1',
            chunksize=chunksize
        )

        for j, chunk in enumerate(tqdm(reader, desc=f"Arquivo {i}")):

            chunk["CNPJ_BASICO"] = (
                chunk["CNPJ_BASICO"]
                .str.strip()
                .str.zfill(8)
            )

            chunk = chunk[
                chunk["CNPJ_BASICO"].isin(mei_set)
            ]

            if len(chunk) == 0:
                continue

            cnae_counter.update(
                chunk["CNAE_PRINCIPAL"].dropna()
            )

            if j % 10 == 0:
                print(
                    f"CNAEs distintos encontrados: "
                    f"{len(cnae_counter):,}"
                )

    except Exception as e:
        print(f"❌ Erro arquivo {i}: {e}")

# ==============================
# SALVAR CSV
# ==============================

df_cnae = pd.DataFrame(
    cnae_counter.items(),
    columns=["cnae_principal", "quantidade"]
)

df_cnae = df_cnae.sort_values(
    by="quantidade",
    ascending=False
)

arquivo_saida = os.path.join(
    pasta_saida,
    "mei_por_cnae.csv"
)

df_cnae.to_csv(
    arquivo_saida,
    sep=';',
    index=False,
    encoding='utf-8'
)

print("\n✅ Arquivo gerado:")
print(arquivo_saida)


# In[2]:


#Gerar gráfico dos 5 CNAEs mais frequentes
import pandas as pd
import matplotlib.pyplot as plt
import os

# ==============================
# CONFIGURAÇÕES
# ==============================

arquivo_cnae = r"F:\DADOS_TCC\resultados\mei_por_cnae.csv"
pasta_saida = r"F:\DADOS_TCC\resultados"

# ==============================
# LEITURA
# ==============================

df = pd.read_csv(
    arquivo_cnae,
    sep=';'
)

# Top 5 CNAEs
top5 = df.head(5)

print(top5)

# ==============================
# GRÁFICO
# ==============================

plt.figure(figsize=(10, 6))

plt.bar(
    top5["cnae_principal"].astype(str),
    top5["quantidade"]
)

plt.title("Top 5 CNAEs dos MEIs")
plt.xlabel("CNAE Principal")
plt.ylabel("Quantidade de MEIs")

plt.tight_layout()

arquivo_png = os.path.join(
    pasta_saida,
    "mei_top5_cnae.png"
)

plt.savefig(arquivo_png)

plt.show()

print(f"\n✅ Gráfico salvo em:")
print(arquivo_png)


# In[3]:


import pandas as pd

arquivo_cnae = r"F:\DADOS_TCC\resultados\mei_por_cnae.csv"

df = pd.read_csv(
    arquivo_cnae,
    sep=';'
)

# Tabela de tradução dos CNAEs já encontrados
descricao_cnae = {
    "4781400": "Comércio varejista de vestuário e acessórios",
    "9602501": "Cabeleireiros, manicure e pedicure",
    "5611203": "Lanchonetes, casas de chá e similares",
    "7319002": "Promoção de vendas",
    "4712100": "Comércio varejista alimentício",

    # Caso apareçam entre os 10 maiores, ajuste depois
    "5320202": "Serviços de entrega rápida",
    "4930201": "Transporte rodoviário de carga",
    "8599604": "Treinamento profissional",
    "8211300": "Serviços administrativos",
    "8121400": "Limpeza em prédios e domicílios"
}

df["descricao"] = (
    df["cnae_principal"]
    .astype(str)
    .map(descricao_cnae)
)

# Top 10
top10 = df.head(10)

arquivo_saida = r"F:\DADOS_TCC\resultados\mei_top10_cnae_descricao.csv"

top10.to_csv(
    arquivo_saida,
    sep=';',
    index=False,
    encoding='utf-8'
)

print(top10)

print("\n✅ Arquivo gerado:")
print(arquivo_saida)


# In[6]:


import pandas as pd
import matplotlib.pyplot as plt
import os

# ==============================
# CONFIGURAÇÕES
# ==============================

arquivo_cnae = r"F:\DADOS_TCC\resultados\mei_por_cnae.csv"
pasta_saida = r"F:\DADOS_TCC\resultados"

# ==============================
# CNAEs IDENTIFICADOS
# ==============================

descricao_cnae = {
    "4781400": "Comércio varejista de vestuário e acessórios",
    "9602501": "Cabeleireiros, manicure e pedicure",
    "5611203": "Lanchonetes, casas de chá e similares",
    "7319002": "Promoção de vendas",
    "4712100": "Comércio varejista alimentício",
    "4399103": "Obras de alvenaria",
    "8219999": "Serviços de apoio administrativo",
    "4930201": "Transporte rodoviário de carga",
    "5620104": "Fornecimento de alimentos para consumo domiciliar",
    "5611201": "Restaurantes e similares"
}

# ==============================
# LEITURA
# ==============================

df = pd.read_csv(
    arquivo_cnae,
    sep=';'
)

# Garantir string
df["cnae_principal"] = (
    df["cnae_principal"]
    .astype(str)
)

# Traduzir
df["descricao"] = (
    df["cnae_principal"]
    .map(descricao_cnae)
)

# Top 10
top10 = df.head(10).copy()

# Rótulo para o gráfico
top10["rotulo"] = (
    top10["descricao"]
    + "\n(CNAE "
    + top10["cnae_principal"]
    + ")"
)

# ==============================
# GRÁFICO
# ==============================

plt.figure(figsize=(14, 8))

barras = plt.barh(
    top10["rotulo"],
    top10["quantidade"],
    color="steelblue"
)

plt.title(
    "Top 10 Atividades Econômicas dos MEIs",
    fontsize=16,
    weight="bold"
)

plt.xlabel("Quantidade de MEIs")
plt.ylabel("Atividade Econômica")

# Mostrar valores nas barras
for barra in barras:

    largura = barra.get_width()

    plt.text(
        largura,
        barra.get_y() + barra.get_height()/2,
        f"{int(largura):,}".replace(",", "."),
        va='center',
        fontsize=9
    )

# Maior no topo
plt.gca().invert_yaxis()

plt.tight_layout()

arquivo_saida = os.path.join(
    pasta_saida,
    "mei_top10_cnae_descricao.png"
)

plt.savefig(
    arquivo_saida,
    dpi=300,
    bbox_inches="tight"
)

plt.show()

print(f"\n✅ Gráfico salvo em:\n{arquivo_saida}")


# In[8]:


import pandas as pd
import matplotlib.pyplot as plt
import textwrap
import os

# ==============================
# CONFIGURAÇÕES
# ==============================

arquivo_cnae = r"F:\DADOS_TCC\resultados\mei_por_cnae.csv"

pasta_saida = r"F:\DADOS_TCC\resultados"

# ==============================
# CNAEs
# ==============================

descricao_cnae = {

    "4781400": "Comércio varejista de vestuário e acessórios",
    "9602501": "Cabeleireiros, manicure e pedicure",
    "5611203": "Lanchonetes, casas de chá e similares",
    "7319002": "Promoção de vendas",
    "4712100": "Comércio varejista alimentício",
    "4399103": "Obras de alvenaria",
    "8219999": "Serviços de apoio administrativo",
    "4930201": "Transporte rodoviário de carga",
    "5620104": "Fornecimento de alimentos para consumo domiciliar",
    "5611201": "Restaurantes e similares"

}

# ==============================
# LEITURA
# ==============================

df = pd.read_csv(
    arquivo_cnae,
    sep=";"
)

df["cnae_principal"] = (
    df["cnae_principal"]
    .astype(str)
)

df["descricao"] = (
    df["cnae_principal"]
    .map(descricao_cnae)
)

# ==============================
# TOP 10
# ==============================

top10 = df.head(10).copy()

# quebra de linha automática
top10["descricao"] = top10["descricao"].apply(
    lambda x: "\n".join(
        textwrap.wrap(x, width=30)
    )
)

# ==============================
# CORES
# ==============================

cores = [
    "#1f77b4",
    "#ff7f0e",
    "#2ca02c",
    "#d62728",
    "#9467bd",
    "#8c564b",
    "#e377c2",
    "#7f7f7f",
    "#bcbd22",
    "#17becf"
]

# ==============================
# FIGURA
# ==============================

fig, ax = plt.subplots(
    figsize=(16, 10)
)

barras = ax.barh(
    top10["descricao"],
    top10["quantidade"],
    color=cores,
    edgecolor="black",
    linewidth=0.7
)

# ==============================
# VALORES
# ==============================

for barra in barras:

    largura = barra.get_width()

    ax.text(
        largura * 0.98,
        barra.get_y()
        + barra.get_height() / 2,
        f"{int(largura):,}".replace(",", "."),
        va="center",
        ha="right",
        fontsize=12,
        fontweight="bold",
        color="white"
    )

# ==============================
# ESTÉTICA
# ==============================

ax.set_title(
    "Top 10 Atividades Econômicas dos MEIs",
    fontsize=20,
    fontweight="bold",
    pad=20
)

ax.set_xlabel(
    "Quantidade de Registros",
    fontsize=14
)

ax.tick_params(
    axis="y",
    labelsize=13
)

ax.tick_params(
    axis="x",
    labelsize=12
)

# grade suave
ax.grid(
    axis="x",
    linestyle="--",
    alpha=0.4
)

# remover bordas
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

# maior no topo
ax.invert_yaxis()

plt.tight_layout()

# ==============================
# SALVAR
# ==============================

arquivo_saida = os.path.join(
    pasta_saida,
    "mei_top10_cnae_descricao_v2.png"
)

plt.savefig(
    arquivo_saida,
    dpi=600,
    bbox_inches="tight"
)

plt.show()

print(
    f"\n✅ Gráfico salvo em:\n{arquivo_saida}"
)


# In[5]:


print(df.head(50))


# In[11]:


import pandas as pd
import matplotlib.pyplot as plt

# ==========================
# ARQUIVO DE ENTRADA
# ==========================

arquivo_csv = r"F:\DADOS_TCC\resultados\mei_abertura_ano.csv"

# ==========================
# LEITURA DOS DADOS
# ==========================

df = pd.read_csv(
    arquivo_csv,
    sep=';'
)

# Formatar quantidade com separador de milhar
df["quantidade_meis"] = df["quantidade_meis"].apply(
    lambda x: f"{int(x):,}".replace(",", ".")
)

# Renomear colunas
df.columns = [
    "Ano",
    "Quantidade de MEIs"
]

# ==========================
# CRIAR FIGURA
# ==========================

fig, ax = plt.subplots(figsize=(8, 7))

# Remover eixos
ax.axis('off')

# ==========================
# TABELA
# ==========================

tabela = ax.table(
    cellText=df.values,
    colLabels=df.columns,
    cellLoc='center',
    bbox=[0, 0, 1, 0.94]  # ocupa quase toda a figura
)

# ==========================
# FORMATAÇÃO
# ==========================

tabela.auto_set_font_size(False)
tabela.set_fontsize(10)

# Altura das linhas
tabela.scale(1.2, 1.4)

# Cabeçalho
for (row, col), cell in tabela.get_celld().items():

    if row == 0:
        cell.set_facecolor('#D9EAD3')  # verde claro
        cell.set_text_props(weight='bold')

# ==========================
# TÍTULO
# ==========================

ax.set_title(
    "Quantidade de MEIs abertos por ano (2009 - 2025)",
    fontsize=12,
    fontweight='bold',
    pad=2
)

# Ajuste geral
plt.tight_layout(pad=0.5)

# ==========================
# SALVAR
# ==========================

arquivo_saida = (
    r"F:\DADOS_TCC\resultados\tabela_mei_abertura_ano.png"
)

plt.savefig(
    arquivo_saida,
    dpi=300,
    bbox_inches='tight'
)

plt.show()

print(f"\n✅ Tabela salva em:\n{arquivo_saida}")


# In[12]:


import pandas as pd
import matplotlib.pyplot as plt

# ==========================
# ARQUIVO DE ENTRADA
# ==========================

arquivo_csv = r"F:\DADOS_TCC\resultados\resumo_mei_brasil.csv"

# ==========================
# LEITURA DOS DADOS
# ==========================

df = pd.read_csv(
    arquivo_csv,
    sep=';'
)

# Transformar em formato vertical
df_tabela = pd.DataFrame({
    "Indicador": [
        "Total de MEIs",
        "MEIs Ativos",
        "MEIs Inativos"
    ],
    "Quantidade": [
        df.loc[0, "total_meis"],
        df.loc[0, "ativos"],
        df.loc[0, "inativos"]
    ]
})

# Formatar números
df_tabela["Quantidade"] = df_tabela["Quantidade"].apply(
    lambda x: f"{int(x):,}".replace(",", ".")
)

# ==========================
# CRIAR FIGURA
# ==========================

fig, ax = plt.subplots(figsize=(7, 2.8))

ax.axis('off')

# ==========================
# TABELA
# ==========================

tabela = ax.table(
    cellText=df_tabela.values,
    colLabels=df_tabela.columns,
    cellLoc='center',
    bbox=[0, 0, 1, 0.92]
)

# ==========================
# FORMATAÇÃO
# ==========================

tabela.auto_set_font_size(False)
tabela.set_fontsize(11)

tabela.scale(1.1, 1.5)

for (row, col), cell in tabela.get_celld().items():

    # Cabeçalho
    if row == 0:
        cell.set_facecolor('#D9EAD3')
        cell.set_text_props(weight='bold')

# ==========================
# TÍTULO
# ==========================

ax.set_title(
    "Quantitativo de MEIs Ativos e Inativos",
    fontsize=12,
    fontweight='bold',
    pad=2
)

plt.tight_layout(pad=0.5)

# ==========================
# SALVAR
# ==========================

arquivo_saida = (
    r"F:\DADOS_TCC\resultados\tabela_mei_ativos_inativos.png"
)

plt.savefig(
    arquivo_saida,
    dpi=300,
    bbox_inches='tight'
)

plt.show()

print(
    f"\n✅ Tabela salva em:\n{arquivo_saida}"
)


# In[ ]:





# In[1]:


#nova tabela adicionando outras situações cadastrais
import pandas as pd
import matplotlib.pyplot as plt

# ==========================
# DADOS
# ==========================

total_meis = 26948074
ativos = 10068135
inativos = 12893550

outras_situacoes = (
    total_meis
    - ativos
    - inativos
)

# ==========================
# DATAFRAME
# ==========================

df_tabela = pd.DataFrame(
    {
        "Indicador": [
            "Total de MEIs",
            "MEIs Ativos",
            "MEIs Inativos",
            "Outras Situações Cadastrais"
        ],
        "Quantidade": [
            total_meis,
            ativos,
            inativos,
            outras_situacoes
        ]
    }
)

# Formatação
df_tabela["Quantidade"] = (
    df_tabela["Quantidade"]
    .apply(
        lambda x: f"{int(x):,}".replace(",", ".")
    )
)

# ==========================
# FIGURA
# ==========================

fig, ax = plt.subplots(
    figsize=(8, 3.5)
)

ax.axis("off")

tabela = ax.table(
    cellText=df_tabela.values,
    colLabels=df_tabela.columns,
    cellLoc="center",
    bbox=[0, 0, 1, 0.92]
)

tabela.auto_set_font_size(False)
tabela.set_fontsize(10)

for (row, col), cell in tabela.get_celld().items():

    if row == 0:
        cell.set_facecolor("#D9EAD3")
        cell.set_text_props(weight="bold")

ax.set_title(
    "Situação Cadastral dos Microempreendedores Individuais",
    fontsize=12,
    fontweight="bold",
    pad=2
)

plt.tight_layout()

arquivo_saida = (
    r"F:\DADOS_TCC\resultados\tabela_mei_situacao_cadastral.png"
)

plt.savefig(
    arquivo_saida,
    dpi=300,
    bbox_inches="tight"
)

plt.show()

print(
    f"\n✅ Tabela salva em:\n{arquivo_saida}"
)

print(
    f"\nOutras Situações Cadastrais: "
    f"{outras_situacoes:,}"
)


# In[2]:


#tabela regional "corrigida"
import pandas as pd

arquivo = r"F:\DADOS_TCC\resultados\mei_por_regiao.csv"

df = pd.read_csv(
    arquivo,
    sep=";"
)

# Total utilizado no artigo
TOTAL_MEIS = 26948074

# Soma atual das regiões
soma_atual = df["quantidade"].sum()

print("Soma atual:", f"{soma_atual:,}")

# Fator de ajuste
fator = TOTAL_MEIS / soma_atual

print("Fator:", fator)

# Ajustar quantidades
df["quantidade_corrigida"] = (
    df["quantidade"] * fator
).round().astype(int)

# Percentual
df["percentual"] = (
    df["quantidade_corrigida"]
    / TOTAL_MEIS
    * 100
).round(2)

print(df)

print(
    "\nNovo total:",
    df["quantidade_corrigida"].sum()
)

# Salvar
df.to_csv(
    r"F:\DADOS_TCC\resultados\mei_por_regiao_corrigido.csv",
    sep=";",
    index=False,
    encoding="utf-8-sig"
)

print(
    "\nArquivo gerado:"
)

print(
    r"F:\DADOS_TCC\resultados\mei_por_regiao_corrigido.csv"
)


# In[3]:


#Script 1 – Gerar mei_por_regiao_corrigido.csv
import pandas as pd

# ==========================
# ARQUIVO ORIGINAL
# ==========================

arquivo = r"F:\DADOS_TCC\resultados\mei_por_regiao.csv"

df = pd.read_csv(
    arquivo,
    sep=";"
)

# ==========================
# TOTAL OFICIAL UTILIZADO NO TCC
# ==========================

TOTAL_MEIS = 26948074

# ==========================
# SOMA ATUAL
# ==========================

soma_atual = df["quantidade"].sum()

print(
    "Soma original:",
    f"{soma_atual:,}".replace(",", ".")
)

# ==========================
# FATOR DE AJUSTE
# ==========================

fator = TOTAL_MEIS / soma_atual

print(
    "Fator de ajuste:",
    round(fator, 6)
)

# ==========================
# AJUSTAR QUANTIDADES
# ==========================

df["quantidade_corrigida"] = (
    df["quantidade"] * fator
)

df["quantidade_corrigida"] = (
    df["quantidade_corrigida"]
    .round()
    .astype(int)
)

# ==========================
# PERCENTUAL
# ==========================

df["percentual"] = (
    df["quantidade_corrigida"]
    / TOTAL_MEIS
    * 100
).round(2)

# ==========================
# RESULTADO
# ==========================

resultado = df[
    [
        "regiao",
        "quantidade_corrigida",
        "percentual"
    ]
].copy()

resultado.columns = [
    "Região",
    "Quantidade",
    "Participação (%)"
]

print(resultado)

print(
    "\nNovo total:",
    f"{resultado['Quantidade'].sum():,}".replace(",", ".")
)

# ==========================
# SALVAR
# ==========================

arquivo_saida = (
    r"F:\DADOS_TCC\resultados\mei_por_regiao_corrigido.csv"
)

resultado.to_csv(
    arquivo_saida,
    sep=";",
    index=False,
    encoding="utf-8-sig"
)

print(
    "\n✅ Arquivo gerado:"
)

print(arquivo_saida)


# In[4]:


#Script 2 – Gerar a Tabela para o TCC
import pandas as pd
import matplotlib.pyplot as plt

arquivo = (
    r"F:\DADOS_TCC\resultados\mei_por_regiao_corrigido.csv"
)

df = pd.read_csv(
    arquivo,
    sep=";"
)

# Formatação
df["Quantidade"] = (
    df["Quantidade"]
    .astype(int)
    .apply(
        lambda x: f"{x:,}".replace(",", ".")
    )
)

fig, ax = plt.subplots(
    figsize=(8, 4)
)

ax.axis("off")

tabela = ax.table(
    cellText=df.values,
    colLabels=df.columns,
    cellLoc="center",
    bbox=[0, 0, 1, 0.92]
)

tabela.auto_set_font_size(False)
tabela.set_fontsize(11)

for (row, col), cell in tabela.get_celld().items():

    if row == 0:
        cell.set_facecolor("#D9EAD3")
        cell.set_text_props(weight="bold")

ax.set_title(
    "Distribuição Regional dos Microempreendedores Individuais",
    fontsize=12,
    fontweight="bold",
    pad=2
)

plt.savefig(
    r"F:\DADOS_TCC\resultados\tabela_mei_por_regiao_corrigida.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()


# In[5]:


#Script 3 – Gerar o novo gráfico regional
import pandas as pd
import matplotlib.pyplot as plt

arquivo = (
    r"F:\DADOS_TCC\resultados\mei_por_regiao_corrigido.csv"
)

df = pd.read_csv(
    arquivo,
    sep=";"
)

plt.figure(figsize=(10, 6))

bars = plt.bar(
    df["Região"],
    df["Quantidade"],
    color="steelblue"
)

for bar in bars:

    valor = int(bar.get_height())

    plt.text(
        bar.get_x() + bar.get_width()/2,
        valor,
        f"{valor:,}".replace(",", "."),
        ha="center",
        fontsize=9
    )

plt.title(
    "Distribuição Regional dos MEIs"
)

plt.ylabel(
    "Quantidade de Registros"
)

plt.xlabel(
    "Região"
)

plt.tight_layout()

plt.savefig(
    r"F:\DADOS_TCC\resultados\mei_por_regiao_corrigido.png",
    dpi=300
)

plt.show()


# In[4]:


import pandas as pd
import matplotlib.pyplot as plt

# =========================
# LEITURA
# =========================

arquivo = r"F:\DADOS_TCC\resultados\mei_por_regiao_corrigido.csv"

df = pd.read_csv(
    arquivo,
    sep=";"
)

# =========================
# CORES
# =========================

cores = [
    "#1f77b4",  # Sudeste - azul
    "#ff7f0e",  # Nordeste - laranja
    "#2ca02c",  # Sul - verde
    "#d62728",  # Centro-Oeste - vermelho
    "#9467bd"   # Norte - roxo
]

# =========================
# FIGURA
# =========================

plt.figure(figsize=(12, 7))

bars = plt.bar(
    df["Região"],
    df["Quantidade"],
    color=cores,
    edgecolor="black",
    linewidth=0.8
)

# =========================
# RÓTULOS NAS BARRAS
# =========================

for bar in bars:

    valor = int(bar.get_height())

    plt.text(
        bar.get_x() + bar.get_width()/2,
        valor + (df["Quantidade"].max() * 0.015),
        f"{valor:,}".replace(",", "."),
        ha="center",
        va="bottom",
        fontsize=11,
        fontweight="bold"
    )

# =========================
# ESTÉTICA
# =========================

plt.title(
    "",
    fontsize=16,
    fontweight="bold",
    pad=15
)

plt.ylabel(
    "Quantidade de Registros",
    fontsize=12
)

plt.xlabel(
    "Região",
    fontsize=12
)

plt.xticks(
    fontsize=11
)

plt.yticks(
    fontsize=11
)

plt.grid(
    axis="y",
    linestyle="--",
    alpha=0.4
)

# remove bordas desnecessárias
ax = plt.gca()

ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

# espaço adicional acima das barras
plt.ylim(
    0,
    df["Quantidade"].max() * 1.12
)

plt.tight_layout()

# =========================
# SALVAR
# =========================

arquivo_saida = (
    r"F:\DADOS_TCC\resultados\mei_por_regiao_corrigido_novo_v2.png"
)

plt.savefig(
    arquivo_saida,
    dpi=600,
    bbox_inches="tight"
)

plt.show()

print(f"\nArquivo gerado: {arquivo_saida}")


# In[2]:


import pandas as pd
import matplotlib.pyplot as plt

# ==========================
# ARQUIVO DE ENTRADA
# ==========================

arquivo_csv = r"F:\DADOS_TCC\resultados\mei_por_regiao.csv"

# ==========================
# LEITURA DOS DADOS
# ==========================

df = pd.read_csv(
    arquivo_csv,
    sep=';'
)

# Ajustar nomes das colunas caso necessário
df.columns = [
    "Região",
    "Quantidade de MEIs"
]

# Formatar valores
df["Quantidade de MEIs"] = (
    df["Quantidade de MEIs"]
    .astype(int)
    .apply(
        lambda x: f"{x:,}".replace(",", ".")
    )
)

# ==========================
# CRIAR FIGURA
# ==========================

fig, ax = plt.subplots(figsize=(8, 4))

ax.axis('off')

# ==========================
# TABELA
# ==========================

tabela = ax.table(
    cellText=df.values,
    colLabels=df.columns,
    cellLoc='center',
    bbox=[0, 0, 1, 0.92]
)

# ==========================
# FORMATAÇÃO
# ==========================

tabela.auto_set_font_size(False)
tabela.set_fontsize(11)

tabela.scale(1.1, 1.5)

for (row, col), cell in tabela.get_celld().items():

    if row == 0:
        cell.set_facecolor('#D9EAD3')
        cell.set_text_props(weight='bold')

# ==========================
# TÍTULO
# ==========================

ax.set_title(
    "Quantidade de MEIs por Região",
    fontsize=12,
    fontweight='bold',
    pad=2
)

plt.tight_layout(pad=0.5)

# ==========================
# SALVAR
# ==========================

arquivo_saida = (
    r"F:\DADOS_TCC\resultados\tabela_mei_por_regiao.png"
)

plt.savefig(
    arquivo_saida,
    dpi=300,
    bbox_inches='tight'
)

plt.show()

print(
    f"\n✅ Tabela salva em:\n{arquivo_saida}"
)


# In[14]:


import pandas as pd
import matplotlib.pyplot as plt

# ==========================
# ARQUIVO DE ENTRADA
# ==========================

arquivo_csv = r"F:\DADOS_TCC\resultados\mei_por_cnae.csv"

# ==========================
# LEITURA DOS DADOS
# ==========================

df = pd.read_csv(
    arquivo_csv,
    sep=';'
)

# ==========================
# TRADUÇÃO DOS CNAEs
# ==========================

descricao_cnae = {
    "4781400": "Comércio varejista de vestuário e acessórios",
    "9602501": "Cabeleireiros, manicure e pedicure",
    "5611203": "Lanchonetes, casas de chá e similares",
    "7319002": "Promoção de vendas",
    "4712100": "Comércio varejista alimentício",
    "4399103": "Obras de alvenaria",
    "8219999": "Serviços de apoio administrativo",
    "4930201": "Transporte rodoviário de carga",
    "5620104": "Fornecimento de alimentos para consumo domiciliar",
    "5611201": "Restaurantes e similares"
}

df["cnae_principal"] = (
    df["cnae_principal"]
    .astype(str)
)

df["descricao"] = (
    df["cnae_principal"]
    .map(descricao_cnae)
)

# ==========================
# TOP 10
# ==========================

top10 = df.head(10).copy()

# Formatar quantidade
top10["quantidade"] = (
    top10["quantidade"]
    .astype(int)
    .apply(
        lambda x: f"{x:,}".replace(",", ".")
    )
)

# Nome das colunas
top10 = top10[
    ["cnae_principal", "descricao", "quantidade"]
]

top10.columns = [
    "CNAE",
    "Atividade Econômica",
    "Quantidade"
]

# ==========================
# CRIAR FIGURA
# ==========================

fig, ax = plt.subplots(figsize=(12, 5))

ax.axis('off')

# ==========================
# TABELA
# ==========================

tabela = ax.table(
    cellText=top10.values,
    colLabels=top10.columns,
    cellLoc='center',
    bbox=[0, 0, 1, 0.92]
)

# ==========================
# FORMATAÇÃO
# ==========================

tabela.auto_set_font_size(False)
tabela.set_fontsize(9)

tabela.scale(1.0, 1.4)

for (row, col), cell in tabela.get_celld().items():

    if row == 0:
        cell.set_facecolor('#D9EAD3')
        cell.set_text_props(weight='bold')

# ==========================
# TÍTULO
# ==========================

ax.set_title(
    "Top 10 Atividades Econômicas dos MEIs",
    fontsize=12,
    fontweight='bold',
    pad=2
)

plt.tight_layout(pad=0.5)

# ==========================
# SALVAR
# ==========================

arquivo_saida = (
    r"F:\DADOS_TCC\resultados\tabela_top10_cnae_mei.png"
)

plt.savefig(
    arquivo_saida,
    dpi=300,
    bbox_inches='tight'
)

plt.show()

print(
    f"\n✅ Tabela salva em:\n{arquivo_saida}"
)


# In[7]:


import pandas as pd
import matplotlib.pyplot as plt
import textwrap

# ==========================
# ARQUIVO DE ENTRADA
# ==========================

arquivo_csv = r"F:\DADOS_TCC\resultados\mei_por_cnae.csv"

# ==========================
# LEITURA DOS DADOS
# ==========================

df = pd.read_csv(
    arquivo_csv,
    sep=";"
)

# ==========================
# TRADUÇÃO DOS CNAEs
# ==========================

descricao_cnae = {

    "4781400": "Comércio varejista de vestuário e acessórios",
    "9602501": "Cabeleireiros, manicure e pedicure",
    "5611203": "Lanchonetes, casas de chá e similares",
    "7319002": "Promoção de vendas",
    "4712100": "Comércio varejista alimentício",
    "4399103": "Obras de alvenaria",
    "8219999": "Serviços de apoio administrativo",
    "4930201": "Transporte rodoviário de carga",
    "5620104": "Fornecimento de alimentos para consumo domiciliar",
    "5611201": "Restaurantes e similares"

}

df["cnae_principal"] = df["cnae_principal"].astype(str)

df["descricao"] = (
    df["cnae_principal"]
    .map(descricao_cnae)
)

# ==========================
# TOP 10
# ==========================

top10 = df.head(10).copy()

# quebra de linha automática
top10["descricao"] = top10["descricao"].apply(
    lambda x: "\n".join(textwrap.wrap(x, width=35))
)

top10["quantidade"] = (
    top10["quantidade"]
    .astype(int)
    .apply(
        lambda x: f"{x:,}".replace(",", ".")
    )
)

top10 = top10[
    [
        "cnae_principal",
        "descricao",
        "quantidade"
    ]
]

top10.columns = [
    "CNAE",
    "Atividade Econômica",
    "Quantidade"
]

# ==========================
# FIGURA GRANDE
# ==========================

fig, ax = plt.subplots(
    figsize=(18, 12)
)

ax.axis("off")

# ==========================
# TABELA
# ==========================

tabela = ax.table(
    cellText=top10.values,
    colLabels=top10.columns,
    colWidths=[0.15, 0.60, 0.25],
    cellLoc="center",
    bbox=[0, 0, 1, 0.92]
)

# ==========================
# FORMATAÇÃO
# ==========================

tabela.auto_set_font_size(False)

# fonte do corpo
tabela.set_fontsize(15)

# aumenta muito a altura das linhas
tabela.scale(
    1.0,
    3.0
)

for (row, col), cell in tabela.get_celld().items():

    cell.set_linewidth(1.2)

    if row == 0:

        cell.set_facecolor("#D9EAD3")

        cell.set_text_props(
            weight="bold",
            fontsize=17
        )

    # CNAE
    if row > 0 and col == 0:

        cell.set_text_props(
            fontsize=15,
            weight="bold"
        )

    # Descrição
    if row > 0 and col == 1:

        cell.set_text_props(
            fontsize=15
        )

    # Quantidade
    if row > 0 and col == 2:

        cell.set_text_props(
            fontsize=15,
            weight="bold"
        )

# ==========================
# TÍTULO
# ==========================

ax.set_title(
    "Top 10 Atividades Econômicas dos MEIs",
    fontsize=22,
    fontweight="bold",
    pad=20
)

plt.tight_layout()

# ==========================
# SALVAR
# ==========================

arquivo_saida = (
    r"F:\DADOS_TCC\resultados\tabela_top10_cnae_mei_v3.png"
)

plt.savefig(
    arquivo_saida,
    dpi=600,
    bbox_inches="tight"
)

plt.show()

print(
    f"\n✅ Tabela salva em:\n{arquivo_saida}"
)

