#!/usr/bin/env python
# coding: utf-8

# In[3]:


#entendendo colunas caged usando 2009 - 01
import pandas as pd

df = pd.read_csv(
    r"F:\DADOS_TCC\CAGED\2009\CAGEDEST_012009.txt",
    sep=";",
    nrows=5,
    encoding="latin1"
)

print(df.columns.tolist())
print(df.head())


# In[5]:


#entendendo colunas novo caged usando 2020 - 01
import pandas as pd

df = pd.read_csv(
    r"F:\DADOS_TCC\CAGED\Novo_CAGED\2020\202001\CAGEDMOV202001\CAGEDMOV202001.txt",
    sep=";",
    encoding="utf-8",
    nrows=5
)

print(df.columns.tolist())
print(df.head())


# In[6]:


print(df["saldomovimentação"].value_counts())


# In[7]:


import os

arquivos = [
    r"F:\DADOS_TCC\CAGED\2009\CAGEDEST_012009.7z",
    r"F:\DADOS_TCC\CAGED\2009\CAGEDEST_112009.7z"
]

for arq in arquivos:
    tamanho = os.path.getsize(arq) / (1024 * 1024)
    print(arq, f"{tamanho:.2f} MB")


# In[8]:


pip install py7zr


# In[11]:


import py7zr

arquivo = r"F:\DADOS_TCC\CAGED\2009\CAGEDEST_112009.7z"

try:
    with py7zr.SevenZipFile(arquivo, mode='r') as z:
        print(z.getnames())

    print("ARQUIVO OK")

except Exception as e:
    print("ERRO:")
    print(e)


# In[12]:


import py7zr

arquivo = r"F:\DADOS_TCC\CAGED\2009\CAGEDEST_112009.7z"

with py7zr.SevenZipFile(arquivo, mode='r') as z:
    z.extractall(path=r"C:\TEMP\CAGED_TESTE")

print("Extraído com sucesso")


# In[14]:


import os
import shutil
import tempfile
import pandas as pd
import py7zr

# ==========================================
# PASTA BASE DOS DADOS
# ==========================================

PASTA_BASE = r"F:\DADOS_TCC"

# ==========================================
# RESULTADOS
# ==========================================

resultado = []

# ==========================================
# AUDITORIA DOS ARQUIVOS .7z
# ==========================================

for raiz, dirs, arquivos in os.walk(PASTA_BASE):

    for arquivo in arquivos:

        if arquivo.lower().endswith(".7z"):

            caminho = os.path.join(raiz, arquivo)

            print(f"Testando: {arquivo}")

            try:

                # cria pasta temporária
                pasta_temp = tempfile.mkdtemp()

                with py7zr.SevenZipFile(
                    caminho,
                    mode="r"
                ) as z:

                    # tenta extrair de verdade
                    z.extractall(path=pasta_temp)

                status = "OK"

            except Exception as e:

                status = f"ERRO - {type(e).__name__}"
                mensagem_erro = str(e)

            else:

                mensagem_erro = ""

            finally:

                # remove pasta temporária
                if os.path.exists(pasta_temp):
                    shutil.rmtree(
                        pasta_temp,
                        ignore_errors=True
                    )

            resultado.append(
                [
                    arquivo,
                    caminho,
                    status,
                    mensagem_erro
                ]
            )

# ==========================================
# GERAR RELATÓRIO
# ==========================================

df = pd.DataFrame(
    resultado,
    columns=[
        "arquivo",
        "caminho",
        "status",
        "detalhe"
    ]
)

arquivo_saida = (
    r"F:\DADOS_TCC\auditoria_caged_novo_caged.csv"
)

df.to_csv(
    arquivo_saida,
    sep=";",
    index=False,
    encoding="utf-8-sig"
)

# ==========================================
# RESUMO
# ==========================================

print("\n===================================")
print("AUDITORIA CONCLUÍDA")
print("===================================")

print(
    "Arquivos OK:",
    (df["status"] == "OK").sum()
)

print(
    "Arquivos com erro:",
    (df["status"] != "OK").sum()
)

print("\nRelatório gerado em:")
print(arquivo_saida)

# Mostrar somente os arquivos com erro

erros = df[df["status"] != "OK"]

if len(erros) > 0:

    print("\nArquivos com problema:")

    print(
        erros[
            [
                "arquivo",
                "status"
            ]
        ]
    )


# In[17]:


import pandas as pd

pd.set_option('display.max_rows', None)
pd.set_option('display.max_columns', None)

display(df)


# In[18]:


#apenas com erro
df[df["status"] != "OK"]


# In[19]:


df["status"].value_counts()


# In[20]:


erros = df[df["status"] != "OK"]

print(len(erros))

print(
    len(erros) / len(df) * 100
)


# In[21]:


erros = df[df["status"] != "OK"]

display(
    erros[
        erros["caminho"].str.contains(
            "NOVO",
            case=False,
            na=False
        )
    ]
)


# In[23]:


#gerar saldo (admissões - desligamentos)
import os
import tempfile
import shutil
import py7zr
import pandas as pd

# ==================================
# CONFIGURAÇÃO
# ==================================

PASTA_BASE = r"F:\DADOS_TCC"

resultado = []

# ==================================
# PERCORRER ANOS
# ==================================

for raiz, dirs, arquivos in os.walk(PASTA_BASE):

    for arquivo in arquivos:

        if not arquivo.lower().endswith(".7z"):
            continue

        caminho_7z = os.path.join(
            raiz,
            arquivo
        )

        print(f"Processando {arquivo}")

        try:

            pasta_temp = tempfile.mkdtemp()

            with py7zr.SevenZipFile(
                caminho_7z,
                mode="r"
            ) as z:

                z.extractall(
                    path=pasta_temp
                )

            arquivos_txt = os.listdir(
                pasta_temp
            )

            if len(arquivos_txt) == 0:
                continue

            txt = os.path.join(
                pasta_temp,
                arquivos_txt[0]
            )

            # =====================
            # CAGED ANTIGO
            # =====================

            if "NOVO" not in caminho_7z.upper():

                cols = [
                    "Admitidos/Desligados",
                    "Ano Declarado"
                ]

                df = pd.read_csv(
                    txt,
                    sep=";",
                    encoding="latin1",
                    usecols=cols
                )

                ano = int(
                    df["Ano Declarado"]
                    .iloc[0]
                )

                admissoes = (
                    df[
                        "Admitidos/Desligados"
                    ] == 1
                ).sum()

                desligamentos = (
                    df[
                        "Admitidos/Desligados"
                    ] == 2
                ).sum()

            # =====================
            # NOVO CAGED
            # =====================

            else:

                cols = [
                    "competênciamov",
                    "saldomovimentação"
                ]

                df = pd.read_csv(
                    txt,
                    sep=";",
                    encoding="utf-8",
                    usecols=cols
                )

                ano = int(
                    str(
                        df[
                            "competênciamov"
                        ].iloc[0]
                    )[:4]
                )

                admissoes = (
                    df[
                        "saldomovimentação"
                    ] == 1
                ).sum()

                desligamentos = (
                    df[
                        "saldomovimentação"
                    ] == -1
                ).sum()

            saldo = (
                admissoes
                - desligamentos
            )

            resultado.append([
                ano,
                admissoes,
                desligamentos,
                saldo,
                arquivo
            ])

        except Exception as e:

            print(
                f"ERRO: {arquivo}"
            )

            print(e)

        finally:

            shutil.rmtree(
                pasta_temp,
                ignore_errors=True
            )

# ==================================
# CONSOLIDAR
# ==================================

df_final = pd.DataFrame(
    resultado,
    columns=[
        "ano",
        "admissoes",
        "desligamentos",
        "saldo",
        "arquivo"
    ]
)

resumo = (
    df_final
    .groupby("ano")
    [
        [
            "admissoes",
            "desligamentos",
            "saldo"
        ]
    ]
    .sum()
    .reset_index()
)

# ==================================
# SALVAR
# ==================================

arquivo_saida = (
    r"F:\DADOS_TCC\resultados\caged_resumo_anual.csv"
)

resumo.to_csv(
    arquivo_saida,
    sep=";",
    index=False,
    encoding="utf-8-sig"
)

print("\nArquivo gerado:")
print(arquivo_saida)

print("\nResumo:")
print(resumo)


# In[24]:


#tabela saldo CAGED
import pandas as pd
import matplotlib.pyplot as plt

arquivo = r"F:\DADOS_TCC\resultados\caged_resumo_anual.csv"

df = pd.read_csv(
    arquivo,
    sep=";"
)

for col in ["admissoes", "desligamentos", "saldo"]:
    df[col] = df[col].apply(
        lambda x: f"{int(x):,}".replace(",", ".")
    )

df.columns = [
    "Ano",
    "Admissões",
    "Desligamentos",
    "Saldo"
]

fig, ax = plt.subplots(figsize=(10, 8))

ax.axis('off')

tabela = ax.table(
    cellText=df.values,
    colLabels=df.columns,
    cellLoc='center',
    bbox=[0, 0, 1, 0.93]
)

tabela.auto_set_font_size(False)
tabela.set_fontsize(10)

for (row, col), cell in tabela.get_celld().items():

    if row == 0:
        cell.set_facecolor('#D9EAD3')
        cell.set_text_props(weight='bold')

ax.set_title(
    "Movimentação do Emprego Formal (2009 - 2025)",
    fontsize=12,
    fontweight='bold',
    pad=2
)

plt.savefig(
    r"F:\DADOS_TCC\resultados\tabela_caged_resumo_anual.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()


# In[25]:


#EVOLUÇÃO DOS DESLIGAMENTOS
import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv(
    r"F:\DADOS_TCC\resultados\caged_resumo_anual.csv",
    sep=";"
)

plt.figure(figsize=(10,6))

plt.plot(
    df["ano"],
    df["admissoes"],
    marker="o"
)

plt.title(
    "Admissões no Emprego Formal (2009-2025)"
)

plt.xlabel("Ano")
plt.ylabel("Admissões")

plt.grid(True)

plt.savefig(
    r"F:\DADOS_TCC\resultados\caged_admissoes_ano.png",
    dpi=300
)

plt.show()


# In[26]:


#EVOLUÇÃO DOS DESLIGAMENTOS
plt.figure(figsize=(10,6))

plt.plot(
    df["ano"],
    df["desligamentos"],
    marker="o",
    color="red"
)

plt.title(
    "Desligamentos no Emprego Formal (2009-2025)"
)

plt.xlabel("Ano")
plt.ylabel("Desligamentos")

plt.grid(True)

plt.savefig(
    r"F:\DADOS_TCC\resultados\caged_desligamentos_ano.png",
    dpi=300
)

plt.show()


# In[27]:


#SALDO ANUAL DE EMPREGOS
cores = [
    "green" if x >= 0 else "red"
    for x in df["saldo"]
]

plt.figure(figsize=(10,6))

plt.bar(
    df["ano"],
    df["saldo"],
    color=cores
)

plt.axhline(
    y=0,
    color='black',
    linewidth=1
)

plt.title(
    "Saldo Anual de Empregos Formais (2009-2025)"
)

plt.xlabel("Ano")
plt.ylabel("Saldo")

plt.savefig(
    r"F:\DADOS_TCC\resultados\caged_saldo_ano.png",
    dpi=300
)

plt.show()


# In[12]:


import pandas as pd
import matplotlib.pyplot as plt

# ==========================
# LEITURA DOS DADOS
# ==========================

arquivo = r"F:\DADOS_TCC\resultados\caged_resumo_anual.csv"

df = pd.read_csv(
    arquivo,
    sep=";"
)

# ==========================
# CORES
# ==========================

cores = [
    "#2ca02c" if valor >= 0 else "#d62728"
    for valor in df["saldo"]
]

# ==========================
# FIGURA
# ==========================

plt.figure(figsize=(14, 7))

bars = plt.bar(
    df["ano"],
    df["saldo"],
    color=cores,
    edgecolor="black",
    linewidth=0.7
)

# ==========================
# RÓTULOS DOS VALORES
# ==========================

for bar in bars:

    valor = int(bar.get_height())

    offset = (
        abs(df["saldo"].max()) * 0.02
    )

    if valor >= 0:

        plt.text(
            bar.get_x() + bar.get_width()/2,
            valor + offset,
            f"{valor:,}".replace(",", "."),
            ha="center",
            va="bottom",
            fontsize=9,
            fontweight="bold"
        )

    else:

        plt.text(
            bar.get_x() + bar.get_width()/2,
            valor - offset,
            f"{valor:,}".replace(",", "."),
            ha="center",
            va="top",
            fontsize=9,
            fontweight="bold"
        )

# ==========================
# LINHA ZERO
# ==========================

plt.axhline(
    y=0,
    color="black",
    linewidth=1.2
)

# ==========================
# TÍTULO E EIXOS
# ==========================

plt.title(
    "",
    fontsize=16,
    fontweight="bold",
    pad=15
)

plt.xlabel(
    "Ano",
    fontsize=12
)

plt.ylabel(
    "Saldo de Empregos",
    fontsize=12
)

# ==========================
# CORREÇÃO DOS ANOS
# ==========================

plt.xticks(
    df["ano"],
    fontsize=10,
    rotation=45
)

plt.yticks(
    fontsize=10
)

# ==========================
# GRADE
# ==========================

plt.grid(
    axis="y",
    linestyle="--",
    alpha=0.4
)

ax = plt.gca()

ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

plt.tight_layout()

# ==========================
# SALVAR
# ==========================

arquivo_saida = (
    r"F:\DADOS_TCC\resultados\caged_saldo_ano_v2.png"
)

plt.savefig(
    arquivo_saida,
    dpi=600,
    bbox_inches="tight"
)

plt.show()

print(
    f"\n✅ Arquivo salvo em:\n{arquivo_saida}"
)


# In[28]:


#caged por região
import os
import tempfile
import shutil
import py7zr
import pandas as pd
from collections import Counter

# ==================================
# CONFIGURAÇÃO
# ==================================

PASTA_BASE = r"F:\DADOS_TCC"

# ==================================
# MAPA REGIÕES
# ==================================

regioes = {
    'RO':'Norte','AC':'Norte','AM':'Norte','RR':'Norte',
    'PA':'Norte','AP':'Norte','TO':'Norte',

    'MA':'Nordeste','PI':'Nordeste','CE':'Nordeste',
    'RN':'Nordeste','PB':'Nordeste','PE':'Nordeste',
    'AL':'Nordeste','SE':'Nordeste','BA':'Nordeste',

    'MT':'Centro-Oeste','MS':'Centro-Oeste',
    'GO':'Centro-Oeste','DF':'Centro-Oeste',

    'SP':'Sudeste','RJ':'Sudeste',
    'MG':'Sudeste','ES':'Sudeste',

    'PR':'Sul','SC':'Sul','RS':'Sul'
}

# Código UF -> Sigla
ufs = {
    11:'RO',12:'AC',13:'AM',14:'RR',15:'PA',
    16:'AP',17:'TO',21:'MA',22:'PI',23:'CE',
    24:'RN',25:'PB',26:'PE',27:'AL',28:'SE',
    29:'BA',31:'MG',32:'ES',33:'RJ',35:'SP',
    41:'PR',42:'SC',43:'RS',50:'MS',51:'MT',
    52:'GO',53:'DF'
}

contador_regiao = Counter()

# ==================================
# PROCESSAMENTO
# ==================================

for raiz, dirs, arquivos in os.walk(PASTA_BASE):

    for arquivo in arquivos:

        if not arquivo.lower().endswith(".7z"):
            continue

        caminho_7z = os.path.join(
            raiz,
            arquivo
        )

        try:

            pasta_temp = tempfile.mkdtemp()

            with py7zr.SevenZipFile(
                caminho_7z,
                mode="r"
            ) as z:

                z.extractall(path=pasta_temp)

            txt = os.path.join(
                pasta_temp,
                os.listdir(pasta_temp)[0]
            )

            # --------------------
            # CAGED ANTIGO
            # --------------------

            if "NOVO" not in caminho_7z.upper():

                df = pd.read_csv(
                    txt,
                    sep=";",
                    encoding="latin1",
                    usecols=["UF"]
                )

                for uf in df["UF"].dropna():

                    if uf in ufs:

                        regiao = regioes[
                            ufs[uf]
                        ]

                        contador_regiao[
                            regiao
                        ] += 1

            # --------------------
            # NOVO CAGED
            # --------------------

            else:

                df = pd.read_csv(
                    txt,
                    sep=";",
                    encoding="utf-8",
                    usecols=["uf"]
                )

                for uf in df["uf"].dropna():

                    uf = int(uf)

                    if uf in ufs:

                        regiao = regioes[
                            ufs[uf]
                        ]

                        contador_regiao[
                            regiao
                        ] += 1

        except Exception:

            continue

        finally:

            shutil.rmtree(
                pasta_temp,
                ignore_errors=True
            )

# ==================================
# SALVAR
# ==================================

resultado = pd.DataFrame({
    "Região": list(
        contador_regiao.keys()
    ),
    "Quantidade": list(
        contador_regiao.values()
    )
})

resultado = resultado.sort_values(
    "Quantidade",
    ascending=False
)

arquivo_saida = (
    r"F:\DADOS_TCC\resultados\caged_por_regiao.csv"
)

resultado.to_csv(
    arquivo_saida,
    sep=";",
    index=False,
    encoding="utf-8-sig"
)

print(resultado)

print("\nArquivo gerado:")
print(arquivo_saida)


# In[29]:


#tabela caged por região
import pandas as pd
import matplotlib.pyplot as plt

arquivo = r"F:\DADOS_TCC\resultados\caged_por_regiao.csv"

df = pd.read_csv(
    arquivo,
    sep=";"
)

df["Quantidade"] = (
    df["Quantidade"]
    .astype(int)
    .apply(
        lambda x: f"{x:,}".replace(",", ".")
    )
)

fig, ax = plt.subplots(figsize=(8,4))

ax.axis("off")

tabela = ax.table(
    cellText=df.values,
    colLabels=df.columns,
    cellLoc="center",
    bbox=[0,0,1,0.92]
)

tabela.auto_set_font_size(False)
tabela.set_fontsize(11)

for (row, col), cell in tabela.get_celld().items():

    if row == 0:
        cell.set_facecolor("#D9EAD3")
        cell.set_text_props(weight="bold")

ax.set_title(
    "Movimentações do Emprego Formal por Região",
    fontsize=12,
    fontweight="bold",
    pad=2
)

plt.savefig(
    r"F:\DADOS_TCC\resultados\tabela_caged_por_regiao.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()


# In[30]:


#gráfico caged por região
import pandas as pd
import matplotlib.pyplot as plt

arquivo = r"F:\DADOS_TCC\resultados\caged_por_regiao.csv"

df = pd.read_csv(
    arquivo,
    sep=";"
)

plt.figure(figsize=(10,6))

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
    "Movimentações do Emprego Formal por Região (2009-2025)"
)

plt.xlabel("Região")
plt.ylabel("Quantidade de Movimentações")

plt.tight_layout()

plt.savefig(
    r"F:\DADOS_TCC\resultados\caged_por_regiao.png",
    dpi=300
)

plt.show()


# In[8]:


import pandas as pd
import matplotlib.pyplot as plt

# =========================
# LEITURA
# =========================

arquivo = r"F:\DADOS_TCC\resultados\caged_por_regiao.csv"

df = pd.read_csv(
    arquivo,
    sep=";"
)

# =========================
# CORES
# =========================

cores = [
    "#1f77b4",  # Sudeste
    "#ff7f0e",  # Nordeste
    "#2ca02c",  # Sul
    "#d62728",  # Centro-Oeste
    "#9467bd"   # Norte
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
# RÓTULOS
# =========================

for bar in bars:

    valor = int(bar.get_height())

    plt.text(
        bar.get_x() + bar.get_width() / 2,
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

plt.xlabel(
    "Região",
    fontsize=12
)

plt.ylabel(
    "Quantidade de Movimentações",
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

ax = plt.gca()

ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

# espaço acima das barras
plt.ylim(
    0,
    df["Quantidade"].max() * 1.12
)

plt.tight_layout()

# =========================
# SALVAR
# =========================

arquivo_saida = (
    r"F:\DADOS_TCC\resultados\caged_por_regiao_v2.png"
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


# In[31]:


#Consolidar CNAEs do CAGED
import os
import tempfile
import shutil
import py7zr
import pandas as pd
from collections import Counter

# =============================
# CONFIGURAÇÃO
# =============================

PASTA_BASE = r"F:\DADOS_TCC"

contador_cnae = Counter()

# =============================
# PROCESSAMENTO
# =============================

for raiz, dirs, arquivos in os.walk(PASTA_BASE):

    for arquivo in arquivos:

        if not arquivo.lower().endswith(".7z"):
            continue

        caminho_7z = os.path.join(
            raiz,
            arquivo
        )

        print(f"Processando: {arquivo}")

        try:

            pasta_temp = tempfile.mkdtemp()

            with py7zr.SevenZipFile(
                caminho_7z,
                mode="r"
            ) as z:

                z.extractall(
                    path=pasta_temp
                )

            txt = os.path.join(
                pasta_temp,
                os.listdir(pasta_temp)[0]
            )

            # ======================
            # CAGED ANTIGO
            # ======================

            if "NOVO" not in caminho_7z.upper():

                df = pd.read_csv(
                    txt,
                    sep=";",
                    encoding="latin1",
                    usecols=["CNAE 2.0 Classe"],
                    low_memory=False
                )

                contador_cnae.update(
                    df["CNAE 2.0 Classe"]
                    .dropna()
                    .astype(str)
                )

            # ======================
            # NOVO CAGED
            # ======================

            else:

                df = pd.read_csv(
                    txt,
                    sep=";",
                    encoding="utf-8",
                    usecols=["subclasse"],
                    low_memory=False
                )

                contador_cnae.update(
                    df["subclasse"]
                    .dropna()
                    .astype(str)
                )

        except Exception as e:

            print(
                f"Erro: {arquivo}"
            )

        finally:

            shutil.rmtree(
                pasta_temp,
                ignore_errors=True
            )

# =============================
# GERAR CSV
# =============================

resultado = pd.DataFrame(
    contador_cnae.items(),
    columns=[
        "cnae",
        "quantidade"
    ]
)

resultado = resultado.sort_values(
    by="quantidade",
    ascending=False
)

arquivo_saida = (
    r"F:\DADOS_TCC\resultados\caged_por_cnae.csv"
)

resultado.to_csv(
    arquivo_saida,
    sep=";",
    index=False,
    encoding="utf-8-sig"
)

print(resultado.head(20))

print(
    f"\n✅ Arquivo gerado:\n{arquivo_saida}"
)


# In[32]:


#CAGED POR AREA ECONOMICA (APENAS NOVO CAGED - DEVIDO ESTRUTURA)
import os
import tempfile
import shutil
import py7zr
import pandas as pd
from collections import Counter

# ==================================
# CONFIGURAÇÃO
# ==================================

PASTA_BASE = r"F:\DADOS_TCC"

# ==================================
# SEÇÕES CNAE
# ==================================

descricao_secao = {
    "A": "Agricultura, Pecuária, Produção Florestal e Pesca",
    "B": "Indústrias Extrativas",
    "C": "Indústrias de Transformação",
    "D": "Eletricidade e Gás",
    "E": "Água, Esgoto e Gestão de Resíduos",
    "F": "Construção",
    "G": "Comércio",
    "H": "Transporte e Armazenagem",
    "I": "Alojamento e Alimentação",
    "J": "Informação e Comunicação",
    "K": "Atividades Financeiras",
    "L": "Atividades Imobiliárias",
    "M": "Atividades Profissionais, Científicas e Técnicas",
    "N": "Atividades Administrativas e Serviços Complementares",
    "O": "Administração Pública",
    "P": "Educação",
    "Q": "Saúde Humana e Serviços Sociais",
    "R": "Artes, Cultura, Esporte e Recreação",
    "S": "Outras Atividades de Serviços",
    "T": "Serviços Domésticos",
    "U": "Organismos Internacionais"
}

contador_secao = Counter()

# ==================================
# PROCESSAMENTO
# ==================================

for raiz, dirs, arquivos in os.walk(PASTA_BASE):

    for arquivo in arquivos:

        if not arquivo.lower().endswith(".7z"):
            continue

        caminho_7z = os.path.join(
            raiz,
            arquivo
        )

        print(f"Processando: {arquivo}")

        try:

            pasta_temp = tempfile.mkdtemp()

            with py7zr.SevenZipFile(
                caminho_7z,
                mode="r"
            ) as z:

                z.extractall(
                    path=pasta_temp
                )

            txt = os.path.join(
                pasta_temp,
                os.listdir(pasta_temp)[0]
            )

            # ==================================
            # NOVO CAGED (possui seção)
            # ==================================

            if "NOVO" in caminho_7z.upper():

                df = pd.read_csv(
                    txt,
                    sep=";",
                    encoding="utf-8",
                    usecols=["seção"],
                    low_memory=False
                )

                contador_secao.update(
                    df["seção"]
                    .dropna()
                    .astype(str)
                )

            # ==================================
            # CAGED ANTIGO
            # ==================================
            #
            # O CAGED antigo não possui
            # a coluna "seção".
            #
            # Nesta primeira versão
            # vamos trabalhar apenas
            # com as seções do
            # Novo CAGED (2020-2025)
            #
            # Em uma segunda etapa
            # podemos criar um
            # mapeamento CNAE→Seção
            # para 2009-2019.
            #
            # ==================================

        except Exception as e:

            print(
                f"Erro em {arquivo}"
            )

            print(e)

        finally:

            shutil.rmtree(
                pasta_temp,
                ignore_errors=True
            )

# ==================================
# RESULTADO
# ==================================

resultado = pd.DataFrame({
    "Seção": list(
        contador_secao.keys()
    ),
    "Quantidade": list(
        contador_secao.values()
    )
})

resultado["Área Econômica"] = (
    resultado["Seção"]
    .map(descricao_secao)
)

resultado = resultado[
    [
        "Seção",
        "Área Econômica",
        "Quantidade"
    ]
]

resultado = resultado.sort_values(
    by="Quantidade",
    ascending=False
)

# ==================================
# SALVAR
# ==================================

arquivo_saida = (
    r"F:\DADOS_TCC\resultados\caged_por_secao.csv"
)

resultado.to_csv(
    arquivo_saida,
    sep=";",
    index=False,
    encoding="utf-8-sig"
)

print("\nTop 20 setores:")

print(
    resultado.head(20)
)

print(
    f"\n✅ Arquivo gerado:\n{arquivo_saida}"
)


# In[33]:


#Principais Setores Econômicos do Emprego Formal (2020–2025)
import pandas as pd
import matplotlib.pyplot as plt

arquivo = r"F:\DADOS_TCC\resultados\caged_por_secao.csv"

df = pd.read_csv(
    arquivo,
    sep=";"
)

top10 = df.head(10).copy()

top10["Quantidade"] = (
    top10["Quantidade"]
    .astype(int)
    .apply(
        lambda x: f"{x:,}".replace(",", ".")
    )
)

fig, ax = plt.subplots(figsize=(12, 4))

ax.axis("off")

tabela = ax.table(
    cellText=top10.values,
    colLabels=top10.columns,
    cellLoc="center",
    bbox=[0, 0, 1, 0.92]
)

tabela.auto_set_font_size(False)
tabela.set_fontsize(9)

for (row, col), cell in tabela.get_celld().items():

    if row == 0:
        cell.set_facecolor("#D9EAD3")
        cell.set_text_props(weight="bold")

ax.set_title(
    "Principais Setores Econômicos do Emprego Formal (2020-2025)",
    fontsize=12,
    fontweight="bold",
    pad=2
)

plt.savefig(
    r"F:\DADOS_TCC\resultados\tabela_caged_por_secao.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()


# In[13]:


# Principais Setores Econômicos do Emprego Formal (2020–2025)

import pandas as pd
import matplotlib.pyplot as plt

arquivo = r"F:\DADOS_TCC\resultados\caged_por_secao.csv"

df = pd.read_csv(
    arquivo,
    sep=";"
)

top10 = df.head(10).copy()

# Formatação da coluna de quantidade
top10["Quantidade"] = (
    top10["Quantidade"]
    .astype(int)
    .apply(lambda x: f"{x:,}".replace(",", "."))
)

fig, ax = plt.subplots(figsize=(12, 4))

ax.axis("off")

# Define a largura das colunas conforme os nomes existentes no arquivo
larguras = []

for coluna in top10.columns:
    if coluna.lower() == "seção" or coluna.lower() == "secao":
        # Coluna com apenas uma letra
        larguras.append(0.12)

    elif coluna.lower() in ["área econômica", "area economica"]:
        # Coluna mais larga para os nomes dos setores
        larguras.append(0.63)

    elif coluna.lower() == "quantidade":
        larguras.append(0.25)

    else:
        larguras.append(0.25)

tabela = ax.table(
    cellText=top10.values,
    colLabels=top10.columns,
    cellLoc="center",
    colWidths=larguras,
    bbox=[0, 0, 1, 0.92]
)

tabela.auto_set_font_size(False)
tabela.set_fontsize(9)

# Ajustes de cores, alinhamento e bordas
for (linha, coluna), celula in tabela.get_celld().items():

    if linha == 0:
        celula.set_facecolor("#D9EAD3")
        celula.set_text_props(weight="bold")
        celula.set_height(0.08)

    else:
        celula.set_height(0.07)

        # Alinha os nomes das áreas econômicas à esquerda
        nome_coluna = top10.columns[coluna].lower()

        if nome_coluna in ["área econômica", "area economica"]:
            celula.set_text_props(ha="left")

        # Mantém a coluna "Seção" centralizada
        elif nome_coluna in ["seção", "secao"]:
            celula.set_text_props(ha="center")

        # Alinha a quantidade à direita
        elif nome_coluna == "quantidade":
            celula.set_text_props(ha="right")

ax.set_title(
    "Principais Setores Econômicos do Emprego Formal (2020–2025)",
    fontsize=12,
    fontweight="bold",
    pad=2
)

plt.savefig(
    r"F:\DADOS_TCC\resultados\tabela_caged_por_secao.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()


# In[34]:


#Principais Setores do Emprego Formal
import pandas as pd
import matplotlib.pyplot as plt

arquivo = r"F:\DADOS_TCC\resultados\caged_por_secao.csv"

df = pd.read_csv(
    arquivo,
    sep=";"
)

top10 = df.head(10)

plt.figure(figsize=(12,7))

barras = plt.barh(
    top10["Área Econômica"],
    top10["Quantidade"],
    color="steelblue"
)

for barra in barras:

    valor = int(barra.get_width())

    plt.text(
        valor,
        barra.get_y() + barra.get_height()/2,
        f"{valor:,}".replace(",", "."),
        va="center",
        fontsize=8
    )

plt.gca().invert_yaxis()

plt.title(
    "Principais Setores Econômicos do Emprego Formal (2020-2025)"
)

plt.xlabel(
    "Quantidade de Movimentações"
)

plt.tight_layout()

plt.savefig(
    r"F:\DADOS_TCC\resultados\caged_por_secao.png",
    dpi=300
)

plt.show()


# In[3]:


#Principais Setores do Emprego Formal - melhorado o layout
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import textwrap
import os

# ==========================================
# CONFIGURAÇÕES
# ==========================================

arquivo = r"F:\DADOS_TCC\resultados\caged_por_secao.csv"

pasta_saida = r"F:\DADOS_TCC\resultados"

arquivo_saida = os.path.join(
    pasta_saida,
    "caged_por_secao_v2.png"
)

# ==========================================
# LEITURA DOS DADOS
# ==========================================

df = pd.read_csv(
    arquivo,
    sep=";"
)

# Garantir que a quantidade seja numérica
df["Quantidade"] = pd.to_numeric(
    df["Quantidade"],
    errors="raise"
)

# ==========================================
# SELECIONAR TOP 10
# ==========================================

top10 = (
    df.sort_values(
        by="Quantidade",
        ascending=False
    )
    .head(10)
    .copy()
)

# ==========================================
# QUEBRA AUTOMÁTICA DAS DESCRIÇÕES
# ==========================================

top10["rotulo"] = top10["Área Econômica"].apply(
    lambda texto: "\n".join(
        textwrap.wrap(
            str(texto),
            width=32,
            break_long_words=False
        )
    )
)

# ==========================================
# CORES
# Mesma sequência utilizada na Figura 3
# ==========================================

cores = [
    "#1f77b4",  # Azul
    "#ff7f0e",  # Laranja
    "#2ca02c",  # Verde
    "#d62728",  # Vermelho
    "#9467bd",  # Roxo
    "#8c564b",  # Marrom
    "#e377c2",  # Rosa
    "#7f7f7f",  # Cinza
    "#bcbd22",  # Amarelo-esverdeado
    "#17becf"   # Ciano
]

# ==========================================
# CRIAR FIGURA
# ==========================================

fig, ax = plt.subplots(
    figsize=(16, 10)
)

# ==========================================
# GRÁFICO DE BARRAS HORIZONTAIS
# ==========================================

barras = ax.barh(
    top10["rotulo"],
    top10["Quantidade"],
    color=cores,
    edgecolor="#555555",
    linewidth=0.7,
    height=0.78
)

# ==========================================
# VALORES DENTRO DAS BARRAS
# ==========================================

for barra in barras:

    valor = int(barra.get_width())

    valor_formatado = (
        f"{valor:,}".replace(",", ".")
    )

    ax.text(
        barra.get_width() * 0.98,
        barra.get_y() + barra.get_height() / 2,
        valor_formatado,
        ha="right",
        va="center",
        fontsize=13,
        fontweight="bold",
        color="white"
    )

# ==========================================
# MAIOR VALOR NO TOPO
# ==========================================

ax.invert_yaxis()

# ==========================================
# TÍTULO
# ==========================================

ax.set_title(
    "Principais Setores Econômicos do Emprego Formal (2020–2025)",
    fontsize=19,
    fontweight="bold",
    pad=22
)

# ==========================================
# EIXOS
# ==========================================

ax.set_xlabel(
    "Quantidade de Movimentações",
    fontsize=14,
    labelpad=12
)

ax.set_ylabel("")

# Fonte das atividades econômicas
ax.tick_params(
    axis="y",
    labelsize=13,
    length=0,
    pad=8
)

# Fonte dos valores do eixo X
ax.tick_params(
    axis="x",
    labelsize=12
)

# ==========================================
# FORMATAÇÃO DOS NÚMEROS DO EIXO X
# ==========================================

ax.xaxis.set_major_formatter(
    ticker.FuncFormatter(
        lambda x, pos: f"{int(x):,}".replace(",", ".")
    )
)

# ==========================================
# GRADE VERTICAL
# ==========================================

ax.grid(
    axis="x",
    linestyle="--",
    linewidth=0.6,
    alpha=0.25
)

ax.set_axisbelow(True)

# ==========================================
# REMOVER BORDAS DESNECESSÁRIAS
# ==========================================

ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

# ==========================================
# ESPAÇAMENTO DO EIXO X
# ==========================================

valor_maximo = top10["Quantidade"].max()

ax.set_xlim(
    0,
    valor_maximo * 1.05
)

# ==========================================
# AJUSTAR MARGENS
# ==========================================

plt.subplots_adjust(
    left=0.36,
    right=0.97,
    top=0.90,
    bottom=0.12
)

# ==========================================
# SALVAR IMAGEM
# ==========================================

plt.savefig(
    arquivo_saida,
    dpi=600,
    bbox_inches="tight",
    facecolor="white"
)

plt.show()

print(
    f"\nGráfico salvo em:\n{arquivo_saida}"
)


# In[35]:


#Gerar tabela comparativa
import pandas as pd

# ===========================
# LEITURA
# ===========================

df_mei = pd.read_csv(
    r"F:\DADOS_TCC\resultados\mei_abertura_ano.csv",
    sep=";"
)

df_caged = pd.read_csv(
    r"F:\DADOS_TCC\resultados\caged_resumo_anual.csv",
    sep=";"
)

# ===========================
# AJUSTES
# ===========================

df_mei = df_mei.rename(
    columns={
        "quantidade_meis": "novos_meis"
    }
)

# ajuste caso a coluna tenha outro nome
if "novos_meis" not in df_mei.columns:
    df_mei.columns = [
        "ano",
        "novos_meis"
    ]

# ===========================
# MERGE
# ===========================

comparativo = pd.merge(
    df_mei,
    df_caged,
    on="ano",
    how="inner"
)

# ===========================
# SALVAR
# ===========================

arquivo_saida = (
    r"F:\DADOS_TCC\resultados\mei_x_caged.csv"
)

comparativo.to_csv(
    arquivo_saida,
    sep=";",
    index=False,
    encoding="utf-8-sig"
)

print(comparativo)

print("\nArquivo gerado:")
print(arquivo_saida)


# In[3]:


#gráfico "principal" do TCC - 
import pandas as pd
import matplotlib.pyplot as plt

arquivo = (
    r"F:\DADOS_TCC\resultados\mei_x_caged.csv"
)

df = pd.read_csv(
    arquivo,
    sep=";"
)

# ==============================
# GRÁFICO
# ==============================

fig, ax1 = plt.subplots(
    figsize=(12, 7)
)

# MEIs

cor_mei = "darkblue"

ax1.set_xlabel("Ano")

ax1.set_ylabel(
    "Novos MEIs",
    color=cor_mei
)

ax1.plot(
    df["ano"],
    df["novos_meis"],
    marker="o",
    color=cor_mei,
    linewidth=2,
    label="MEIs"
)

ax1.tick_params(
    axis='y',
    labelcolor=cor_mei
)

# CAGED

ax2 = ax1.twinx()

cor_caged = "darkred"

ax2.set_ylabel(
    "Saldo de Empregos Formais",
    color=cor_caged
)

ax2.bar(
    df["ano"],
    df["saldo"],
    alpha=0.4,
    color=cor_caged,
    label="Saldo Empregos"
)

ax2.tick_params(
    axis='y',
    labelcolor=cor_caged
)

plt.title(
    "Evolução dos MEIs e do Saldo de Empregos Formais (2009–2025)"
)

plt.tight_layout()

plt.savefig(
    r"F:\DADOS_TCC\resultados\mei_x_caged.png",
    dpi=300
)

plt.show()


# In[12]:


import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np

# ==========================================
# CONFIGURAÇÕES
# ==========================================

arquivo = (
    r"F:\DADOS_TCC\resultados\mei_x_caged.csv"
)

arquivo_saida = (
    r"F:\DADOS_TCC\resultados\mei_x_caged_v2.png"
)

# ==========================================
# LEITURA DOS DADOS
# ==========================================

df = pd.read_csv(
    arquivo,
    sep=";"
)

# Garantir valores numéricos
for coluna in ["ano", "novos_meis", "saldo"]:
    df[coluna] = pd.to_numeric(
        df[coluna],
        errors="raise"
    )

# Ordenar os anos
df = df.sort_values("ano").reset_index(drop=True)

# ==========================================
# ANOS COMO CATEGORIAS
# ==========================================

anos = df["ano"].astype(int).astype(str)

# Posições fixas das categorias
posicoes = np.arange(len(df))

# ==========================================
# CRIAR FIGURA
# ==========================================

fig, ax1 = plt.subplots(
    figsize=(15, 8)
)

fig.patch.set_facecolor("white")
ax1.set_facecolor("white")

# ==========================================
# MEIs - LINHA AZUL
# ==========================================

cor_mei = "#1f4e79"

ax1.plot(
    posicoes,
    df["novos_meis"],
    marker="o",
    markersize=7,
    color=cor_mei,
    linewidth=2.8,
    label="Novos MEIs",
    zorder=4
)

ax1.set_ylabel(
    "Novos Registros de MEIs",
    fontsize=13,
    color=cor_mei,
    labelpad=12
)

ax1.tick_params(
    axis="y",
    labelcolor=cor_mei,
    labelsize=11
)

# ==========================================
# CAGED - BARRAS VERMELHAS
# ==========================================

ax2 = ax1.twinx()

cor_caged = "#b22222"

ax2.bar(
    posicoes,
    df["saldo"],
    width=0.55,
    alpha=0.45,
    color=cor_caged,
    edgecolor=cor_caged,
    linewidth=0.5,
    label="Saldo de Empregos Formais",
    zorder=2
)

ax2.set_ylabel(
    "Saldo de Empregos Formais",
    fontsize=13,
    color=cor_caged,
    labelpad=12
)

ax2.tick_params(
    axis="y",
    labelcolor=cor_caged,
    labelsize=11
)

# Linha zero para destacar saldos negativos
ax2.axhline(
    y=0,
    color="#555555",
    linewidth=1,
    linestyle="-",
    alpha=0.7
)

# ==========================================
# EIXO X - ANOS INTEIROS
# ==========================================

ax1.set_xticks(posicoes)

ax1.set_xticklabels(
    anos,
    fontsize=11,
    rotation=45,
    ha="right"
)

ax1.set_xlabel(
    "Ano",
    fontsize=13,
    labelpad=10
)

# ==========================================
# FORMATAR EIXOS Y
# ==========================================

def formato_milhoes(valor, pos):
    return f"{valor / 1_000_000:.1f}".replace(".", ",")

ax1.yaxis.set_major_formatter(
    ticker.FuncFormatter(formato_milhoes)
)

ax2.yaxis.set_major_formatter(
    ticker.FuncFormatter(formato_milhoes)
)

ax1.set_ylabel(
    "Novos Registros de MEIs (milhões)",
    fontsize=13,
    color=cor_mei
)

ax2.set_ylabel(
    "Saldo de Empregos Formais (milhões)",
    fontsize=13,
    color=cor_caged
)

# ==========================================
# GRADE
# =======================


# In[2]:


#Correlação entre MEIs e Emprego Formal
#Verificar se existe associação estatística entre
#número de novos MEIs por ano;
#saldo anual de empregos formais.
#Importante: Correlação não implica causalidade. 
#O objetivo é apenas verificar se as séries apresentam comportamento semelhante, oposto ou praticamente independente.
#F:\DADOS_TCC\resultados\mei_x_caged.csv

import pandas as pd

arquivo = r"F:\DADOS_TCC\resultados\mei_x_caged.csv"

df = pd.read_csv(
    arquivo,
    sep=";"
)

# Correlação de Pearson

correlacao = df["novos_meis"].corr(
    df["saldo"]
)

print("\nCorrelação de Pearson:")
print(round(correlacao, 4))


# In[4]:


#figura 11 - correlação entre novos MEIs e Saldo de Empregos
#Essa figura permite visualizar: se existe associação positiva ou negativa;a dispersão dos pontos;os anos mais atípicos;a força da relação.
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# =========================
# LEITURA
# =========================

arquivo = r"F:\DADOS_TCC\resultados\mei_x_caged.csv"

df = pd.read_csv(
    arquivo,
    sep=";"
)

# Correlação
correlacao = df["novos_meis"].corr(df["saldo"])

# =========================
# LINHA DE TENDÊNCIA
# =========================

x = df["saldo"]
y = df["novos_meis"]

coef = np.polyfit(x, y, 1)
tendencia = np.poly1d(coef)

# =========================
# GRÁFICO
# =========================

plt.figure(figsize=(10, 7))

plt.scatter(
    x,
    y,
    color="steelblue",
    s=80
)

plt.plot(
    x,
    tendencia(x),
    color="red",
    linewidth=2,
    label="Linha de tendência"
)

# Rótulos dos anos

for _, row in df.iterrows():

    plt.annotate(
        str(int(row["ano"])),
        (
            row["saldo"],
            row["novos_meis"]
        ),
        fontsize=8
    )

plt.title(
    f"Correlação entre Novos MEIs e Saldo de Empregos Formais\nr = {correlacao:.4f}"
)

plt.xlabel(
    "Saldo de Empregos Formais"
)

plt.ylabel(
    "Novos Registros de MEIs"
)

plt.grid(
    alpha=0.3
)

plt.legend()

plt.tight_layout()

plt.savefig(
    r"F:\DADOS_TCC\resultados\correlacao_mei_caged.png",
    dpi=300
)

plt.show()


# In[6]:


#figura 11 - correlação entre novos MEIs e Saldo de Empregos
#Essa figura permite visualizar: se existe associação positiva ou negativa;a dispersão dos pontos;os anos mais atípicos;a força da relação.
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np
import os

# ==========================================
# CONFIGURAÇÕES
# ==========================================

arquivo = r"F:\DADOS_TCC\resultados\mei_x_caged.csv"

arquivo_saida = (
    r"F:\DADOS_TCC\resultados\correlacao_mei_caged_v2.png"
)

# ==========================================
# LEITURA DOS DADOS
# ==========================================

df = pd.read_csv(
    arquivo,
    sep=";"
)

# Garantir tipos numéricos
for coluna in ["ano", "novos_meis", "saldo"]:
    df[coluna] = pd.to_numeric(
        df[coluna],
        errors="raise"
    )

df = df.dropna(
    subset=["ano", "novos_meis", "saldo"]
).copy()

df = df.sort_values("ano").reset_index(drop=True)

# ==========================================
# CORRELAÇÃO DE PEARSON
# ==========================================

correlacao = df["novos_meis"].corr(
    df["saldo"],
    method="pearson"
)

# ==========================================
# LINHA DE TENDÊNCIA
# ==========================================

x = df["saldo"].to_numpy()
y = df["novos_meis"].to_numpy()

coeficientes = np.polyfit(
    x,
    y,
    1
)

tendencia = np.poly1d(coeficientes)

x_linha = np.linspace(
    x.min(),
    x.max(),
    200
)

y_linha = tendencia(x_linha)

# ==========================================
# CONFIGURAÇÃO DA FIGURA
# ==========================================

fig, ax = plt.subplots(
    figsize=(14, 9)
)

fig.patch.set_facecolor("white")
ax.set_facecolor("white")

# ==========================================
# GRÁFICO DE DISPERSÃO
# ==========================================

ax.scatter(
    x,
    y,
    color="#1f77b4",
    s=140,
    edgecolor="white",
    linewidth=1.5,
    alpha=0.95,
    zorder=3,
    label="Observações anuais"
)

# ==========================================
# LINHA DE TENDÊNCIA
# ==========================================

ax.plot(
    x_linha,
    y_linha,
    color="#d62728",
    linewidth=2.8,
    linestyle="-",
    label="Tendência linear",
    zorder=2
)

# ==========================================
# RÓTULOS DOS ANOS
# ==========================================

# Deslocamentos padrão
deslocamentos = [
    (8, 10),
    (8, -15),
    (-30, 10),
    (-30, -15),
    (10, 15)
]

# Ajustes específicos para evitar sobreposição
ajustes_anos = {
    2013: (15, -20),
    2014: (-45, 18)
}

for i, (_, row) in enumerate(df.iterrows()):

    ano = int(row["ano"])

    # Verificar se existe ajuste específico
    if ano in ajustes_anos:
        dx, dy = ajustes_anos[ano]
    else:
        dx, dy = deslocamentos[
            i % len(deslocamentos)
        ]

    ax.annotate(
        str(ano),
        (
            row["saldo"],
            row["novos_meis"]
        ),
        xytext=(dx, dy),
        textcoords="offset points",
        fontsize=11,
        fontweight="bold",
        color="#333333",
        alpha=0.95,
        ha="left",
        va="center",
        zorder=4
    )

# ==========================================
# TÍTULO
# ==========================================

ax.set_title(
    "Correlação entre Novos MEIs e Saldo de Empregos Formais",
    fontsize=18,
    fontweight="bold",
    pad=22
)

# ==========================================
# CORRELAÇÃO EM DESTAQUE
# ==========================================

texto_correlacao = (
    f"Correlação de Pearson (r) = {correlacao:.4f}"
)

ax.text(
    0.02,
    0.97,
    texto_correlacao,
    transform=ax.transAxes,
    fontsize=13,
    fontweight="bold",
    color="#1f4e79",
    verticalalignment="top",
    bbox=dict(
        boxstyle="round,pad=0.5",
        facecolor="#EAF2F8",
        edgecolor="#B4C6E7",
        alpha=0.95
    )
)

# ==========================================
# EIXOS
# ==========================================

ax.set_xlabel(
    "Saldo Anual de Empregos Formais (milhões)",
    fontsize=14,
    labelpad=12
)

ax.set_ylabel(
    "Novos Registros de MEIs (milhões)",
    fontsize=14,
    labelpad=12
)

# ==========================================
# FORMATAR EIXOS EM MILHÕES
# ==========================================

def formatar_milhoes(valor, pos):
    return f"{valor / 1_000_000:.1f}".replace(".", ",")

ax.xaxis.set_major_formatter(
    ticker.FuncFormatter(formatar_milhoes)
)

ax.yaxis.set_major_formatter(
    ticker.FuncFormatter(formatar_milhoes)
)

ax.tick_params(
    axis="both",
    labelsize=12
)

# ==========================================
# GRADE
# ==========================================

ax.grid(
    True,
    linestyle="--",
    linewidth=0.7,
    alpha=0.25
)

ax.set_axisbelow(True)

# ==========================================
# LINHA VERTICAL NO ZERO
# ==========================================

ax.axvline(
    x=0,
    color="#666666",
    linewidth=1,
    linestyle=":",
    alpha=0.7
)

# ==========================================
# REMOVER BORDAS
# ==========================================

ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

# ==========================================
# MARGENS
# ==========================================

ax.margins(
    x=0.12,
    y=0.15
)

# ==========================================
# LEGENDA
# ==========================================

ax.legend(
    loc="lower right",
    fontsize=12,
    frameon=True,
    facecolor="white",
    edgecolor="#DDDDDD"
)

# ==========================================
# AJUSTE FINAL
# ==========================================

plt.tight_layout()

# ==========================================
# SALVAR
# ==========================================

plt.savefig(
    arquivo_saida,
    dpi=600,
    bbox_inches="tight",
    facecolor="white"
)

plt.show()

print(
    f"\nGráfico salvo em:\n{arquivo_saida}"
)

print(
    f"Correlação de Pearson: {correlacao:.4f}"
)


# In[4]:


#Etapa B : Comparação regional MEI × Emprego Formal
#Etapa B.1 - Consolidar os dados
import pandas as pd

# ============================
# LEITURA DOS ARQUIVOS
# ============================

df_mei = pd.read_csv(
    r"F:\DADOS_TCC\resultados\mei_por_regiao.csv",
    sep=";"
)

df_caged = pd.read_csv(
    r"F:\DADOS_TCC\resultados\caged_por_regiao.csv",
    sep=";"
)

# ============================
# AJUSTE NOMES
# ============================

df_mei.columns = [
    "Região",
    "MEIs"
]

df_caged.columns = [
    "Região",
    "Emprego_Formal"
]

# ============================
# MERGE
# ============================

comparativo = pd.merge(
    df_mei,
    df_caged,
    on="Região"
)

# ============================
# PARTICIPAÇÕES
# ============================

comparativo["% MEIs"] = (
    comparativo["MEIs"]
    / comparativo["MEIs"].sum()
    * 100
)

comparativo["% Emprego Formal"] = (
    comparativo["Emprego_Formal"]
    / comparativo["Emprego_Formal"].sum()
    * 100
)

comparativo = comparativo.round(2)

print(comparativo)

# Salvar

comparativo.to_csv(
    r"F:\DADOS_TCC\resultados\mei_x_caged_regiao.csv",
    sep=";",
    index=False,
    encoding="utf-8-sig"
)

print("\nArquivo gerado:")
print(
    r"F:\DADOS_TCC\resultados\mei_x_caged_regiao.csv"
)


# In[5]:


#Etapa B.2 - Gráfico comparativo
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

arquivo = (
    r"F:\DADOS_TCC\resultados\mei_x_caged_regiao.csv"
)

df = pd.read_csv(
    arquivo,
    sep=";"
)

regioes = df["Região"]

x = np.arange(
    len(regioes)
)

largura = 0.35

plt.figure(figsize=(10,6))

plt.bar(
    x - largura/2,
    df["% MEIs"],
    largura,
    label="% MEIs"
)

plt.bar(
    x + largura/2,
    df["% Emprego Formal"],
    largura,
    label="% Emprego Formal"
)

plt.xticks(
    x,
    regioes
)

plt.ylabel(
    "Participação (%)"
)

plt.title(
    "Participação Regional dos MEIs e do Emprego Formal"
)

plt.legend()

plt.tight_layout()

plt.savefig(
    r"F:\DADOS_TCC\resultados\mei_x_caged_regiao.png",
    dpi=300
)

plt.show()


# In[ ]:





# In[6]:


#Etapa C.1 – Agrupar os Top 10 CNAEs dos MEIs em Grandes Setores
#gerar o comparativo setorial dos MEIs
#script considera o arquivo utilizado para gerar o Top 10
import pandas as pd

arquivo = r"F:\DADOS_TCC\resultados\mei_por_cnae.csv"

df = pd.read_csv(
    arquivo,
    sep=";"
)

# Mapeamento dos CNAEs encontrados

mapa_setor = {
    "4781400": "Comércio",
    "4712100": "Comércio",

    "9602501": "Outros Serviços",

    "5611203": "Alojamento e Alimentação",
    "5611201": "Alojamento e Alimentação",
    "5620104": "Alojamento e Alimentação",

    "7319002": "Serviços Administrativos",
    "8219999": "Serviços Administrativos",

    "4399103": "Construção",

    "4930201": "Transporte e Armazenagem"
}

df["cnae_principal"] = (
    df["cnae_principal"]
    .astype(str)
)

df = df[
    df["cnae_principal"]
    .isin(mapa_setor.keys())
].copy()

df["Setor"] = (
    df["cnae_principal"]
    .map(mapa_setor)
)

resultado = (
    df.groupby("Setor")["quantidade"]
      .sum()
      .reset_index()
      .sort_values(
            "quantidade",
            ascending=False
       )
)

resultado.to_csv(
    r"F:\DADOS_TCC\resultados\mei_por_setor.csv",
    sep=";",
    index=False,
    encoding="utf-8-sig"
)

print(resultado)


# In[7]:


#Etapa C.2 – Preparar os dados do CAGED
#arquivo: caged_por_secao.csv
#apenas filtrar os setores equivalentes
import pandas as pd

arquivo = (
    r"F:\DADOS_TCC\resultados\caged_por_secao.csv"
)

df = pd.read_csv(
    arquivo,
    sep=";"
)

setores = [
    "Comércio",
    "Construção",
    "Transporte e Armazenagem",
    "Alojamento e Alimentação",
    "Atividades Administrativas e Serviços Complementares",
    "Outras Atividades de Serviços"
]

df = df[
    df["Área Econômica"]
    .isin(setores)
]

df.to_csv(
    r"F:\DADOS_TCC\resultados\caged_setores_comparaveis.csv",
    sep=";",
    index=False,
    encoding="utf-8-sig"
)

print(df)


# In[8]:


#Etapa C.3 – gerar tabela comparativa MEI X Emprego formal
import pandas as pd

# ==================================
# LEITURA DOS DADOS
# ==================================

mei = pd.read_csv(
    r"F:\DADOS_TCC\resultados\mei_por_setor.csv",
    sep=";"
)

caged = pd.read_csv(
    r"F:\DADOS_TCC\resultados\caged_setores_comparaveis.csv",
    sep=";"
)

# ==================================
# PADRONIZAÇÃO DOS NOMES
# ==================================

caged["Setor"] = caged["Área Econômica"].replace({
    "Atividades Administrativas e Serviços Complementares":
        "Serviços Administrativos",

    "Outras Atividades de Serviços":
        "Outros Serviços"
})

caged = caged[
    ["Setor", "Quantidade"]
]

caged.columns = [
    "Setor",
    "Emprego Formal"
]

mei.columns = [
    "Setor",
    "MEIs"
]

# ==================================
# JUNÇÃO
# ==================================

comparativo = pd.merge(
    mei,
    caged,
    on="Setor",
    how="outer"
)

comparativo.fillna(0, inplace=True)

# ==================================
# PARTICIPAÇÃO PERCENTUAL
# ==================================

comparativo["% MEIs"] = (
    comparativo["MEIs"]
    / comparativo["MEIs"].sum()
    * 100
)

comparativo["% Emprego Formal"] = (
    comparativo["Emprego Formal"]
    / comparativo["Emprego Formal"].sum()
    * 100
)

comparativo = comparativo.round(2)

# ==================================
# SALVAR
# ==================================

arquivo_saida = (
    r"F:\DADOS_TCC\resultados\mei_x_caged_setor.csv"
)

comparativo.to_csv(
    arquivo_saida,
    sep=";",
    index=False,
    encoding="utf-8-sig"
)

print(comparativo)

print("\n✅ Arquivo gerado:")
print(arquivo_saida)


# In[10]:


#gerar nova tabela
import pandas as pd
import matplotlib.pyplot as plt

arquivo = (
    r"F:\DADOS_TCC\resultados\mei_x_caged_setor.csv"
)

df = pd.read_csv(
    arquivo,
    sep=";"
)

df_exibir = df.copy()

for coluna in ["MEIs", "Emprego Formal"]:

    df_exibir[coluna] = (
        df_exibir[coluna]
        .astype(int)
        .apply(
            lambda x: f"{x:,}".replace(",", ".")
        )
    )

fig, ax = plt.subplots(
    figsize=(12, 4)
)

ax.axis("off")

tabela = ax.table(
    cellText=df_exibir.values,
    colLabels=df_exibir.columns,
    cellLoc="center",
    bbox=[0, 0, 1, 0.92]
)

tabela.auto_set_font_size(False)
tabela.set_fontsize(9)

for (row, col), cell in tabela.get_celld().items():

    if row == 0:
        cell.set_facecolor("#D9EAD3")
        cell.set_text_props(weight="bold")

ax.set_title(
    "Comparação Setorial: MEIs x Emprego Formal",
    fontsize=12,
    fontweight="bold",
    pad=2
)

plt.savefig(
    r"F:\DADOS_TCC\resultados\tabela_mei_x_caged_setor.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()


# In[11]:


#Gráfico Comparativo
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

arquivo = (
    r"F:\DADOS_TCC\resultados\mei_x_caged_setor.csv"
)

df = pd.read_csv(
    arquivo,
    sep=";"
)

x = np.arange(len(df))

largura = 0.35

plt.figure(figsize=(12,7))

plt.bar(
    x - largura/2,
    df["% MEIs"],
    largura,
    label="% MEIs"
)

plt.bar(
    x + largura/2,
    df["% Emprego Formal"],
    largura,
    label="% Emprego Formal"
)

plt.xticks(
    x,
    df["Setor"],
    rotation=20
)

plt.ylabel("Participação (%)")

plt.title(
    "Participação Setorial dos MEIs e do Emprego Formal"
)

plt.legend()

plt.grid(
    axis="y",
    alpha=0.3
)

plt.tight_layout()

plt.savefig(
    r"F:\DADOS_TCC\resultados\mei_x_caged_setor.png",
    dpi=300
)

plt.show()


# In[2]:


#Etapa D: Evolução Comparativa das Séries Históricas
# Novos MEIs x Saldo de empregos
# construção da base

import pandas as pd

# ==========================
# LEITURA DOS DADOS
# ==========================

mei = pd.read_csv(
    r"F:\DADOS_TCC\resultados\mei_abertura_ano.csv",
    sep=";"
)

caged = pd.read_csv(
    r"F:\DADOS_TCC\resultados\caged_resumo_anual.csv",
    sep=";"
)

# ==========================
# AJUSTE NOMES
# ==========================

mei.columns = [
    "ano",
    "novos_meis"
]

# ==========================
# MERGE
# ==========================

df = pd.merge(
    mei,
    caged[["ano", "admissoes"]],
    on="ano",
    how="inner"
)

# ==========================
# BASE 2009 = 100
# ==========================

base_mei = df.loc[
    df["ano"] == 2009,
    "novos_meis"
].iloc[0]

base_adm = df.loc[
    df["ano"] == 2009,
    "admissoes"
].iloc[0]

df["indice_mei"] = (
    df["novos_meis"]
    / base_mei
    * 100
)

df["indice_admissoes"] = (
    df["admissoes"]
    / base_adm
    * 100
)

df = df.round(2)

# ==========================
# SALVAR
# ==========================

arquivo_saida = (
    r"F:\DADOS_TCC\resultados\indice_mei_admissoes.csv"
)

df.to_csv(
    arquivo_saida,
    sep=";",
    index=False,
    encoding="utf-8-sig"
)

print(df)

print("\nArquivo gerado:")
print(arquivo_saida)



# In[3]:


#Etapa D: Evolução Comparativa das Séries Históricas
# Novos MEIs x Saldo de empregos
# Gráfico Comparativo
import pandas as pd
import matplotlib.pyplot as plt

arquivo = (
    r"F:\DADOS_TCC\resultados\indice_mei_admissoes.csv"
)

df = pd.read_csv(
    arquivo,
    sep=";"
)

plt.figure(figsize=(12,7))

plt.plot(
    df["ano"],
    df["indice_mei"],
    marker="o",
    linewidth=3,
    label="Novos MEIs"
)

plt.plot(
    df["ano"],
    df["indice_admissoes"],
    marker="s",
    linewidth=3,
    label="Admissões Formais"
)

plt.axhline(
    y=100,
    color="gray",
    linestyle="--",
    alpha=0.5
)

plt.title(
    "Evolução Comparativa dos Novos MEIs e das Admissões Formais\n(Base 2009 = 100)"
)

plt.xlabel("Ano")

plt.ylabel(
    "Índice (2009 = 100)"
)

plt.legend()

plt.grid(
    alpha=0.3
)

plt.tight_layout()

plt.savefig(
    r"F:\DADOS_TCC\resultados\indice_mei_admissoes.png",
    dpi=300
)

plt.show()


# In[4]:


#Etapa D: Evolução Comparativa das Séries Históricas
# Novos MEIs x Saldo de empregos
# Tabela
import pandas as pd
import matplotlib.pyplot as plt

arquivo = (
    r"F:\DADOS_TCC\resultados\indice_mei_admissoes.csv"
)

df = pd.read_csv(
    arquivo,
    sep=";"
)

df_exibir = df[
    [
        "ano",
        "indice_mei",
        "indice_admissoes"
    ]
].copy()

df_exibir.columns = [
    "Ano",
    "Índice MEIs",
    "Índice Admissões"
]

fig, ax = plt.subplots(
    figsize=(8,8)
)

ax.axis("off")

tabela = ax.table(
    cellText=df_exibir.values,
    colLabels=df_exibir.columns,
    cellLoc="center",
    bbox=[0,0,1,0.93]
)

tabela.auto_set_font_size(False)
tabela.set_fontsize(10)

for (row, col), cell in tabela.get_celld().items():

    if row == 0:
        cell.set_facecolor("#D9EAD3")
        cell.set_text_props(weight="bold")

ax.set_title(
    "Evolução Comparativa dos MEIs e das Admissões Formais (2009 = 100)",
    fontsize=12,
    fontweight="bold",
    pad=2
)

plt.savefig(
    r"F:\DADOS_TCC\resultados\tabela_indice_mei_admissoes.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()


# In[ ]:


#A Figura XX apresenta a evolução comparativa dos registros de Microempreendedores Individuais e das admissões formais de emprego, 
utilizando o ano de 2009 como base de referência (índice 100). Observa-se que ambas as modalidades cresceram ao longo do período analisado, 
porém em ritmos distintos. Enquanto as admissões formais alcançaram índice de 250,04 em 2025, os registros de novos MEIs atingiram 
índice de 1.070,05 no mesmo ano. Os resultados indicam que o crescimento do empreendedorismo individual ocorreu de forma significativamente 
mais acelerada do que a expansão das admissões formais, sugerindo que a formalização econômica por meio do regime do Microempreendedor 
Individual adquiriu crescente relevância no mercado de trabalho brasileiro ao longo do período analisado.


# In[5]:


import os

pasta = r"F:\DADOS_TCC"

for raiz, dirs, arquivos in os.walk(pasta):

    for arquivo in arquivos:

        if "mei" in arquivo.lower():

            print(
                os.path.join(
                    raiz,
                    arquivo
                )
            )


# In[6]:


import pandas as pd

arquivo = r"F:\DADOS_TCC\resultados\mei_empresas_total.csv"

df = pd.read_csv(
    arquivo,
    sep=';',
    nrows=5,
    low_memory=False
)

print(df.columns.tolist())


# In[7]:


import os

for raiz, dirs, arquivos in os.walk(r"F:\DADOS_TCC"):

    for arquivo in arquivos:

        if (
            "estabelec" in arquivo.lower()
            or "consolid" in arquivo.lower()
            or "final" in arquivo.lower()
            or "tratad" in arquivo.lower()
            or "base" in arquivo.lower()
        ):

            print(
                os.path.join(
                    raiz,
                    arquivo
                )
            )


# In[8]:


import pandas as pd

arquivo = r"F:\DADOS_TCC\estabelecimentos0.csv"

df = pd.read_csv(
    arquivo,
    sep=";",
    nrows=5,
    low_memory=False
)

print(df.columns.tolist())


# In[1]:


#corrigindo inconsistência relacionados a MEIs por região
import pandas as pd

df = pd.read_csv(
    r"F:\DADOS_TCC\resultados\mei_por_regiao.csv",
    sep=";"
)

print(df)

print(df["quantidade"].sum())


# In[3]:


#nomes das colunas que utilizados na leitura do arquivo estabelecimentos (amostra)
import pandas as pd

cols = [
    "CNPJ_BASICO",
    "CNPJ_ORDEM",
    "CNPJ_DV",
    "IDENTIFICADOR_MATRIZ_FILIAL",
    "NOME_FANTASIA",
    "SITUACAO_CADASTRAL",
    "DATA_SITUACAO_CADASTRAL",
    "MOTIVO_SITUACAO",
    "NOME_CIDADE_EXTERIOR",
    "PAIS",
    "DATA_INICIO_ATIVIDADE",
    "CNAE_PRINCIPAL",
    "CNAE_SECUNDARIO",
    "TIPO_LOGRADOURO",
    "LOGRADOURO",
    "NUMERO",
    "COMPLEMENTO",
    "BAIRRO",
    "CEP",
    "UF",
    "MUNICIPIO",
    "DDD_1",
    "TELEFONE_1",
    "DDD_2",
    "TELEFONE_2",
    "DDD_FAX",
    "FAX",
    "EMAIL",
    "SITUACAO_ESPECIAL",
    "DATA_SITUACAO_ESPECIAL"
]

df = pd.read_csv(
    r"F:\DADOS_TCC\estabelecimentos0.csv",
    sep=";",
    names=cols,
    header=None,
    nrows=5,
    dtype=str,
    encoding="latin1"
)

print(df.columns.tolist())

print(
    df[
        [
            "CNPJ_BASICO",
            "SITUACAO_CADASTRAL",
            "DATA_SITUACAO_CADASTRAL",
            "DATA_INICIO_ATIVIDADE",
            "UF"
        ]
    ]
)


# In[ ]:


#Script para recalcular MEIs por região (corrigido)
import pandas as pd
from tqdm import tqdm

# ===============================
# MEIs
# ===============================

df_mei = pd.read_csv(
    r"F:\DADOS_TCC\resultados\mei_empresas_total.csv",
    sep=";",
    usecols=["CNPJ_BASICO"],
    dtype=str,
    low_memory=False
)

df_mei["CNPJ_BASICO"] = (
    df_mei["CNPJ_BASICO"]
    .str.strip()
    .str.zfill(8)
)

meis = set(df_mei["CNPJ_BASICO"])

print(f"MEIs carregados: {len(meis):,}")

# ===============================
# MAPA UF → REGIÃO
# ===============================

uf_regiao = {
    "RO":"Norte","AC":"Norte","AM":"Norte","RR":"Norte",
    "PA":"Norte","AP":"Norte","TO":"Norte",

    "MA":"Nordeste","PI":"Nordeste","CE":"Nordeste",
    "RN":"Nordeste","PB":"Nordeste","PE":"Nordeste",
    "AL":"Nordeste","SE":"Nordeste","BA":"Nordeste",

    "MT":"Centro-Oeste","MS":"Centro-Oeste",
    "GO":"Centro-Oeste","DF":"Centro-Oeste",

    "SP":"Sudeste","RJ":"Sudeste",
    "MG":"Sudeste","ES":"Sudeste",

    "PR":"Sul","SC":"Sul","RS":"Sul"
}

# ===============================
# LAYOUT ESTABELECIMENTOS
# ===============================

cols = [
    "CNPJ_BASICO","CNPJ_ORDEM","CNPJ_DV",
    "IDENTIFICADOR_MATRIZ_FILIAL",
    "NOME_FANTASIA","SITUACAO_CADASTRAL",
    "DATA_SITUACAO_CADASTRAL","MOTIVO_SITUACAO",
    "NOME_CIDADE_EXTERIOR","PAIS",
    "DATA_INICIO_ATIVIDADE","CNAE_PRINCIPAL",
    "CNAE_SECUNDARIO","TIPO_LOGRADOURO",
    "LOGRADOURO","NUMERO","COMPLEMENTO",
    "BAIRRO","CEP","UF","MUNICIPIO",
    "DDD_1","TELEFONE_1","DDD_2",
    "TELEFONE_2","DDD_FAX","FAX",
    "EMAIL","SITUACAO_ESPECIAL",
    "DATA_SITUACAO_ESPECIAL"
]

# ===============================
# COLETAR CNPJ + UF
# ===============================

lista = []

for i in range(10):

    arquivo = rf"F:\DADOS_TCC\estabelecimentos{i}.csv"

    print(f"\nProcessando {arquivo}")

    for chunk in tqdm(
        pd.read_csv(
            arquivo,
            sep=";",
            names=cols,
            header=None,
            dtype=str,
            encoding="latin1",
            usecols=["CNPJ_BASICO","UF"],
            chunksize=500000,
            low_memory=False
        )
    ):

        chunk["CNPJ_BASICO"] = (
            chunk["CNPJ_BASICO"]
            .str.strip()
            .str.zfill(8)
        )

        chunk = chunk[
            chunk["CNPJ_BASICO"].isin(meis)
        ]

        lista.append(
            chunk[["CNPJ_BASICO","UF"]]
        )

# ===============================
# CONSOLIDAR
# ===============================

df = pd.concat(
    lista,
    ignore_index=True
)

# cada MEI apenas uma vez
df = df.drop_duplicates(
    subset="CNPJ_BASICO"
)

print(f"\nMEIs distintos: {len(df):,}")

# região
df["regiao"] = df["UF"].map(
    uf_regiao
)

resultado = (
    df.groupby("regiao")
      .size()
      .reset_index(name="quantidade")
      .sort_values(
          "quantidade",
          ascending=False
      )
)

print(resultado)

print(
    "\nSoma:",
    resultado["quantidade"].sum()
)

# salvar
resultado.to_csv(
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


# In[1]:


import pandas as pd

df = pd.read_csv(
    r"F:\DADOS_TCC\resultados\mei_empresas_total.csv",
    sep=";",
    usecols=["CNPJ_BASICO"],
    dtype=str
)

print("Total registros:", len(df))

print(
    "CNPJs distintos:",
    df["CNPJ_BASICO"].nunique()
)


# In[2]:


import pandas as pd

arquivo = r"F:\DADOS_TCC\resultados\mei_empresas_total.csv"

# Ler somente a coluna
df = pd.read_csv(
    arquivo,
    sep=";",
    usecols=["CNPJ_BASICO"],
    dtype=str,
    low_memory=False
)

print("Registros:", len(df))

# verificar duplicidades
duplicados = (
    len(df)
    - df["CNPJ_BASICO"].nunique()
)

print("Duplicados:", duplicados)

print(
    "CNPJs distintos:",
    df["CNPJ_BASICO"].nunique()
)


# In[1]:


#tratando dados - sugestões da banca
#dados do caged x MTE

import pandas as pd

arquivo = r"F:\DADOS_TCC\resultados\caged_resumo_anual.csv"

# Leitura do arquivo
df = pd.read_csv(
    arquivo,
    sep=";",
    encoding="utf-8-sig"
)

print("\n=== COLUNAS ===")
print(df.columns.tolist())

print("\n=== QUANTIDADE DE LINHAS E COLUNAS ===")
print(df.shape)

print("\n=== DADOS COMPLETOS ===")
print(df)

print("\n=== TIPOS DAS COLUNAS ===")
print(df.dtypes)


# In[2]:


#sugestoes banca

from pathlib import Path

pasta = Path(r"F:\DADOS_TCC\resultados")

print("\n=== CSV EXISTENTES ===\n")

for arquivo in sorted(pasta.glob("*.csv")):
    print(arquivo.name)


# In[3]:


#sugestoes banca
# montar uma base única e calcular as variações anuais.

import pandas as pd

# ==========================
# ARQUIVOS
# ==========================

arquivo_mei = r"F:\DADOS_TCC\resultados\mei_abertura_ano.csv"
arquivo_caged = r"F:\DADOS_TCC\resultados\caged_resumo_anual.csv"

# ==========================
# LEITURA
# ==========================

df_mei = pd.read_csv(
    arquivo_mei,
    sep=";",
    encoding="utf-8-sig"
)

df_caged = pd.read_csv(
    arquivo_caged,
    sep=";",
    encoding="utf-8-sig"
)

print("\n=== MEI ===")
print(df_mei.head())
print(df_mei.columns.tolist())

print("\n=== CAGED ===")
print(df_caged.head())
print(df_caged.columns.tolist())


# In[5]:


import pandas as pd

# leitura

df_mei = pd.read_csv(
    r"F:\DADOS_TCC\resultados\mei_abertura_ano.csv",
    sep=";"
)

df_caged = pd.read_csv(
    r"F:\DADOS_TCC\resultados\caged_resumo_anual.csv",
    sep=";"
)

# merge

df = pd.merge(
    df_mei,
    df_caged[["ano", "saldo"]],
    on="ano"
)

# diferenças absolutas

df["delta_mei"] = (
    df["quantidade_meis"]
    .diff()
)

df["delta_saldo"] = (
    df["saldo"]
    .diff()
)

df_delta = df.dropna()

corr_delta = (
    df_delta["delta_mei"]
    .corr(df_delta["delta_saldo"])
)

print("\n=== CORRELAÇÃO DAS DIFERENÇAS ABSOLUTAS ===")
print(round(corr_delta, 4))

print("\n=== BASE ===")
print(
    df_delta[
        [
            "ano",
            "delta_mei",
            "delta_saldo"
        ]
    ]
)


# In[6]:


#sugestao banca

import pandas as pd
import matplotlib.pyplot as plt

# ==========================
# LEITURA DOS DADOS
# ==========================

arquivo_mei = r"F:\DADOS_TCC\resultados\mei_abertura_ano.csv"
arquivo_caged = r"F:\DADOS_TCC\resultados\caged_resumo_anual.csv"

df_mei = pd.read_csv(
    arquivo_mei,
    sep=";",
    encoding="utf-8-sig"
)

df_caged = pd.read_csv(
    arquivo_caged,
    sep=";",
    encoding="utf-8-sig"
)

# ==========================
# CONSOLIDAÇÃO
# ==========================

df = pd.merge(
    df_mei,
    df_caged[["ano", "saldo"]],
    on="ano",
    how="inner"
)

# ==========================
# VARIAÇÕES ABSOLUTAS
# ==========================

df["delta_mei"] = (
    df["quantidade_meis"]
    .diff()
)

df["delta_saldo"] = (
    df["saldo"]
    .diff()
)

# remove apenas a primeira linha
df_plot = df.dropna().copy()

# ==========================
# CORRELAÇÃO
# ==========================

corr_delta = (
    df_plot["delta_mei"]
    .corr(df_plot["delta_saldo"])
)

# ==========================
# GRÁFICO
# ==========================

fig, ax1 = plt.subplots(figsize=(12, 6))

# eixo esquerdo - MEI
linha1 = ax1.plot(
    df_plot["ano"],
    df_plot["delta_mei"],
    marker="o",
    linewidth=2,
    color="royalblue",
    label="Variação anual dos MEIs"
)

ax1.set_ylabel(
    "Variação anual dos MEIs",
    color="royalblue"
)

ax1.tick_params(
    axis="y",
    labelcolor="royalblue"
)

# eixo direito - saldo emprego
ax2 = ax1.twinx()

linha2 = ax2.plot(
    df_plot["ano"],
    df_plot["delta_saldo"],
    marker="s",
    linewidth=2,
    linestyle="--",
    color="firebrick",
    label="Variação anual do saldo do emprego formal"
)

ax2.set_ylabel(
    "Variação anual do saldo de empregos",
    color="firebrick"
)

ax2.tick_params(
    axis="y",
    labelcolor="firebrick"
)

# eixo x
ax1.set_xticks(df["ano"])

ax1.set_xlabel("Ano")

plt.title(
    f"Variações Anuais dos Registros de MEIs e do Saldo do Emprego Formal\nCorrelação de Pearson = {corr_delta:.4f}"
)

# legenda conjunta
linhas = linha1 + linha2
legendas = [l.get_label() for l in linhas]

ax1.legend(
    linhas,
    legendas,
    loc="upper left"
)

plt.tight_layout()

# ==========================
# SALVAR
# ==========================

arquivo_saida = (
    r"F:\DADOS_TCC\resultados\variacoes_mei_emprego.png"
)

plt.savefig(
    arquivo_saida,
    dpi=300,
    bbox_inches="tight"
)

plt.show()

print(
    f"\nCorrelação das variações anuais: {corr_delta:.4f}"
)

print(
    f"\n✅ Arquivo salvo em:\n{arquivo_saida}"
)


# In[13]:


import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np

# ==========================================
# CONFIGURAÇÕES
# ==========================================

arquivo_mei = (
    r"F:\DADOS_TCC\resultados\mei_abertura_ano.csv"
)

arquivo_caged = (
    r"F:\DADOS_TCC\resultados\caged_resumo_anual.csv"
)

arquivo_saida = (
    r"F:\DADOS_TCC\resultados\variacoes_mei_emprego_v2.png"
)

# ==========================================
# LEITURA DOS DADOS
# ==========================================

df_mei = pd.read_csv(
    arquivo_mei,
    sep=";",
    encoding="utf-8-sig"
)

df_caged = pd.read_csv(
    arquivo_caged,
    sep=";",
    encoding="utf-8-sig"
)

# ==========================================
# CONSOLIDAÇÃO
# ==========================================

df = pd.merge(
    df_mei[["ano", "quantidade_meis"]],
    df_caged[["ano", "saldo"]],
    on="ano",
    how="inner",
    validate="one_to_one"
)

# Garantir valores numéricos
for coluna in ["ano", "quantidade_meis", "saldo"]:
    df[coluna] = pd.to_numeric(
        df[coluna],
        errors="raise"
    )

# Ordenar cronologicamente
df = df.sort_values("ano").reset_index(drop=True)

# ==========================================
# VARIAÇÕES ANUAIS ABSOLUTAS
# ==========================================

df["delta_mei"] = df["quantidade_meis"].diff()

df["delta_saldo"] = df["saldo"].diff()

df_plot = df.dropna(
    subset=["delta_mei", "delta_saldo"]
).copy()

# ==========================================
# CORRELAÇÃO DE PEARSON
# ==========================================

corr_delta = df_plot["delta_mei"].corr(
    df_plot["delta_saldo"],
    method="pearson"
)

# ==========================================
# ANOS COMO CATEGORIAS
# ==========================================

anos = df_plot["ano"].astype(int).astype(str)

posicoes = np.arange(len(df_plot))

# ==========================================
# FIGURA
# ==========================================

fig, ax1 = plt.subplots(figsize=(15, 8))

fig.patch.set_facecolor("white")
ax1.set_facecolor("white")

# ==========================================
# EIXO ESQUERDO - MEIs
# ==========================================

cor_mei = "#1f4e79"

linha1 = ax1.plot(
    posicoes,
    df_plot["delta_mei"],
    marker="o",
    markersize=7,
    linewidth=2.8,
    color=cor_mei,
    label="Variação anual dos MEIs",
    zorder=3
)

ax1.set_ylabel(
    "Variação Anual dos MEIs (milhões)",
    fontsize=13,
    color=cor_mei,
    labelpad=12
)

ax1.tick_params(
    axis="y",
    labelcolor=cor_mei,
    labelsize=11
)

# ==========================================
# EIXO DIREITO - EMPREGO FORMAL
# ==========================================

ax2 = ax1.twinx()

cor_caged = "#b22222"

linha2 = ax2.plot(
    posicoes,
    df_plot["delta_saldo"],
    marker="s",
    markersize=6,
    linewidth=2.5,
    linestyle="--",
    color=cor_caged,
    label="Variação anual do saldo de empregos",
    zorder=3
)

ax2.set_ylabel(
    "Variação Anual do Saldo de Empregos (milhões)",
    fontsize=13,
    color=cor_caged,
    labelpad=12
)

ax2.tick_params(
    axis="y",
    labelcolor=cor_caged,
    labelsize=11
)

# ==========================================
# FORMATAR EIXOS EM MILHÕES
# ==========================================

def formato_milhoes(valor, pos):
    return f"{valor / 1_000_000:.1f}".replace(".", ",")

ax1.yaxis.set_major_formatter(
    ticker.FuncFormatter(formato_milhoes)
)

ax2.yaxis.set_major_formatter(
    ticker.FuncFormatter(formato_milhoes)
)

# ==========================================
# ANOS INTEIROS
# ==========================================

ax1.set_xticks(posicoes)

ax1.set_xticklabels(
    anos,
    fontsize=11,
    rotation=45,
    ha="right"
)

ax1.set_xlabel(
    "Ano",
    fontsize=13,
    labelpad=10
)

# ==========================================
# LINHAS DE REFERÊNCIA
# ==========================================

ax1.axhline(
    y=0,
    color="#666666",
    linewidth=1,
    linestyle=":",
    alpha=0.7
)

ax2.axhline(
    y=0,
    color="#b22222",
    linewidth=0.8,
    linestyle=":",
    alpha=0.4
)

# ==========================================
# GRADE
# ==========================================

ax1.grid(
    axis="y",
    linestyle="--",
    linewidth=0.7,
    alpha=0.25
)

ax1.set_axisbelow(True)

# ==========================================
# TÍTULO
# ==========================================

ax1.set_title(
    "Variações Anuais dos Registros de MEIs e do Saldo de Empregos Formais",
    fontsize=17,
    fontweight="bold",
    pad=22
)

# ==========================================
# CORRELAÇÃO EM DESTAQUE
# ==========================================

ax1.text(
    0.02,
    0.97,
    f"Correlação de Pearson (r) = {corr_delta:.4f}",
    transform=ax1.transAxes,
    fontsize=13,
    fontweight="bold",
    color="#1f4e79",
    va="top",
    bbox=dict(
        boxstyle="round,pad=0.5",
        facecolor="#EAF2F8",
        edgecolor="#B4C6E7",
        alpha=0.95
    )
)

# ==========================================
# LEGENDA CONJUNTA
# ==========================================

linhas = linha1 + linha2
legendas = [linha.get_label() for linha in linhas]

ax1.legend(
    linhas,
    legendas,
    loc="upper center",
    bbox_to_anchor=(0.5, -0.15),
    ncol=2,
    fontsize=11,
    frameon=True
)

# ==========================================
# BORDAS
# ==========================================

ax1.spines["top"].set_visible(False)
ax2.spines["top"].set_visible(False)

# ==========================================
# MARGENS
# ==========================================

ax1.set_xlim(
    -0.5,
    len(df_plot) - 0.5
)

# ==========================================
# SALVAR
# ==========================================

plt.tight_layout()

plt.savefig(
    arquivo_saida,
    dpi=600,
    bbox_inches="tight",
    facecolor="white"
)

plt.show()

print(
    f"\nCorrelação das variações anuais: {corr_delta:.4f}"
)

print(
    f"\nArquivo salvo em:\n{arquivo_saida}"
)


# In[2]:


#análise base IBGE - extrair somente informações necessárias do período 2009 - 2025
import pandas as pd

# ==========================================
# CONFIGURAÇÕES
# ==========================================

arquivo = (
    r"F:\DADOS_TCC\projecoes_2024_tab1_idade_simples.xlsx"
)

arquivo_saida = (
    r"F:\DADOS_TCC\resultados\populacao_brasil_2009_2025.csv"
)

# ==========================================
# LEITURA
# ==========================================

df = pd.read_excel(
    arquivo,
    sheet_name="1) POP_IDADE SIMPLES",
    header=5
)

# ==========================================
# VERIFICAR COLUNAS
# ==========================================

print("Colunas identificadas:")
print(df.columns.tolist())

# ==========================================
# FILTRAR BRASIL E AMBOS OS SEXOS
# ==========================================

df_brasil = df[
    (df["SIGLA"] == "BR") &
    (df["SEXO"] == "Ambos")
].copy()

# ==========================================
# SELECIONAR ANOS
# ==========================================

anos = list(range(2009, 2026))

# Ajustar nomes das colunas
df_brasil.columns = [
    int(col) if isinstance(col, (int, float)) else col
    for col in df_brasil.columns
]

# ==========================================
# SOMAR TODAS AS IDADES
# ==========================================

populacao = (
    df_brasil[anos]
    .sum()
    .reset_index()
)

populacao.columns = [
    "ano",
    "populacao"
]

# ==========================================
# FORMATAR
# ==========================================

populacao["ano"] = populacao["ano"].astype(int)

populacao["populacao"] = (
    populacao["populacao"].astype(int)
)

# ==========================================
# SALVAR
# ==========================================

populacao.to_csv(
    arquivo_saida,
    sep=";",
    index=False,
    encoding="utf-8-sig"
)

# ==========================================
# EXIBIR RESULTADO
# ==========================================

print("\nPOPULAÇÃO BRASILEIRA - 2009 A 2025")
print(populacao.to_string(index=False))

print(
    f"\nArquivo salvo em:\n{arquivo_saida}"
)


# In[3]:


#validar estrutura dos dados IBGE
import pandas as pd

arquivo = r"F:\DADOS_TCC\projecoes_2024_tab1_idade_simples.xlsx"

df = pd.read_excel(
    arquivo,
    sheet_name="1) POP_IDADE SIMPLES",
    header=5
)

df_brasil = df[
    (df["SIGLA"] == "BR") &
    (df["SEXO"] == "Ambos")
]

print("Quantidade de linhas:", len(df_brasil))

print("\nIDADES IDENTIFICADAS:")
print(df_brasil["IDADE"].to_string(index=False))

print("\nVERIFICAR DUPLICIDADES:")
print(df_brasil["IDADE"].value_counts().head(20))


# In[4]:


import pandas as pd

arquivo = r"F:\DADOS_TCC\projecoes_2024_tab1_idade_simples.xlsx"

df = pd.read_excel(
    arquivo,
    sheet_name="1) POP_IDADE SIMPLES",
    header=5
)

df_brasil = df[
    (df["SIGLA"] == "BR") &
    (df["SEXO"] == "Ambos")
]

print("ÚLTIMAS IDADES:")
print(
    df_brasil[
        ["IDADE", 2024, 2025]
    ].tail(10).to_string(index=False)
)

print("\nÚLTIMAS LINHAS DA PLANILHA:")
print(
    df.tail(10)[
        ["IDADE", "SEXO", "SIGLA", "LOCAL", 2024, 2025]
    ].to_string(index=False)
)


# In[7]:


import pandas as pd

arquivos = {
    "MEI": r"F:\DADOS_TCC\resultados\mei_abertura_ano.csv",
    "CAGED": r"F:\DADOS_TCC\resultados\caged_resumo_anual.csv"
}

for nome, caminho in arquivos.items():

    print(f"\n========== {nome} ==========")

    df = pd.read_csv(
        caminho,
        sep=";"
    )

    print("\nCOLUNAS:")
    print(df.columns.tolist())

    print("\nPRIMEIRAS LINHAS:")
    print(df.head(5).to_string(index=False))

    print("\nÚLTIMAS LINHAS:")
    print(df.tail(5).to_string(index=False))


# In[8]:


#As 3 bases para análise padronizadas por 100 mil habitantes: mei_abertura_ano.csv  caged_resumo_anual.csv populacao_brasil_2009_2025.csv
#Integrar as 3 bases
import pandas as pd
import os

# ==========================================
# CONFIGURAÇÕES
# ==========================================

pasta = r"F:\DADOS_TCC\resultados"

arquivo_mei = os.path.join(
    pasta,
    "mei_abertura_ano.csv"
)

arquivo_caged = os.path.join(
    pasta,
    "caged_resumo_anual.csv"
)

arquivo_populacao = os.path.join(
    pasta,
    "populacao_brasil_2009_2025.csv"
)

arquivo_saida = os.path.join(
    pasta,
    "indicadores_mei_caged_100mil_habitantes.csv"
)

# ==========================================
# LEITURA DOS ARQUIVOS
# ==========================================

mei = pd.read_csv(
    arquivo_mei,
    sep=";"
)

caged = pd.read_csv(
    arquivo_caged,
    sep=";"
)

populacao = pd.read_csv(
    arquivo_populacao,
    sep=";"
)

# ==========================================
# SELECIONAR COLUNAS
# ==========================================

mei = mei[
    ["ano", "quantidade_meis"]
].copy()

caged = caged[
    ["ano", "saldo"]
].copy()

populacao = populacao[
    ["ano", "populacao"]
].copy()

# ==========================================
# INTEGRAR BASES
# ==========================================

df = mei.merge(
    caged,
    on="ano",
    how="inner",
    validate="one_to_one"
)

df = df.merge(
    populacao,
    on="ano",
    how="inner",
    validate="one_to_one"
)

# ==========================================
# FILTRAR PERÍODO
# ==========================================

df = df[
    (df["ano"] >= 2009) &
    (df["ano"] <= 2025)
].copy()

df = df.sort_values(
    "ano"
).reset_index(drop=True)

# ==========================================
# CALCULAR INDICADORES
# ==========================================

df["mei_por_100mil"] = (
    df["quantidade_meis"] /
    df["populacao"]
) * 100000

df["saldo_por_100mil"] = (
    df["saldo"] /
    df["populacao"]
) * 100000

# ==========================================
# ARREDONDAR
# ==========================================

df["mei_por_100mil"] = (
    df["mei_por_100mil"].round(2)
)

df["saldo_por_100mil"] = (
    df["saldo_por_100mil"].round(2)
)

# ==========================================
# SALVAR RESULTADO
# ==========================================

df.to_csv(
    arquivo_saida,
    sep=";",
    index=False,
    encoding="utf-8-sig"
)

# ==========================================
# EXIBIR RESULTADO
# ==========================================

print("\nINDICADORES POR 100 MIL HABITANTES")
print("=" * 80)

print(
    df.to_string(
        index=False
    )
)

print("\nArquivo gerado:")
print(arquivo_saida)


# In[9]:


#correlação entre MEIs e emprego formal usando indicadores por 100 mil habitantes
import pandas as pd

# ==========================================
# ARQUIVO
# ==========================================

arquivo = (
    r"F:\DADOS_TCC\resultados"
    r"\indicadores_mei_caged_100mil_habitantes.csv"
)

# ==========================================
# LEITURA
# ==========================================

df = pd.read_csv(
    arquivo,
    sep=";"
)

# ==========================================
# CORRELAÇÃO ORIGINAL
# ==========================================

correlacao_original = df[
    "quantidade_meis"
].corr(
    df["saldo"],
    method="pearson"
)

# ==========================================
# CORRELAÇÃO PADRONIZADA
# ==========================================

correlacao_padronizada = df[
    "mei_por_100mil"
].corr(
    df["saldo_por_100mil"],
    method="pearson"
)

# ==========================================
# RESULTADOS
# ==========================================

print("CORRELAÇÃO DE PEARSON")
print("=" * 50)

print(
    f"Indicadores absolutos: "
    f"{correlacao_original:.4f}"
)

print(
    f"Indicadores por 100 mil habitantes: "
    f"{correlacao_padronizada:.4f}"
)

print(
    f"Diferença: "
    f"{correlacao_padronizada - correlacao_original:+.4f}"
)


# In[10]:


#Tabela 9. Comparação dos Indicadores Absolutos e Padronizados de MEIs e Emprego Formal por 100 Mil Habitantes (2009–2025)
import pandas as pd
import matplotlib.pyplot as plt
import os

# ==========================================
# CONFIGURAÇÕES
# ==========================================

pasta = r"F:\DADOS_TCC\resultados"

arquivo_entrada = os.path.join(
    pasta,
    "indicadores_mei_caged_100mil_habitantes.csv"
)

arquivo_saida = os.path.join(
    pasta,
    "tabela_indicadores_100mil_habitantes.png"
)

# ==========================================
# LEITURA DOS DADOS
# ==========================================

df = pd.read_csv(
    arquivo_entrada,
    sep=";"
)

# ==========================================
# ORGANIZAÇÃO
# ==========================================

df = df.sort_values(
    "ano"
).reset_index(drop=True)

# Selecionar colunas
tabela_df = df[
    [
        "ano",
        "quantidade_meis",
        "saldo",
        "mei_por_100mil",
        "saldo_por_100mil"
    ]
].copy()

# ==========================================
# FORMATAÇÃO DOS VALORES
# ==========================================

# Ano
tabela_df["ano"] = (
    tabela_df["ano"].astype(int).astype(str)
)

# Valores absolutos
for coluna in [
    "quantidade_meis",
    "saldo"
]:

    tabela_df[coluna] = (
        tabela_df[coluna]
        .astype(int)
        .apply(
            lambda x: f"{x:,}".replace(",", ".")
        )
    )

# Indicadores por 100 mil habitantes
for coluna in [
    "mei_por_100mil",
    "saldo_por_100mil"
]:

    tabela_df[coluna] = (
        tabela_df[coluna]
        .astype(float)
        .apply(
            lambda x: (
                f"{x:,.2f}"
                .replace(",", "X")
                .replace(".", ",")
                .replace("X", ".")
            )
        )
    )

# ==========================================
# NOMES DAS COLUNAS
# ==========================================

tabela_df.columns = [
    "Ano",
    "Novos MEIs",
    "Saldo de\nEmpregos",
    "MEIs por\n100 mil hab.",
    "Saldo por\n100 mil hab."
]

# ==========================================
# CRIAR FIGURA
# ==========================================

fig, ax = plt.subplots(
    figsize=(16, 10)
)

ax.axis("off")

# ==========================================
# CRIAR TABELA
# ==========================================

tabela = ax.table(
    cellText=tabela_df.values,
    colLabels=tabela_df.columns,
    cellLoc="center",
    colLoc="center",
    colWidths=[
        0.10,
        0.20,
        0.22,
        0.24,
        0.24
    ],
    bbox=[0, 0, 1, 1]
)

# ==========================================
# FORMATAÇÃO
# ==========================================

tabela.auto_set_font_size(False)

tabela.set_fontsize(13)

for (linha, coluna), celula in tabela.get_celld().items():

    # Bordas
    celula.set_edgecolor("#333333")
    celula.set_linewidth(0.9)

    # Cabeçalho
    if linha == 0:

        celula.set_facecolor("#D9EAD3")

        celula.set_text_props(
            weight="bold",
            fontsize=14,
            color="black"
        )

    # Corpo
    else:

        celula.set_facecolor("white")

        celula.set_text_props(
            fontsize=13,
            color="black"
        )

# ==========================================
# AJUSTE FINAL
# ==========================================

plt.tight_layout(pad=0.5)

# ==========================================
# SALVAR
# ==========================================

plt.savefig(
    arquivo_saida,
    dpi=600,
    bbox_inches="tight",
    facecolor="white"
)

plt.show()

print(
    f"\nTabela salva em:\n{arquivo_saida}"
)


# In[11]:


#gráfico de disperção com correlação de pearson dos indicadores por 100 mil habitantes
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

# ==========================================
# CONFIGURAÇÕES
# ==========================================

pasta = r"F:\DADOS_TCC\resultados"

arquivo_entrada = os.path.join(
    pasta,
    "indicadores_mei_caged_100mil_habitantes.csv"
)

arquivo_saida = os.path.join(
    pasta,
    "correlacao_mei_caged_100mil_habitantes.png"
)

# ==========================================
# LEITURA DOS DADOS
# ==========================================

df = pd.read_csv(
    arquivo_entrada,
    sep=";"
)

colunas = [
    "ano",
    "mei_por_100mil",
    "saldo_por_100mil"
]

for coluna in colunas:
    df[coluna] = pd.to_numeric(
        df[coluna],
        errors="raise"
    )

df = df.dropna(subset=colunas)
df = df.sort_values("ano").reset_index(drop=True)

# ==========================================
# CORRELAÇÃO DE PEARSON
# ==========================================

x = df["saldo_por_100mil"].to_numpy()
y = df["mei_por_100mil"].to_numpy()

correlacao = np.corrcoef(x, y)[0, 1]

# ==========================================
# LINHA DE TENDÊNCIA
# ==========================================

coeficientes = np.polyfit(x, y, 1)
tendencia = np.poly1d(coeficientes)

x_linha = np.linspace(
    x.min(),
    x.max(),
    200
)

# ==========================================
# CRIAR FIGURA
# ==========================================

fig, ax = plt.subplots(figsize=(14, 9))

fig.patch.set_facecolor("white")
ax.set_facecolor("white")

# ==========================================
# PONTOS
# ==========================================

ax.scatter(
    x,
    y,
    color="#1f77b4",
    s=140,
    edgecolor="white",
    linewidth=1.5,
    alpha=0.95,
    zorder=3,
    label="Observações anuais"
)

# ==========================================
# LINHA DE TENDÊNCIA
# ==========================================

ax.plot(
    x_linha,
    tendencia(x_linha),
    color="#d62728",
    linewidth=2.8,
    label="Tendência linear",
    zorder=2
)

# ==========================================
# RÓTULOS DOS ANOS
# ==========================================

deslocamentos = [
    (8, 10),
    (8, -15),
    (-30, 10),
    (-30, -15),
    (10, 15)
]

# Ajustes específicos para anos próximos
ajustes_anos = {
    2013: (15, -20),
    2014: (-45, 18)
}

for i, (_, row) in enumerate(df.iterrows()):

    ano = int(row["ano"])

    dx, dy = ajustes_anos.get(
        ano,
        deslocamentos[i % len(deslocamentos)]
    )

    ax.annotate(
        str(ano),
        (
            row["saldo_por_100mil"],
            row["mei_por_100mil"]
        ),
        xytext=(dx, dy),
        textcoords="offset points",
        fontsize=11,
        fontweight="bold",
        color="#333333",
        ha="left",
        va="center",
        zorder=4
    )

# ==========================================
# TÍTULO
# ==========================================

ax.set_title(
    "Correlação entre MEIs e Emprego Formal por 100 Mil Habitantes",
    fontsize=18,
    fontweight="bold",
    pad=22
)

# ==========================================
# COEFICIENTE EM DESTAQUE
# ==========================================

ax.text(
    0.02,
    0.97,
    f"Correlação de Pearson (r) = {correlacao:.4f}",
    transform=ax.transAxes,
    fontsize=13,
    fontweight="bold",
    color="#1f4e79",
    va="top",
    bbox=dict(
        boxstyle="round,pad=0.5",
        facecolor="#EAF2F8",
        edgecolor="#B4C6E7",
        alpha=0.95
    )
)

# ==========================================
# EIXOS
# ==========================================

ax.set_xlabel(
    "Saldo de Empregos Formais por 100 Mil Habitantes",
    fontsize=14,
    labelpad=12
)

ax.set_ylabel(
    "Novos Registros de MEIs por 100 Mil Habitantes",
    fontsize=14,
    labelpad=12
)

# Formatação brasileira dos valores
def formato_br(valor, pos):
    return f"{valor:,.0f}".replace(",", ".")

ax.xaxis.set_major_formatter(
    ticker.FuncFormatter(formato_br)
)

ax.yaxis.set_major_formatter(
    ticker.FuncFormatter(formato_br)
)

ax.tick_params(axis="both", labelsize=12)

# ==========================================
# GRADE
# ==========================================

ax.grid(
    True,
    linestyle="--",
    linewidth=0.7,
    alpha=0.25
)

ax.set_axisbelow(True)

# ==========================================
# LINHA NO ZERO
# ==========================================

ax.axvline(
    x=0,
    color="#666666",
    linewidth=1,
    linestyle=":",
    alpha=0.7
)

# ==========================================
# BORDAS
# ==========================================

ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

# ==========================================
# MARGENS
# ==========================================

ax.margins(x=0.12, y=0.15)

# ==========================================
# LEGENDA
# ==========================================

ax.legend(
    loc="lower right",
    fontsize=12,
    frameon=True,
    facecolor="white",
    edgecolor="#DDDDDD"
)

# ==========================================
# SALVAR
# ==========================================

plt.tight_layout()

plt.savefig(
    arquivo_saida,
    dpi=600,
    bbox_inches="tight",
    facecolor="white"
)

plt.show()

print(f"\nGráfico salvo em:\n{arquivo_saida}")
print(f"Correlação de Pearson: {correlacao:.4f}")


# In[ ]:




